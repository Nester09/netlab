/* Simple TCP client for the NetLab local echo server. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/types.h>
#include <sys/socket.h>

#define SERVER_PORT 5050
#define BUFFER_SIZE 1024

int main(void) {
    int client_fd;
    struct sockaddr_in server_address;
    char message[BUFFER_SIZE];
    char reply[BUFFER_SIZE];
    ssize_t bytes_received;

    client_fd = socket(AF_INET, SOCK_STREAM, 0);
    if (client_fd < 0) { perror("socket"); return EXIT_FAILURE; }

    memset(&server_address, 0, sizeof(server_address));
    server_address.sin_family = AF_INET;
    server_address.sin_port = htons(SERVER_PORT);
    if (inet_pton(AF_INET, "127.0.0.1", &server_address.sin_addr) != 1) {
        fprintf(stderr, "Could not set server address.\n");
        close(client_fd); return EXIT_FAILURE;
    }

    if (connect(client_fd, (struct sockaddr *)&server_address, sizeof(server_address)) < 0) {
        perror("connect"); close(client_fd); return EXIT_FAILURE;
    }

    printf("Connected. Enter a short message: ");
    if (fgets(message, sizeof(message), stdin) == NULL) {
        close(client_fd); return EXIT_FAILURE;
    }
    message[strcspn(message, "\n")] = '\0';
    if (send(client_fd, message, strlen(message), 0) < 0) {
        perror("send"); close(client_fd); return EXIT_FAILURE;
    }

    bytes_received = recv(client_fd, reply, sizeof(reply) - 1, 0);
    if (bytes_received < 0) perror("recv");
    else {
        reply[bytes_received] = '\0';
        printf("Server reply: %s\n", reply);
    }

    close(client_fd);
    return bytes_received < 0 ? EXIT_FAILURE : EXIT_SUCCESS;
}
