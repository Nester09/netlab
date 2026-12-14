/* Simple TCP echo server for a local socket programming demonstration. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <netinet/in.h>

#define PORT 5050
#define BUFFER_SIZE 1024

int main(void) {
    int server_fd, client_fd;
    int option = 1;
    struct sockaddr_in address;
    socklen_t address_length = sizeof(address);
    char buffer[BUFFER_SIZE];
    ssize_t bytes_read;

    server_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (server_fd < 0) { perror("socket"); return EXIT_FAILURE; }

    setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, &option, sizeof(option));
    memset(&address, 0, sizeof(address));
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = htonl(INADDR_LOOPBACK);
    address.sin_port = htons(PORT);

    if (bind(server_fd, (struct sockaddr *)&address, sizeof(address)) < 0) {
        perror("bind"); close(server_fd); return EXIT_FAILURE;
    }
    if (listen(server_fd, 1) < 0) {
        perror("listen"); close(server_fd); return EXIT_FAILURE;
    }

    printf("NetLab server listening on 127.0.0.1:%d\n", PORT);
    printf("Waiting for one client...\n");
    client_fd = accept(server_fd, (struct sockaddr *)&address, &address_length);
    if (client_fd < 0) {
        perror("accept"); close(server_fd); return EXIT_FAILURE;
    }

    bytes_read = recv(client_fd, buffer, sizeof(buffer) - 1, 0);
    if (bytes_read < 0) {
        perror("recv");
    } else {
        buffer[bytes_read] = '\0';
        printf("Client message: %s\n", buffer);
        if (send(client_fd, buffer, (size_t)bytes_read, 0) < 0) perror("send");
        else printf("Echo response sent.\n");
    }

    close(client_fd);
    close(server_fd);
    puts("Server stopped.");
    return EXIT_SUCCESS;
}
