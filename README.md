# NetLab
MKU Network Programming, Group 08. A browser interface for ifconfig, netstat, arp, ping, traceroute, whois, finger, telnet and ftp, plus a live TCP client/server socket demo.

Explainer site (no install needed): https://nester09.github.io/netlab/

## What is in this repo
    server.py           the working tool (Python server)
    static/index.html   the tool's interface
    docs/index.html     the explainer site (GitHub Pages)

## Requirements
Python 3 only. No pip packages. Check it is installed:

    python3 --version      (Mac / Linux)
    python --version       (Windows; or try: py --version)

If missing, install it from https://www.python.org. On Windows tick "Add Python to PATH" during setup, then reopen the terminal.

Linux only, one time, so the commands exist:

    sudo apt install net-tools iputils-ping traceroute whois

## Run
1. Open a terminal in the project folder:

        cd netlab

2. Start the server:

        python3 server.py      (Windows: python server.py  or  py server.py)

3. Open http://127.0.0.1:8080 in your browser.
4. Stop with Ctrl+C in the terminal.

If port 8080 is busy, close the other program using it or change the port at the bottom of server.py.

## How it maps to the assignment
- whois, finger, telnet and ftp use socket()/connect()/send()/recv() (RFC 3912, RFC 1288, raw TCP, ftplib).
- ifconfig, netstat, arp, ping and traceroute run the system tools, falling back to ip, ss and tracepath.
- The socket demo starts a server and client on localhost and logs every system call.
- Inputs are validated and commands run without a shell, so the page cannot inject commands.
- The server listens on 127.0.0.1 only.

## Notes
- Best results on Linux (the lab machines). On Windows, ifconfig, netstat and arp differ or are missing.
- Campus networks often block ping, traceroute and finger. Try a hotspot if results are empty.
- Only test hosts you own or are allowed to test.