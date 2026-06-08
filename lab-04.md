# Advanced-Linux-Understanding-and-Programming Lab-04
### Name : Yehia Sobeh
## Initialize multipass sandbox
**I run my experiments inside sandbox not to damage my kernel**

```bash
multipass shell 
```
![](screenshot/1.png)

## Creating the linux module and user space utility 

**I creat kernel module (kernel_stack.c)  and user space code (kernel_stack.c) and Makefile to compile and clean up the compiled files**
 ![](screenshot/2.png)
 ![](screenshot/3.png)

 ## Installing utilities

 ```bash
 sudo apt update
 sudo apt upgrade
 sudo apt install -y build-essential linux-headers-$(uname -r) kmod
 ```
 ![](screenshot/4.png)

 ## compiling the codes 
 ```bash
 gcc kernel_stack.c -o kernel_stack
make
```

 ![](screenshot/5.png)

 ![](screenshot/6.png)


 ## Inject (load ) the kernel module (int_stack) to the live kernel 
 ```bash
sudo insmod int_stack.ko
lsmod | grep int_stack
```
 ![](screenshot/7.png)
 ## Testing the kernel module using user space code (kernel_stack)
 ```bash
 sudo ./kernel_stack set-size 3
 sudo ./kernel_stack push 1
 sudo ./kernel_stack pop
 ```
![](screenshot/8.png)


## Remove the kernel module from the kernel 

```bash
sudo rmmod int_stack
make clean
```

![](screenshot/9.png)


## updated version to handle the resize and shrink case 

```c
    // Remove excess elements if new size is smaller
    while (stack.current_size > stack.max_size) {
        struct stack_node *popped = stack.top;
        if (!popped) break; 
        stack.top = stack.top->next;
        kfree(popped);
        stack.current_size--;
    }
```

![](screenshot/10.png)
![](screenshot/11.png)





