#!/usr/bin/env python3
"""NetLab: local practical interface for Unix commands and network programming."""

import ftplib
import json
import os
import platform
import re
import shlex
import shutil
import socket
import stat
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
WORKSPACE = ROOT / "lab-workspace"
WORKSPACE.mkdir(exist_ok=True)
WELCOME_FILE = WORKSPACE / "welcome.txt"
if not WELCOME_FILE.exists():
    WELCOME_FILE.write_text(
        "Welcome to the NetLab Unix workspace.\n"
        "Use the terminal to practise basic file and directory commands.\n",
        encoding="utf-8",
    )
UNIX_CWD = WORKSPACE.resolve()
UNIX_LOCK = threading.Lock()


def run_command(candidates, timeout=20):
    """Run the first installed command from a list of fixed argument lists."""
    for command in candidates:
        if not shutil.which(command[0]):
            continue
        try:
            result = subprocess.run(
                command, capture_output=True, text=True, timeout=timeout, check=False
            )
            output = (result.stdout + result.stderr).strip()
            if not output:
                output = "Command completed without output."
            status = "Success" if result.returncode == 0 else f"Exit code {result.returncode}"
            return f"$ {' '.join(command)}\n{output}\n\n{status}"
        except subprocess.TimeoutExpired:
            return f"$ {' '.join(command)}\nCommand timed out after {timeout} seconds."
        except OSError as error:
            return f"Could not run command: {error}"
    names = ", ".join(command[0] for command in candidates)
    return f"Required command not found. Checked: {names}. See the README for setup notes."


def tcp_request(host, port, message=b"", timeout=6, max_bytes=8192):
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
         ["tracepath", "-m", "12", args["host"]]], timeout=45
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
    return tcp_request(args["host"], 79, (args.get("user", "") + "\r\n").encode(), timeout=5)


def tool_telnet(args):
    return tcp_request(args["host"], int(args.get("port", "23")), timeout=5)


def tool_ftp(args):
    """Connect to an FTP server using anonymous access and request a listing."""
    connection = ftplib.FTP()
    try:
        welcome = connection.connect(args["host"], 21, timeout=8)
        login = connection.login()
        lines = [welcome, login, "Directory listing:"]
        connection.retrlines("LIST", lines.append)
        return "\n".join(lines)
    finally:
        try:
            connection.quit()
        except (OSError, ftplib.Error):
            connection.close()


TOOLS = {
    "ifconfig": tool_ifconfig, "netstat": tool_netstat, "arp": tool_arp,
    "ping": tool_ping, "traceroute": tool_traceroute, "whois": tool_whois,
    "finger": tool_finger, "telnet": tool_telnet, "ftp": tool_ftp,
}
HOST_TOOLS = {"ping", "traceroute", "whois", "finger", "telnet", "ftp"}


def socket_demo():
    """Run a short local TCP exchange and return a trace of the socket calls."""
    log = []
    ready = threading.Event()
    state = {"port": None, "error": None}

    def server_task():
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
                log.append("SERVER  socket(AF_INET, SOCK_STREAM) -> TCP socket created")
                server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                server_socket.bind((HOST, 0))
                state["port"] = server_socket.getsockname()[1]
                log.append(f"SERVER  bind({HOST}, {state['port']})")
                server_socket.listen(1)
                log.append("SERVER  listen(1) -> waiting for a client")
                ready.set()
                server_socket.settimeout(4)
                client_socket, address = server_socket.accept()
                with client_socket:
                    log.append(f"SERVER  accept() -> connection from {address[0]}:{address[1]}")
                    data = client_socket.recv(1024)
                    log.append(f"SERVER  recv() -> {data.decode(errors='replace')!r}")
                    client_socket.sendall(data.upper())
                    log.append("SERVER  send() -> uppercase reply sent")
                log.append("SERVER  close() -> sockets closed")
        except (OSError, socket.timeout) as error:
            state["error"] = str(error)
            ready.set()

    worker = threading.Thread(target=server_task, daemon=True)
    worker.start()
    if not ready.wait(timeout=3):
        return "Socket demonstration could not start the local server."
    if state["error"]:
        return f"Socket demonstration failed: {state['error']}"

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
            log.append("CLIENT  socket(AF_INET, SOCK_STREAM) -> TCP socket created")
            client.settimeout(4)
            client.connect((HOST, state["port"]))
            log.append(f"CLIENT  connect({HOST}, {state['port']}) -> connected")
            client.sendall(b"Hello from MKU Group 08")
            log.append("CLIENT  send() -> message sent")
            reply = client.recv(1024)
            log.append(f"CLIENT  recv() -> {reply.decode(errors='replace')!r}")
        log.append("CLIENT  close() -> connection closed")
    except OSError as error:
        log.append(f"CLIENT  error: {error}")
    worker.join(timeout=5)
    return "\n".join(log)


