#include <stdio.h>
#include <stdlib.h>
#include <fcntl.h>
#include <unistd.h>
#include <sys/ioctl.h>
#include <string.h>
#include <errno.h>
#include <sys/stat.h>

#define DEVICE_PATH "/dev/int_stack"
#define IOCTL_SET_MAX_SIZE _IOW('S', 1, int)

int main(int argc, char **argv) {
    // Check if USB key is inserted
    if (access(DEVICE_PATH, F_OK) == -1) {
        fprintf(stderr, "error: USB key not inserted\n");
        return 1;
    }

    int fd = open(DEVICE_PATH, O_RDWR);
    if (fd < 0) {
        perror("Failed to open device");
        return errno;
    }

    if (argc < 2) {
        fprintf(stderr, "Usage: %s [set-size|push|pop|unwind] [args]\n", argv[0]);
        close(fd);
        return 1;
    }

    if (strcmp(argv[1], "set-size") == 0) {
        int size = atoi(argv[2]);
        if (ioctl(fd, IOCTL_SET_MAX_SIZE, &size) < 0) {
            perror("ioctl failed");
            close(fd);
            return errno;
        }
    } else if (strcmp(argv[1], "push") == 0) {
        int value = atoi(argv[2]);
        if (write(fd, &value, sizeof(int)) != sizeof(int)) {
            if (errno == ERANGE)
                fprintf(stderr, "ERROR: stack is full\n");
            else
                perror("write failed");
            close(fd);
            return errno;
        }
    } else if (strcmp(argv[1], "pop") == 0) {
        int value;
        if (read(fd, &value, sizeof(int)) == sizeof(int)) {
            printf("%d\n", value);
        } else {
            if (errno == 0)
                printf("NULL\n");
            else
                perror("read failed");
        }
    } else if (strcmp(argv[1], "unwind") == 0) {
        int value;
        while (read(fd, &value, sizeof(int)) == sizeof(int)) {
            printf("%d\n", value);
        }
    } else {
        fprintf(stderr, "Unknown command: %s\n", argv[1]);
    }

    close(fd);
    return 0;
}