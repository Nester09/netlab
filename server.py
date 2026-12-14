#!/usr/bin/env python3
"""NetLab: local teaching interface for basic network commands and TCP sockets."""

import ftplib
import json
import platform
import re
import shutil
import socket
import subprocess
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"
PORT = 8080
HOST_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.:-]{0,252}$")
USER_RE = re.compile(r"^[A-Za-z0-9_.-]{0,32}$")


def run_command(candidates, timeout=20):
    """Run the first installed command from a list of argument lists."""
    for command in candidates:
        if not shutil.which(command[0]):
            continue
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=timeout,
                check=False,
            )
            output = result.stdout + result.stderr
            if not output.strip():
                output = "Command completed without output."
            return f"$ {' '.join(command)}\n{output.strip()}\n\nExit code: {result.returncode}"
        except subprocess.TimeoutExpired:
            return f"$ {' '.join(command)}\nThe command timed out after {timeout} seconds."
        except OSError as error:
            return f"Could not run command: {error}"
    names = ", ".join(command[0] for command in candidates)
    return f"Required command not found. Checked: {names}. See README.md for setup notes."


def tcp_request(host, port, message=b"", timeout=6, max_bytes=8192):
    """Small TCP client example used by the protocol demonstrations."""
    received = bytearray()
    with socket.create_connection((host, port), timeout=timeout) as connection:
        connection.settimeout(timeout)
        if message:
            connection.sendall(message)
        while len(received) < max_bytes:
            try:
                chunk = connection.recv(min(2048, max_bytes - len(received)))
            except socket.timeout:
                break
            if not chunk:
                break
            received.extend(chunk)
    return received.decode("utf-8", errors="replace")


def tool_ifconfig(_args):
    return run_command([["ifconfig"], ["ip", "addr"]])


def tool_netstat(_args):
    return run_command([["netstat", "-tuln"], ["ss", "-tuln"]])


def tool_arp(_args):
    return run_command([["arp", "-a"], ["ip", "neigh"]])


def tool_ping(args):
    count_flag = "-n" if platform.system() == "Windows" else "-c"
    return run_command([["ping", count_flag, "4", args["host"]]], timeout=20)


def tool_traceroute(args):
    if platform.system() == "Windows":
        return run_command([["tracert", "-h", "12", args["host"]]], timeout=45)
    return run_command(
        [["traceroute", "-m", "12", "-w", "2", args["host"]],
         ["tracepath", "-m", "12", args["host"]]],
        timeout=45,
    )


def tool_whois(args):
    if shutil.which("whois"):
        return run_command([["whois", args["host"]]], timeout=12)
    response = tcp_request("whois.iana.org", 43, (args["host"] + "\r\n").encode(), timeout=8)
    referral = re.search(r"(?im)^whois:\s*(\S+)", response)
    if referral:
        server = referral.group(1)
        if HOST_RE.fullmatch(server):
            details = tcp_request(server, 43, (args["host"] + "\r\n").encode(), timeout=8)
            return f"IANA referral: {server}\n\n{details}"
    return response or "The WHOIS server returned no response."


def tool_finger(args):
    user = args.get("user", "")
    return tcp_request(args["host"], 79, (user + "\r\n").encode(), timeout=5)


def tool_telnet(args):
    port = int(args.get("port", "23"))
    return tcp_request(args["host"], port, timeout=5)


def tool_ftp(args):
    """Connect to an FTP server and request its public directory listing."""
    connection = ftplib.FTP()
    try:
        welcome = connection.connect(args["host"], 21, timeout=8)
        login = connection.login()  # Anonymous login where supported by the server.
        lines = [welcome, login, "Directory listing:"]
        connection.retrlines("LIST", lines.append)
        return "\n".join(lines)
    finally:
        try:
            connection.quit()
        except (OSError, ftplib.Error):
            connection.close()


TOOLS = {
    "ifconfig": tool_ifconfig,
    "netstat": tool_netstat,
    "arp": tool_arp,
    "ping": tool_ping,
    "traceroute": tool_traceroute,
    "whois": tool_whois,
    "finger": tool_finger,
    "telnet": tool_telnet,
    "ftp": tool_ftp,
}
HOST_TOOLS = {"ping", "traceroute", "whois", "finger", "telnet", "ftp"}


