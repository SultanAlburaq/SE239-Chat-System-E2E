"""Threaded TCP relay. Private message bodies remain encrypted."""
import argparse, base64, json, socket, threading, re
clients = {}  # username -> (socket, public key, write lock)
lock = threading.RLock()

def send(conn, guard, msg):
    with guard: conn.sendall((json.dumps(msg)+'\n').encode())

def deliver(entry, msg):
    try: send(entry[0], entry[2], msg)
    except OSError: pass

def roster():
    with lock:
        msg = {'type':'users','online':{name:entry[1] for name,entry in clients.items()}}
        for entry in clients.values(): deliver(entry,msg)

def handle_client(conn, address):
    name = None
    guard = threading.Lock()
    conn.settimeout(10)
    def reply(kind, **fields): send(conn,guard,{'type':kind,**fields})
    try:
        with conn.makefile('rb') as reader:
            reply('welcome',message='Join with a username and public key.')
            while True:
                line = reader.readline(16385)
                if not line: break
                if len(line)>16384 or not line.endswith(b'\n'):
                    reply('error',message='Message too large'); break
                try:
                    msg=json.loads(line)
                    if not isinstance(msg,dict): raise ValueError()
                except (ValueError,UnicodeError):
                    reply('error',message='Invalid JSON message'); continue
                kind=msg.get('type')
                if kind=='quit': break
                if kind=='join' and name is None:
                    requested=msg.get('username'); key=msg.get('key')
                    try:
                        if not isinstance(requested,str) or not re.fullmatch(r'[A-Za-z0-9_]{1,24}',requested): raise ValueError()
                        if len(base64.b64decode(key,validate=True))!=32: raise ValueError()
                    except (ValueError,TypeError):
                        reply('error',message='Invalid username or public key'); continue
                    with lock:
                        if any(n.lower()==requested.lower() for n in clients):
                            reply('error',message='Username already in use'); continue
                        name=requested; clients[name]=(conn,key,guard)
                        reply('joined',username=name); roster()
                    conn.settimeout(None)
                    print(f'Joined: {name}',flush=True)
                elif name is None: reply('error',message='Join first')
                elif kind=='list': roster()
                elif kind=='private':
                    target=msg.get('to'); payload=msg.get('payload')
                    try:
                        if not isinstance(target,str) or target==name or not isinstance(payload,str): raise ValueError()
                        if not 28<=len(base64.b64decode(payload,validate=True))<=9000: raise ValueError()
                    except (ValueError,TypeError):
                        reply('error',message='Invalid private message'); continue
                    with lock: entry=clients.get(target)
                    if entry is None: reply('error',message='Recipient offline'); continue
                    try:
                        send(entry[0],entry[2],{'type':'private','from':name,'to':target,'payload':payload})
                        reply('sent',to=target)
                    except OSError: reply('error',message='Recipient disconnected')
                else: reply('error',message='Unknown or invalid message type')
    except (OSError,ValueError): pass
    finally:
        with lock:
            if name is not None: clients.pop(name,None); roster()
        conn.close(); print(f'Disconnected: {name or address}',flush=True)

def main():
    p=argparse.ArgumentParser(); p.add_argument('--host',default='127.0.0.1'); p.add_argument('--port',type=int,default=5000); a=p.parse_args()
    with socket.socket() as server:
        server.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); server.bind((a.host,a.port)); server.listen()
        print(f'Server listening on {a.host}:{a.port}',flush=True)
        try:
            while True:
                conn,address=server.accept(); threading.Thread(target=handle_client,args=(conn,address),daemon=True).start()
        except KeyboardInterrupt: print('Server stopped')
if __name__=='__main__': main()
