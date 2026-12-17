# NetLab — Network Programming Laboratory

**Mount Kenya University · Group 08**

NetLab is a practical learning project covering the client-server model, basic Unix/Linux commands, socket programming in C and common network utilities. It combines a local browser interface with standalone C client/server programs and supporting notes.

## Project structure

```text
netlab/
├── server.py                 # Local Python server and command handlers
├── static/index.html         # Interactive terminal-style laboratory
├── docs/index.html           # Learning notes for GitHub Pages
├── lab-workspace/            # Created automatically for Unix command practice
├── socket-programming/
│   ├── client.c              # TCP client written in C
│   ├── server.c              # TCP server written in C
│   └── README.md
├── unix-commands/README.md
└── .gitignore
```

## Requirements

- Python 3.8 or newer. The web application uses the Python standard library; no pip packages are required.
- A Linux environment is recommended for the Unix and networking practicals.
- GCC is required to compile the C socket examples.
- Depending on the Linux distribution, some network utilities may need to be installed.

On Debian/Ubuntu-based systems, commonly used packages are:

```bash
sudo apt update
sudo apt install net-tools iproute2 iputils-ping traceroute whois gcc
```

`finger` and `telnet` clients may be packaged separately. Some networks block legacy services or diagnostic traffic.

## Start the practical interface

From the project root, run:

```bash
python3 server.py
```

Then open this address in a browser:

```text
http://127.0.0.1:8080
```

Stop the server with `Ctrl+C` in the terminal.

The server binds to `127.0.0.1` and is intended for local classroom use. It is not configured as a public internet service.

## Unix command terminal

The browser interface includes a small teaching shell for these commands:

`pwd`, `ls`, `cd`, `mkdir`, `rmdir`, `touch`, `cat`, `cp`, `mv`, `rm`, `clear`, `help` and `man`.

File and directory operations are restricted to the automatically created `lab-workspace/` folder. This is deliberate: the interface demonstrates basic command behaviour without exposing an unrestricted operating-system shell. It does not support pipes, redirection, scripts, `sudo` or arbitrary commands.

Try:

```text
pwd
ls -la
mkdir practice
cd practice
touch notes.txt
ls
cd ..
```

## Network utilities

The Network Command Laboratory provides demonstrations for all nine utilities in the assignment:

- `ifconfig` — interface information; falls back to `ip addr` when available.
- `netstat` — listening TCP/UDP sockets; falls back to `ss -tuln`.
- `ping` — sends four ICMP echo requests to a supplied host.
- `arp` — displays the local neighbour cache; falls back to `ip neigh`.
- `traceroute` — displays route hops; uses `tracert` on Windows or `tracepath` as a Linux alternative.
- `whois` — requests public domain registration information.
- `finger` — attempts a connection to the legacy Finger service.
- `telnet` — checks a TCP connection to a selected host and port.
- `ftp` — attempts anonymous FTP access and requests a directory listing.

Output depends on the operating system, installed tools, permissions, network policy and remote service availability. A timeout or unavailable legacy service does not necessarily indicate a fault in NetLab.

## C socket programming demonstration

The `socket-programming/` folder contains a TCP echo server and client written in C. They use the loopback address `127.0.0.1` and port `5050`.

Compile both programs from that folder:

```bash
gcc server.c -o server
gcc client.c -o client
```

Open two terminal windows. In the first, start the server:

```bash
./server
```

In the second, run the client:

```bash
./client
```

Enter a short message in the client terminal. The server receives it and sends it back. The server handles one client and one message to keep the example focused on the elementary socket calls.

The programs demonstrate `socket()`, `bind()`, `listen()`, `accept()`, `connect()`, `send()`, `recv()` and `close()`. They also use address structures and conversion functions such as `sockaddr_in`, `htons()` and `inet_pton()`.

## Assignment coverage

| Assignment requirement | Practical component |
|---|---|
| Familiarity with the lab environment | Run instructions and local terminal workspace |
| Client-server model | Local TCP trace and C echo client/server |
| Basic Unix commands | Interactive restricted Unix command terminal |
| Socket programming headers | C source files and learning notes |
| Elementary socket system calls | C client/server and socket call reference |
| `ifconfig`, `netstat`, `ping`, `arp` | Network command laboratory |
| `telnet`, `ftp`, `finger`, `traceroute`, `whois` | Network command laboratory |

## Team details

Mount Kenya University · Group 08

- Member 1
- Member 2
- Member 3
- Member 4

## GitHub Pages

The `docs/` folder contains static learning notes and can be selected as the GitHub Pages source. GitHub Pages cannot run the local Python server or execute operating-system commands. For the interactive terminal and network demonstrations, run `server.py` on a computer with the required tools installed.

## Practical notes

- Use only systems and services you are authorised to test.
- Finger, Telnet and traditional FTP are legacy, unencrypted services. Do not send passwords or private information through them.
- The Unix browser terminal is intentionally restricted to its own workspace; it is not a replacement for the Linux terminal.
- The Python socket trace is an additional visual explanation. The separate C programs are the direct C socket programming exercise.