def workspace_path(value="."):
    """Resolve a path while keeping all Unix-lab file operations in the workspace."""
    candidate = (UNIX_CWD / value).resolve()
    root = WORKSPACE.resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        raise ValueError("That path is outside the NetLab workspace.")
    return candidate


def unix_help():
    return (
        "Available commands: pwd, ls, cd, mkdir, rmdir, touch, cat, cp, mv, rm, clear, help, man\n"
        "File operations are limited to the NetLab workspace.\n"
        "Examples: ls -la | mkdir practice | cd practice | touch notes.txt | pwd"
    )


MAN_PAGES = {
    "pwd": "pwd - print the current working directory\nUsage: pwd",
    "ls": "ls - list directory contents\nUsage: ls [-a] [-l] [path]\n-a includes hidden entries; -l shows file details.",
    "cd": "cd - change the current directory\nUsage: cd [directory]\nThe NetLab terminal keeps navigation inside its workspace.",
    "mkdir": "mkdir - create a directory\nUsage: mkdir directory",
    "rmdir": "rmdir - remove an empty directory\nUsage: rmdir directory",
    "touch": "touch - create an empty file if it does not exist\nUsage: touch filename",
    "cat": "cat - display the contents of a text file\nUsage: cat filename",
    "cp": "cp - copy a file\nUsage: cp source destination",
    "mv": "mv - move or rename a file\nUsage: mv source destination",
    "rm": "rm - remove a file\nUsage: rm filename",
    "clear": "clear - clear the terminal display\nUsage: clear",
}


