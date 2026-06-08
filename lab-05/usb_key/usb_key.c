#include <linux/module.h>
#include <linux/usb.h>

// Replace with your USB device's VID/PID
#define USB_VENDOR_ID  0x1234
#define USB_PRODUCT_ID 0x5678

extern int create_chardev(void);
extern void remove_chardev(void);

// Probe function (USB inserted)
static int usb_key_probe(struct usb_interface *interface, const struct usb_device_id *id) {
    printk(KERN_INFO "USB key inserted. Creating chardev...\n");
    return create_chardev();
}

// Disconnect function (USB removed)
static void usb_key_disconnect(struct usb_interface *interface) {
    printk(KERN_INFO "USB key removed. Destroying chardev...\n");
    remove_chardev();
}

// USB device ID table
static struct usb_device_id usb_key_table[] = {
    { USB_DEVICE(USB_VENDOR_ID, USB_PRODUCT_ID) }, // Match your USB device
    {} // Terminator
};
MODULE_DEVICE_TABLE(usb, usb_key_table);

// USB driver structure
static struct usb_driver usb_key_driver = {
    .name = "usb_key_driver",
    .id_table = usb_key_table,
    .probe = usb_key_probe,
    .disconnect = usb_key_disconnect,
};

// Module init/exit
static int __init usb_key_init(void) {
    return usb_register(&usb_key_driver);
}

static void __exit usb_key_exit(void) {
    usb_deregister(&usb_key_driver);
}

module_init(usb_key_init);
module_exit(usb_key_exit);
MODULE_LICENSE("GPL");
