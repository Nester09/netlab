# C socket programming demonstration

This folder contains a small TCP echo server and client for a Unix-like lab environment. Both use the loopback address (`127.0.0.1`), so the example stays on the same computer.

## Compile

Open a terminal in this folder:

```bash
gcc server.c -o server
gcc client.c -o client
```

## Run

Open two terminal windows. In the first:

```bash
./server
```

In the second:

```bash
./client
```

Type a short message in the client terminal. The server receives it and sends the same message back.

## Calls demonstrated

- Both programs: `socket()` and `close()`.
- Server: `bind()`, `listen()`, `accept()`, `recv()` and `send()`.
- Client: `connect()`, `send()` and `recv()`.
- Address setup: `sockaddr_in`, `htons()` and `inet_pton()`.

The server handles one client and one message, intentionally keeping the example small enough to discuss in class. It is a learning example, not a production server.
