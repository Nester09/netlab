#!/usr/bin/env python3
"""NetLab: web front-end for ifconfig, netstat, ping, arp, telnet, ftp, finger, traceroute, whois.
Stdlib only. Run: python3 server.py  ->  http://127.0.0.1:8080"""
import json, re, shutil, socket, subprocess, threading, ftplib, platform
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

HOST_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.\-:]{0,252}$")  # blocks shell tricks and leading '-'

def run(cmds, timeout=30):
    """Try each candidate command (list of args) until one is installed."""
    for argv in cmds:
        if shutil.which(argv[0]):
            try:
                p = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
                return f"$ {' '.join(argv)}\n{p.stdout}{p.stderr}"
            except subprocess.TimeoutExpired:
                return f"$ {' '.join(argv)}\n[timed out after {timeout}s]"
    return "none installed: " + " | ".join(a[0] for a in cmds) + "\nInstall with: sudo apt install net-tools iputils-ping traceroute whois"

def tcp_talk(host, port, send=b"", timeout=5, read=4096):
    """Raw TCP client: socket() -> connect() -> send() -> recv() -> close()."""
    with socket.create_connection((host, port), timeout=timeout) as s:
        if send: s.sendall(send)
        s.settimeout(timeout)
        chunks = []
        try:
            while sum(map(len, chunks)) < read:
                d = s.recv(1024)
                if not d: break
                chunks.append(d)
        except socket.timeout: pass
    return b"".join(chunks).decode(errors="replace")

def t_ifconfig(a): return run([["ifconfig"], ["ip", "addr"]])
def t_netstat(a):  return run([["netstat", "-tuln"], ["ss", "-tuln"]])
def t_arp(a):      return run([["arp", "-a"], ["ip", "neigh"]])
def t_ping(a):
    n = "-n" if platform.system() == "Windows" else "-c"
    return run([["ping", n, "4", a["host"]]], 20)
def t_traceroute(a):
    return run([["traceroute", "-m", "15", a["host"]], ["tracepath", "-m", "15", a["host"]]], 60)
def t_whois(a):
    # whois protocol (RFC 3912): TCP port 43, send "query\r\n", read until close
    ref = tcp_talk("whois.iana.org", 43, (a["host"] + "\r\n").encode(), 8, 6000)
    m = re.search(r"whois:\s+(\S+)", ref)
    if m: return f"[IANA referred to {m.group(1)}]\n" + tcp_talk(m.group(1), 43, (a["host"] + "\r\n").encode(), 8, 8000)
    return ref
def t_finger(a):
    # finger protocol (RFC 1288): TCP port 79, send "user\r\n"
    return tcp_talk(a["host"], 79, (a.get("user", "") + "\r\n").encode())
def t_telnet(a):
    # what telnet does at its core: open a TCP connection and read the banner
    return tcp_talk(a["host"], int(a.get("port", 23)))
def t_ftp(a):
    f = ftplib.FTP(timeout=8); out = [f.connect(a["host"], 21)]
    out.append(f.login()); out.append("--- LIST ---"); f.retrlines("LIST", out.append); f.quit()
    return "\n".join(out)

TOOLS = {"ifconfig": t_ifconfig, "netstat": t_netstat, "arp": t_arp, "ping": t_ping,
         "traceroute": t_traceroute, "whois": t_whois, "finger": t_finger,
         "telnet": t_telnet, "ftp": t_ftp}
NEEDS_HOST = {"ping", "traceroute", "whois", "finger", "telnet", "ftp"}

def socket_demo():
    """Run a TCP echo server and client on localhost, logging each system call."""
    log = []; ready = threading.Event(); port = []
    def server():
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM); log.append("server: socket(AF_INET, SOCK_STREAM)")
        s.bind(("127.0.0.1", 0)); port.append(s.getsockname()[1]); log.append(f"server: bind(127.0.0.1:{port[0]})")
        s.listen(1); log.append("server: listen(1)"); ready.set()
        c, addr = s.accept(); log.append(f"server: accept() -> client {addr[0]}:{addr[1]}")
        data = c.recv(1024); log.append(f"server: recv() -> {data!r}")
        c.sendall(data.upper()); log.append("server: send() -> echoed in UPPERCASE")
        c.close(); s.close(); log.append("server: close()")
    t = threading.Thread(target=server); t.start(); ready.wait()
    c = socket.socket(socket.AF_INET, socket.SOCK_STREAM); log.append("client: socket(AF_INET, SOCK_STREAM)")
    c.connect(("127.0.0.1", port[0])); log.append(f"client: connect(127.0.0.1:{port[0]})  [3-way handshake]")
    c.sendall(b"hello from MKU"); log.append("client: send('hello from MKU')")
    log.append(f"client: recv() -> {c.recv(1024)!r}"); c.close(); log.append("client: close()"); t.join()
    return "\n".join(log)

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def send(self, code, body, ctype="text/plain; charset=utf-8"):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        u = urlparse(self.path); q = {k: v[0] for k, v in parse_qs(u.query).items()}
        if u.path in ("/", "/index.html"):
            return self.send(200, open("static/index.html", "rb").read(), "text/html; charset=utf-8")
        if u.path == "/api/socketdemo": return self.send(200, socket_demo())
        if u.path == "/api/run":
            tool = q.get("tool", "")
            if tool not in TOOLS: return self.send(400, "unknown tool")
            if tool in NEEDS_HOST and not HOST_RE.match(q.get("host", "")):
                return self.send(400, "enter a valid hostname or IP (letters, digits, . - :)")
            if "user" in q and not re.match(r"^[\w.\-]{0,32}$", q["user"]): return self.send(400, "bad user")
            if "port" in q and not q["port"].isdigit(): return self.send(400, "bad port")
            try: return self.send(200, TOOLS[tool](q))
            except Exception as e: return self.send(200, f"ERROR: {type(e).__name__}: {e}")
        self.send(404, "not found")

if __name__ == "__main__":
    print("NetLab on http://127.0.0.1:8080  (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", 8080), H).serve_forever()
