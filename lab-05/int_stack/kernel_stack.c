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

// Check if chardev exists (USB key inserted)
static int chardev_exists(void) {
    struct stat buffer;
    return (stat(DEVICE_PATH, &buffer) == 0);
}

int main(int argc, char **argv) {
    if (!chardev_exists()) {
        fprintf(stderr, "ERROR: USB key not inserted\n");
        return 1;
    }

    int fd, value, size;
    char *endptr;

    if (argc < 2) {
        fprintf(stderr, "Usage: %s [set-size|push|pop|unwind] [args]\n", argv[0]);
        return 1;
    }

    fd = open(DEVICE_PATH, O_RDWR);
    if (fd < 0) {
        perror("Failed to open device");
        return errno;
    }

    if (strcmp(argv[1], "set-size") == 0) {
        if (argc != 3) {
            fprintf(stderr, "Usage: %s set-size <size>\n", argv[0]);
            close(fd);
            return 1;
        }
        size = strtol(argv[2], &endptr, 10);
        if (*endptr != '\0' || size <= 0) {
            fprintf(stderr, "ERROR: size should be > 0\n");
            close(fd);
            return 1;
        }
        if (ioctl(fd, IOCTL_SET_MAX_SIZE, &size) < 0) {
            perror("ERROR: ioctl failed");
            close(fd);
            return errno;
        }
    } else if (strcmp(argv[1], "push") == 0) {
        if (argc != 3) {
            fprintf(stderr, "Usage: %s push <value>\n", argv[0]);
            close(fd);
            return 1;
        }
        value = strtol(argv[2], &endptr, 10);
        if (*endptr != '\0') {
            fprintf(stderr, "ERROR: invalid integer\n");
            close(fd);
            return 1;
        }
        if (write(fd, &value, sizeof(int)) != sizeof(int)) {
            if (errno == ERANGE)
                fprintf(stderr, "ERROR: stack is full\n");
            else
                perror("ERROR: write failed");
            close(fd);
            return errno;
        }
    } else if (strcmp(argv[1], "pop") == 0) {
        if (read(fd, &value, sizeof(int)) == sizeof(int)) {
            printf("%d\n", value);
        } else {
            if (errno == 0)
                printf("NULL\n");
            else
                perror("ERROR: read failed");
        }
    } else if (strcmp(argv[1], "unwind") == 0) {
        while (read(fd, &value, sizeof(int)) == sizeof(int)) {
            printf("%d\n", value);
        }
        if (errno != 0)
            perror("ERROR: read failed");
    } else {
        fprintf(stderr, "Unknown command: %s\n", argv[1]);
        close(fd);
        return 1;
    }

    close(fd);
    return 0;
}
