#!/usr/bin/env python3
"""Command-line client for the SE239 Phase II chat prototype."""
import argparse
import json
import socket
import threading


def send(sock, payload):
    sock.sendall((json.dumps(payload) + "\n").encode("utf-8"))


def receive_messages(sock, stop):
    reader = sock.makefile("r", encoding="utf-8")
    try:
        for line in reader:
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                print("[server] Received an invalid response")
                continue
            kind = msg.get("type")
            if kind == "chat":
                print(f"[{msg.get('from', '?')}] {msg.get('text', '')}")
            elif kind == "notice":
                print(f"[*] {msg.get('message', '')}")
            elif kind == "users":
                print("Online: " + ", ".join(msg.get("online", [])))
            elif kind == "error":
                print("[error] " + msg.get("message", "Unknown error"))
            elif kind == "joined":
                print("Joined as " + msg.get("username", ""))
                print("Online: " + ", ".join(msg.get("online", [])))
            elif kind == "welcome":
                print("[server] " + msg.get("message", "Connected"))
    except OSError:
        pass
    finally:
        stop.set()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=5000)
    parser.add_argument("--username", required=True)
    args = parser.parse_args()
    stop = threading.Event()
    with socket.create_connection((args.host, args.port)) as sock:
        thread = threading.Thread(target=receive_messages, args=(sock, stop), daemon=True)
        thread.start()
        # The welcome message is sent before join; TCP preserves this order.
        send(sock, {"type": "join", "username": args.username})
        print("Type a message, /users to list users, or /quit to exit.")
        try:
            while not stop.is_set():
                text = input()
                if text == "/quit":
                    send(sock, {"type": "quit"})
                    break
                elif text == "/users":
                    send(sock, {"type": "list"})
                elif text.strip():
                    send(sock, {"type": "chat", "text": text})
        except (EOFError, KeyboardInterrupt):
            try:
                send(sock, {"type": "quit"})
            except OSError:
                pass


if __name__ == "__main__":
    main()
