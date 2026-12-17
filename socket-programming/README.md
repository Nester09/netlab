# C socket programming

This folder contains a TCP echo server and client written in C. They communicate over the loopback address (`127.0.0.1`) on port `5050`, so the practical stays on one computer.

## Compile

Open a Linux terminal in this folder and compile both programs:

```bash
gcc server.c -o server
gcc client.c -o client
```

## Run the demonstration

Use two terminal windows.

**Terminal 1 — start the server:**

```bash
./server
```

**Terminal 2 — start the client:**

```bash
./client
```

Enter a short message in the client terminal. The server receives the message and sends it back. The server accepts one client and processes one message, keeping the example small enough to explain during a practical presentation.

## Headers used

| Header | Use in the programs |
|---|---|
| `stdio.h` | Input and output functions such as `printf()` and `perror()`. |
| `stdlib.h` | Standard definitions such as `EXIT_SUCCESS` and `EXIT_FAILURE`. |
| `string.h` | String and memory functions such as `memset()` and `strlen()`. |
| `sys/types.h` | System data types used with socket interfaces. |
| `sys/socket.h` | Socket structures and calls such as `socket()`, `bind()`, `listen()`, `accept()`, `connect()`, `send()` and `recv()`. |
| `netinet/in.h` | IPv4 address structures and network constants, including `sockaddr_in` and `htons()`. |
| `arpa/inet.h` | Address conversion functions such as `inet_pton()` (client). |
| `unistd.h` | POSIX file-descriptor operation `close()`. |

## Calls demonstrated

- Both programs: `socket()` creates the TCP endpoint; `close()` releases it.
- Server: `bind()` assigns its local address and port; `listen()` waits for connection requests; `accept()` accepts a client; `recv()` reads the message; `send()` returns the message.
- Client: `connect()` requests a connection; `send()` transmits the message; `recv()` reads the server's reply.
- Address setup: `sockaddr_in` stores the IPv4 address and port; `htons()` converts the port to network byte order; `inet_pton()` converts the loopback address for the client.

This is an introductory teaching example, not a production server.