def run_unix_line(line):
    """Interpret a small, safe subset of Unix commands without invoking a shell."""
    global UNIX_CWD
    if len(line) > 500:
        raise ValueError("Command is too long.")
    try:
        parts = shlex.split(line)
    except ValueError as error:
        raise ValueError(f"Could not parse command: {error}")
    if not parts:
        return {"output": "", "clear": False, "cwd": str(UNIX_CWD.relative_to(WORKSPACE.resolve()))}

    command, args = parts[0], parts[1:]
    with UNIX_LOCK:
        if command == "help":
            output = unix_help()
        elif command == "man":
            if not args:
                output = "Usage: man command\nTry: man ls"
            else:
                output = MAN_PAGES.get(args[0], f"No short manual entry for '{args[0]}'. Type 'help' to see supported commands.")
        elif command == "clear":
            return {"output": "", "clear": True, "cwd": str(UNIX_CWD.relative_to(WORKSPACE.resolve()))}
        elif command == "pwd":
            output = "/" + str(UNIX_CWD.relative_to(WORKSPACE.resolve())).replace("\\", "/") if UNIX_CWD != WORKSPACE.resolve() else "/"
        elif command == "ls":
            target_arg = next((a for a in args if not a.startswith("-")), ".")
            target = workspace_path(target_arg)
            if not target.exists():
                raise FileNotFoundError(f"ls: cannot access '{target_arg}': No such file or directory")
            entries = sorted(target.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())) if target.is_dir() else [target]
            entries = [item for item in entries if "-a" in args or "-la" in args or not item.name.startswith(".")]
            if "-l" in args or "-la" in args:
                rows = []
                for item in entries:
                    details = item.stat()
                    kind = stat.filemode(details.st_mode)
                    rows.append(f"{kind} {details.st_size:>8} {item.name}{'/' if item.is_dir() else ''}")
                output = "\n".join(rows) or "(empty directory)"
            else:
                output = "\n".join(item.name + ("/" if item.is_dir() else "") for item in entries) or "(empty directory)"
        elif command == "cd":
            target = workspace_path(args[0] if args else ".")
            if not target.is_dir():
                raise NotADirectoryError(f"cd: not a directory: {args[0] if args else '.'}")
            UNIX_CWD = target
            output = ""
        elif command == "mkdir":
            if not args:
                raise ValueError("mkdir: provide a directory name")
            for arg in args:
                workspace_path(arg).mkdir()
            output = "Directory created."
        elif command == "touch":
            if not args:
                raise ValueError("touch: provide a file name")
            for arg in args:
                target = workspace_path(arg)
                if target.exists() and target.is_dir():
                    raise IsADirectoryError(f"touch: is a directory: {arg}")
                target.touch(exist_ok=True)
            output = "File ready."
        elif command == "cat":
            if not args:
                raise ValueError("cat: provide a file name")
            chunks = []
            for arg in args:
                target = workspace_path(arg)
                if not target.is_file():
                    raise FileNotFoundError(f"cat: {arg}: no such file")
                if target.stat().st_size > 20000:
                    raise ValueError(f"cat: {arg}: file is larger than 20 KB")
                chunks.append(target.read_text(encoding="utf-8", errors="replace"))
            output = "".join(chunks).rstrip() or "(file is empty)"
        elif command in {"rm", "rmdir"}:
            if not args:
                raise ValueError(f"{command}: provide a target")
            for arg in args:
                target = workspace_path(arg)
                if command == "rm":
                    if target.is_dir():
                        raise IsADirectoryError(f"rm: {arg} is a directory; use rmdir for an empty directory")
                    target.unlink()
                else:
                    target.rmdir()
            output = "Target removed."
        elif command in {"cp", "mv"}:
            if len(args) != 2:
                raise ValueError(f"{command}: expected source and destination")
            source, destination = workspace_path(args[0]), workspace_path(args[1])
            if not source.is_file():
                raise FileNotFoundError(f"{command}: source file not found: {args[0]}")
            if destination.exists() and destination.is_dir():
                destination = destination / source.name
            if command == "cp":
                shutil.copy2(source, destination)
                output = "File copied."
            else:
                shutil.move(str(source), str(destination))
                output = "File moved."
        else:
            raise ValueError(f"{command}: command not supported. Type 'help' for available commands.")

        relative = str(UNIX_CWD.relative_to(WORKSPACE.resolve())).replace("\\", "/")
        return {"output": output, "clear": False, "cwd": "/" if relative == "." else "/" + relative}


class NetLabHandler(BaseHTTPRequestHandler):
    def log_message(self, _format, *_args):
        return

    def send_body(self, status, body, content_type="text/plain; charset=utf-8"):
        encoded = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)

    def send_text(self, status, message):
        self.send_body(status, message)

    def do_GET(self):
        request = urlparse(self.path)
        query = {key: values[0] for key, values in parse_qs(request.query).items()}
        if request.path in ("/", "/index.html"):
            page = ROOT / "static" / "index.html"
            return self.send_body(200, page.read_text(encoding="utf-8"), "text/html; charset=utf-8")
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
                return self.send_text(200, f"Request not completed: {type(error).__name__}: {error}")
            except Exception as error:
                return self.send_text(500, f"Unexpected error: {type(error).__name__}: {error}")
        return self.send_text(404, "Page not found.")

    def do_POST(self):
        if urlparse(self.path).path != "/api/unix":
            return self.send_text(404, "Endpoint not found.")
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length < 1 or length > 4096:
                raise ValueError("Invalid request size.")
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            line = payload.get("command", "")
            if not isinstance(line, str):
                raise ValueError("Command must be text.")
            result = run_unix_line(line)
            return self.send_body(200, json.dumps(result), "application/json; charset=utf-8")
        except (ValueError, OSError, json.JSONDecodeError) as error:
            return self.send_body(400, json.dumps({"error": str(error)}), "application/json; charset=utf-8")


def main():
    server = ThreadingHTTPServer((HOST, PORT), NetLabHandler)
    print(f"NetLab is running at http://{HOST}:{PORT}")
    print("Local teaching server. Press Ctrl+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping NetLab...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
