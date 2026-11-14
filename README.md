# Chat System with E2E

A Python client-server chat application with end-to-end encryption.

## Project Overview

We propose a simple chat application for students and small teams who want to exchange private text messages. Our aim is to let users communicate through a central server without giving that server access to the contents of their conversations.

The project will combine Python client-server networking with end-to-end encryption (E2E).

## Main Features

- Private text messaging between connected users.
- Client-side encryption and decryption.
- Local private-key handling.
- Online-user list.
- Basic connection, disconnection, and invalid-message handling.

## Technologies

Python, TCP sockets, threading, and an established cryptography library. Specific packages and encryption methods will be selected during the design phase.

## Scope

The first version will focus on one-to-one text messaging and several simultaneous clients. File sharing, voice/video calls, and encrypted group chat are outside the initial scope.

## Running the Phase II Prototype

The current Phase II prototype demonstrates TCP client-server communication and multiple simultaneous clients. End-to-end encryption is planned for a later milestone and is not implemented in this prototype.

Start the server:

```bash
python server.py
```

In three separate terminals, start clients:

```bash
python client.py --username Sultan
python client.py --username Talal
python client.py --username Ahmed
```

Run the integration check:

```bash
python tests/demo_check.py
```
