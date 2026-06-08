#include <linux/module.h>
#include <linux/usb.h>
#include <linux/fs.h>
#include <linux/cdev.h>
#include <linux/device.h>
#include <linux/mutex.h>
#include <linux/slab.h>
#include <linux/uaccess.h>

#define DEVICE_NAME "int_stack"
#define USB_VENDOR_ID 0x090c   
#define USB_PRODUCT_ID 0x1000  
#define IOCTL_SET_MAX_SIZE _IOW('S', 1, int)

static int usb_probe(struct usb_interface *interface, const struct usb_device_id *id);
static void usb_disconnect(struct usb_interface *interface);

struct stack_node {
    int value;
    struct stack_node *next;
};

static struct {
    struct stack_node *top;
    int max_size;
    int current_size;
    struct mutex lock;
} stack;

static struct usb_device_id usb_table[] = {
    { USB_DEVICE(USB_VENDOR_ID, USB_PRODUCT_ID) },
    {}
};
MODULE_DEVICE_TABLE(usb, usb_table);

static struct usb_driver usb_drv = {
    .name = "usb_chardev_driver",
    .id_table = usb_table,
    .probe = usb_probe,
    .disconnect = usb_disconnect,
};

static dev_t dev_num;
static struct cdev cdev;
static struct class *dev_class;
static bool chardev_registered = false;

static int chardev_open(struct inode *inode, struct file *file) {
    printk(KERN_INFO "[int_stack] chardev_open called\n");
    return 0;
}

static int chardev_release(struct inode *inode, struct file *file) {
    printk(KERN_INFO "[int_stack] chardev_release called\n");
    return 0;
}

static ssize_t chardev_read(struct file *file, char __user *buf, size_t count, loff_t *ppos) {
    struct stack_node *popped = NULL;
    int retval = 0;

    printk(KERN_INFO "[int_stack] chardev_read called\n");
    mutex_lock(&stack.lock);
    if (stack.current_size == 0) {
        mutex_unlock(&stack.lock);
        printk(KERN_INFO "[int_stack] Stack is empty\n");
        return 0;
    }
    popped = stack.top;
    stack.top = stack.top->next;
    stack.current_size--;
    mutex_unlock(&stack.lock);

    if (copy_to_user(buf, &popped->value, sizeof(int))) {
        retval = -EFAULT;
    } else {
        retval = sizeof(int);
    }

    kfree(popped);
    return retval;
}

static ssize_t chardev_write(struct file *file, const char __user *buf, size_t count, loff_t *ppos) {
    int value;
    struct stack_node *new_node;

    printk(KERN_INFO "[int_stack] chardev_write called\n");

    if (count != sizeof(int)) return -EINVAL;
    if (copy_from_user(&value, buf, sizeof(int))) return -EFAULT;

    new_node = kmalloc(sizeof(struct stack_node), GFP_KERNEL);
    if (!new_node) return -ENOMEM;
    new_node->value = value;

    mutex_lock(&stack.lock);
    if (stack.max_size > 0 && stack.current_size >= stack.max_size) {
        mutex_unlock(&stack.lock);
        kfree(new_node);
        printk(KERN_WARNING "[int_stack] Stack is full\n");
        return -ERANGE;
    }
    new_node->next = stack.top;
    stack.top = new_node;
    stack.current_size++;
    mutex_unlock(&stack.lock);
    return sizeof(int);
}

static long chardev_ioctl(struct file *file, unsigned int cmd, unsigned long arg) {
    int size;
    printk(KERN_INFO "[int_stack] chardev_ioctl called\n");

    if (cmd != IOCTL_SET_MAX_SIZE) return -ENOTTY;
    if (copy_from_user(&size, (int __user *)arg, sizeof(int))) return -EFAULT;
    if (size <= 0) return -EINVAL;

    mutex_lock(&stack.lock);
    stack.max_size = size;
    while (stack.current_size > stack.max_size) {
        struct stack_node *popped = stack.top;
        stack.top = stack.top->next;
        kfree(popped);
        stack.current_size--;
    }
    mutex_unlock(&stack.lock);
    return 0;
}

static struct file_operations fops = {
    .owner = THIS_MODULE,
    .open = chardev_open,
    .release = chardev_release,
    .read = chardev_read,
    .write = chardev_write,
    .unlocked_ioctl = chardev_ioctl,
};


static int usb_probe(struct usb_interface *interface, const struct usb_device_id *id) {
    int ret;

    dev_info(&interface->dev, "int_stack: usb_probe called for VID:PID = %04X:%04X, interface %d\n",
             id->idVendor, id->idProduct, interface->cur_altsetting->desc.bInterfaceNumber);

    ret = cdev_add(&cdev, dev_num, 1);
    if (ret) {
        dev_err(&interface->dev, "[int_stack] Failed to add cdev\n");
        return ret;
    }

    if (!IS_ERR(dev_class)) {
        device_create(dev_class, NULL, dev_num, NULL, DEVICE_NAME);
        dev_info(&interface->dev, "[int_stack] Created /dev/%s\n", DEVICE_NAME);
    } else {
        dev_err(&interface->dev, "[int_stack] dev_class is invalid\n");
        cdev_del(&cdev);  
        return -EINVAL;
    }

    chardev_registered = true;
    return 0;
}

static void usb_disconnect(struct usb_interface *interface) {
    printk(KERN_INFO "[int_stack] usb_disconnect called\n");
    if (chardev_registered) {
        device_destroy(dev_class, dev_num);
        cdev_del(&cdev);
        chardev_registered = false;
        printk(KERN_INFO "[int_stack] Char device removed\n");
    }
}


static int __init usb_chardev_init(void) {
    int ret;
    printk(KERN_INFO "[int_stack] Module init started\n");

    ret = alloc_chrdev_region(&dev_num, 0, 1, DEVICE_NAME);
    if (ret) {
        printk(KERN_ERR "[int_stack] Failed to allocate chrdev region\n");
        return ret;
    }

    cdev_init(&cdev, &fops);

    dev_class = class_create(DEVICE_NAME);
    if (IS_ERR(dev_class)) {
        unregister_chrdev_region(dev_num, 1);
        printk(KERN_ERR "[int_stack] Failed to create class\n");
        return PTR_ERR(dev_class);
    }

    mutex_init(&stack.lock);
    stack.top = NULL;
    stack.current_size = 0;
    stack.max_size = 0;

    ret = usb_register(&usb_drv);
    if (ret) {
        class_destroy(dev_class);
        unregister_chrdev_region(dev_num, 1);
        printk(KERN_ERR "[int_stack] Failed to register USB driver\n");
    }

    printk(KERN_INFO "[int_stack] Module init completed\n");
    return ret;
}

static void __exit usb_chardev_exit(void) {
    printk(KERN_INFO "[int_stack] Module exit started\n");

    usb_deregister(&usb_drv);

    if (chardev_registered) {
        device_destroy(dev_class, dev_num);
        cdev_del(&cdev);
    }

    class_destroy(dev_class);
    unregister_chrdev_region(dev_num, 1);

    struct stack_node *curr = stack.top;
    while (curr) {
        struct stack_node *temp = curr;
        curr = curr->next;
        kfree(temp);
    }

    mutex_destroy(&stack.lock);
    printk(KERN_INFO "[int_stack] Module exit completed\n");
}

module_init(usb_chardev_init);
module_exit(usb_chardev_exit);

MODULE_LICENSE("GPL");
MODULE_AUTHOR("Yehia");
