# NetLab
MKU Network Programming, Group 08. A browser front-end for ifconfig, netstat, arp, ping, traceroute, whois, finger, telnet and ftp, plus a live TCP client/server socket demo.

## Run
    sudo apt install net-tools iputils-ping traceroute whois   # Linux, one time
    python3 server.py
Open http://127.0.0.1:8080. Needs Python 3 only, no pip packages.

## How it maps to the assignment
- whois, finger, telnet and ftp are written with socket()/connect()/send()/recv() (RFC 3912, RFC 1288, raw TCP, ftplib).
- ifconfig, netstat, arp, ping and traceroute run the system tools, falling back to ip, ss and tracepath.
- Inputs are validated and commands run without a shell, so the page cannot inject commands.
- The server listens on 127.0.0.1 only. Only test hosts you are allowed to test.
