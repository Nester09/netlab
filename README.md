# NetLab — Network Programming Laboratory

**Mount Kenya University · Group 08**

NetLab is an educational project for exploring the client-server model, elementary socket programming, basic Unix/Linux commands and common network utilities. It combines a small local Python web application with C socket examples and learning notes.

## Project contents

```text
netlab/
├── server.py
├── README.md
├── .gitignore
├── static/
│   └── index.html
├── docs/
│   └── index.html
├── socket-programming/
│   ├── client.c
│   ├── server.c
│   └── README.md
└── unix-commands/
    └── README.md
```

## Requirements

- Python 3.8 or newer (standard library only; no pip packages required).
- Linux is recommended for the practical networking commands.
- GCC is required only to compile the C socket examples.
- Some commands (`ifconfig`, `netstat`, `arp`, `ping`, `traceroute`, `whois`) may need to be installed separately.

On Debian/Ubuntu-based Linux distributions, commonly used packages include:

```bash
sudo apt update
sudo apt install net-tools iproute2 iputils-ping traceroute whois gcc
```

## Run the NetLab web application

1. Open a terminal in the project folder.
2. Start the local server:

   ```bash
   python3 server.py
   ```

   On Windows, use `python server.py` or `py server.py` if that is how Python is installed.
3. Open `http://127.0.0.1:8080` in a browser.
4. Stop the server with `Ctrl+C` in the terminal.

The server binds to `127.0.0.1` only. It is intended for local learning and is not configured as a public internet service.

## C socket demonstration

The `socket-programming` folder contains a TCP echo server and client written in C. Both communicate over the loopback interface.

```bash
cd socket-programming
gcc server.c -o server
gcc client.c -o client
```

Run `./server` in one terminal and `./client` in another. Full steps and the system calls demonstrated are described in `socket-programming/README.md`.

## Assignment coverage

| Assignment area | NetLab component |
|---|---|
| Familiarity with the lab environment | Run instructions and Unix/Linux command notes |
| Client-server model | Browser-based local TCP demonstration and C echo client/server |
| Socket headers and system calls | C source files and learning notes |
| `ifconfig` | Network interface display |
| `netstat` | Listening TCP/UDP sockets |
| `ping` | ICMP reachability test |
| `arp` | Local address-resolution cache |
| `traceroute` | Route-hop demonstration |
| `whois` | Domain registration query |
| `finger` | Legacy user information service demonstration |
| `telnet` | TCP connection demonstration |
| `ftp` | Anonymous FTP connection and directory listing where available |

## Important notes

- Actual output depends on the operating system, installed commands, network access and remote service availability.
- On modern Linux systems, `ip addr` and `ss` may be available where `ifconfig` and `netstat` are not. NetLab tries these alternatives.
- Some networks block ICMP, traceroute traffic or legacy services. An empty response does not necessarily mean the code is broken.
- Finger, Telnet and FTP are legacy, unencrypted protocols. They are included only to explain the protocols in a controlled learning context. Do not send passwords or private information through unencrypted services.
- Use only systems and services you are authorised to test.
- The C example is intentionally limited to one local client and one message. It is for teaching, not production use.

## Team details

The team area currently uses sample entries (`Member 1` to `Member 4`). Replace them with the group members' first names in both `static/index.html` and `docs/index.html`. Add or remove entries to match the actual group.

## GitHub Pages

The `docs/` folder is a static learning-notes page. It can be used as the source folder for GitHub Pages. The interactive command interface requires `server.py` and cannot run on GitHub Pages alone because a static hosting service cannot execute local operating-system commands.