def socket_demo():
    """Run a local TCP echo exchange and return a teaching log."""
    log = []
    ready = threading.Event()
    server_state = {"port": None, "error": None}

    def server_task():
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
                log.append("SERVER  socket(AF_INET, SOCK_STREAM) -> TCP socket created")
                server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                server_socket.bind((HOST, 0))
                server_state["port"] = server_socket.getsockname()[1]
                log.append(f"SERVER  bind({HOST}, {server_state['port']})")
                server_socket.listen(1)
                log.append("SERVER  listen(1) -> waiting for a client")
                ready.set()
                client_socket, address = server_socket.accept()
                with client_socket:
                    log.append(f"SERVER  accept() -> connection from {address[0]}:{address[1]}")
                    data = client_socket.recv(1024)
                    log.append(f"SERVER  recv() -> {data.decode(errors='replace')!r}")
                    client_socket.sendall(data.upper())
                    log.append("SERVER  send() -> reply sent in uppercase")
                log.append("SERVER  close() -> client and listening sockets closed")
        except OSError as error:
            server_state["error"] = str(error)
            ready.set()

    worker = threading.Thread(target=server_task, daemon=True)
    worker.start()
    ready.wait(timeout=3)
    if server_state["error"]:
        return f"Socket demonstration failed: {server_state['error']}"
    if server_state["port"] is None:
        return "Socket demonstration could not start the local server."

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
            log.append("CLIENT  socket(AF_INET, SOCK_STREAM) -> TCP socket created")
            client.settimeout(3)
            client.connect((HOST, server_state["port"]))
            log.append(f"CLIENT  connect({HOST}, {server_state['port']}) -> connected")
            client.sendall(b"Hello from MKU Group 08")
            log.append("CLIENT  send() -> message sent")
            reply = client.recv(1024)
            log.append(f"CLIENT  recv() -> {reply.decode(errors='replace')!r}")
        log.append("CLIENT  close() -> connection closed")
    except OSError as error:
        log.append(f"CLIENT  error: {error}")
    worker.join(timeout=3)
    return "\n".join(log)


class NetLabHandler(BaseHTTPRequestHandler):
    def log_message(self, _format, *_args):
        return

    def send_text(self, status, message, content_type="text/plain; charset=utf-8"):
        body = message.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        request = urlparse(self.path)
        query = {key: values[0] for key, values in parse_qs(request.query).items()}

        if request.path in ("/", "/index.html"):
            page = ROOT / "static" / "index.html"
            return self.send_text(200, page.read_text(encoding="utf-8"), "text/html; charset=utf-8")

        if request.path == "/api/socketdemo":
            return self.send_text(200, socket_demo())

        if request.path == "/api/run":
            tool = query.get("tool", "")
            if tool not in TOOLS:
                return self.send_text(400, "Unknown tool selected.")
            host = query.get("host", "")
            if tool in HOST_TOOLS and not HOST_RE.fullmatch(host):
                return self.send_text(400, "Enter a valid hostname or IP address.")
            if "user" in query and not USER_RE.fullmatch(query["user"]):
                return self.send_text(400, "Username contains unsupported characters.")
            if tool == "telnet":
                port_text = query.get("port", "23")
                if not port_text.isdigit() or not 1 <= int(port_text) <= 65535:
                    return self.send_text(400, "Port must be a number from 1 to 65535.")
            try:
                return self.send_text(200, TOOLS[tool](query))
            except (OSError, ValueError, ftplib.Error, socket.timeout) as error:
                return self.send_text(200, f"The request could not be completed: {type(error).__name__}: {error}")
            except Exception as error:  # Keep an unexpected failure visible during the lab.
                return self.send_text(500, f"Unexpected error: {type(error).__name__}: {error}")

        return self.send_text(404, "Page not found.")


def main():
    print(f"NetLab is running at http://{HOST}:{PORT}")
    print("Local teaching server. Press Ctrl+C to stop.")
    server = ThreadingHTTPServer((HOST, PORT), NetLabHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping NetLab...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
