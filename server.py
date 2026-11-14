#!/usr/bin/env python3
"""Simple threaded TCP chat server for the SE239 Phase II milestone."""
import argparse
import json
import socket
import threading

clients = {}  # socket -> username
lock = threading.Lock()


def send_message(sock, payload):
    sock.sendall((json.dumps(payload) + "\n").encode("utf-8"))


def broadcast(payload, exclude=None):
    data = (json.dumps(payload) + "\n").encode("utf-8")
    with lock:
        recipients = [s for s in clients if s is not exclude]
    for sock in recipients:
        try:
            sock.sendall(data)
        except OSError:
            pass


def handle_client(conn, address):
    username = None
    reader = conn.makefile("r", encoding="utf-8", newline="\n")
    try:
        send_message(conn, {"type": "welcome", "message": "Send a join message with a username."})
        for line in reader:
            try:
                msg = json.loads(line)
                if not isinstance(msg, dict):
                    raise ValueError("Message must be a JSON object")
            except (json.JSONDecodeError, ValueError):
                send_message(conn, {"type": "error", "message": "Invalid message format"})
                continue

            kind = msg.get("type")
            if kind == "join":
                requested = str(msg.get("username", "")).strip()
                if not requested or len(requested) > 24:
                    send_message(conn, {"type": "error", "message": "Username must be 1–24 characters"})
                    continue
                with lock:
                    taken = requested.casefold() in (name.casefold() for name in clients.values())
                    if not taken:
                        clients[conn] = requested
                        username = requested
                    online = sorted(clients.values())
                if taken:
                    send_message(conn, {"type": "error", "message": "Username already in use"})
                    continue
                send_message(conn, {"type": "joined", "username": username, "online": online})
                broadcast({"type": "notice", "message": f"{username} joined"}, exclude=conn)
            elif kind == "chat":
                if username is None:
                    send_message(conn, {"type": "error", "message": "Join with a username first"})
                    continue
                text = str(msg.get("text", ""))[:2000]
                if text.strip():
                    broadcast({"type": "chat", "from": username, "text": text})
            elif kind == "list":
                with lock:
                    online = sorted(clients.values())
                send_message(conn, {"type": "users", "online": online})
            elif kind == "quit":
                break
            else:
                send_message(conn, {"type": "error", "message": "Unknown message type"})
    except (ConnectionError, OSError):
        pass
    finally:
        try:
            reader.close()
        except OSError:
            pass
        with lock:
            old_name = clients.pop(conn, None)
        if old_name:
            broadcast({"type": "notice", "message": f"{old_name} left"}, exclude=conn)
        conn.close()
        print(f"Disconnected: {address} ({old_name or 'not logged in'})", flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    args = parser.parse_args()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind((args.host, args.port))
        server.listen()
        print(f"Server listening on {args.host}:{args.port}", flush=True)
        while True:
            conn, address = server.accept()
            print(f"Connection from {address}", flush=True)
            threading.Thread(target=handle_client, args=(conn, address), daemon=True).start()


if __name__ == "__main__":
    main()
