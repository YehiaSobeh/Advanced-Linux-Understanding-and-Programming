#include <linux/module.h>
#include <linux/fs.h>
#include <linux/uaccess.h>
#include <linux/mutex.h>
#include <linux/slab.h>
#include <linux/device.h>
#include <linux/cdev.h>

#define DEVICE_NAME "int_stack"
#define IOCTL_SET_MAX_SIZE _IOW('S', 1, int)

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

static int device_open = 0;
static dev_t dev_num;
static struct class *dev_class;
static struct cdev cdev;

static int int_stack_open(struct inode *inode, struct file *file) {
    mutex_lock(&stack.lock);
    device_open++;
    mutex_unlock(&stack.lock);
    return 0;
}

static int int_stack_release(struct inode *inode, struct file *file) {
    mutex_lock(&stack.lock);
    device_open--;
    mutex_unlock(&stack.lock);
    return 0;
}

static ssize_t int_stack_read(struct file *file, char __user *buf, size_t count, loff_t *ppos) {
    int retval = 0;
    struct stack_node *popped = NULL;

    mutex_lock(&stack.lock);

    if (stack.current_size == 0) {
        mutex_unlock(&stack.lock);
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

static ssize_t int_stack_write(struct file *file, const char __user *buf, size_t count, loff_t *ppos) {
    int value;
    struct stack_node *new_node;

    if (count != sizeof(int))
        return -EINVAL;

    if (copy_from_user(&value, buf, sizeof(int)))
        return -EFAULT;

    new_node = kmalloc(sizeof(struct stack_node), GFP_KERNEL);
    if (!new_node)
        return -ENOMEM;

    new_node->value = value;

    mutex_lock(&stack.lock);

    if (stack.max_size > 0 && stack.current_size >= stack.max_size) {
        mutex_unlock(&stack.lock);
        kfree(new_node);
        return -ERANGE;
    }

    new_node->next = stack.top;
    stack.top = new_node;
    stack.current_size++;

    mutex_unlock(&stack.lock);
    return sizeof(int);
}

static long int_stack_ioctl(struct file *file, unsigned int cmd, unsigned long arg) {
    int size;
    if (cmd != IOCTL_SET_MAX_SIZE)
        return -ENOTTY;

    if (copy_from_user(&size, (int __user *)arg, sizeof(int)))
        return -EFAULT;

    if (size <= 0)
        return -EINVAL;

    mutex_lock(&stack.lock);
    stack.max_size = size;

    // Remove excess elements if new size is smaller
    while (stack.current_size > stack.max_size) {
        struct stack_node *popped = stack.top;
        if (!popped) break; 
        stack.top = stack.top->next;
        kfree(popped);
        stack.current_size--;
    }

    mutex_unlock(&stack.lock);
    return 0;
}

static struct file_operations int_stack_fops = {
    .owner = THIS_MODULE,
    .open = int_stack_open,
    .release = int_stack_release,
    .read = int_stack_read,
    .write = int_stack_write,
    .unlocked_ioctl = int_stack_ioctl,
};

static int __init int_stack_init(void) {
    if (alloc_chrdev_region(&dev_num, 0, 1, DEVICE_NAME) < 0)
        return -1;

    dev_class = class_create(DEVICE_NAME);
    if (IS_ERR(dev_class)) {
        unregister_chrdev_region(dev_num, 1);
        return PTR_ERR(dev_class);
    }

    cdev_init(&cdev, &int_stack_fops);
    if (cdev_add(&cdev, dev_num, 1) < 0) {
        class_destroy(dev_class);
        unregister_chrdev_region(dev_num, 1);
        return -1;
    }

    device_create(dev_class, NULL, dev_num, NULL, DEVICE_NAME);
    mutex_init(&stack.lock);
    stack.top = NULL;
    stack.current_size = 0;
    stack.max_size = 0;
    return 0;
}

static void __exit int_stack_exit(void) {
    struct stack_node *curr_node = stack.top;
    while (curr_node) {
        struct stack_node *temp = curr_node;
        curr_node = curr_node->next;
        kfree(temp);
    }
    device_destroy(dev_class, dev_num);
    class_destroy(dev_class);
    cdev_del(&cdev);
    unregister_chrdev_region(dev_num, 1);
    mutex_destroy(&stack.lock);
}

module_init(int_stack_init);
module_exit(int_stack_exit);

MODULE_LICENSE("GPL");
MODULE_AUTHOR("Yehia");
