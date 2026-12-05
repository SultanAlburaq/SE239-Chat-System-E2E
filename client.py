"""Reusable chat connection and terminal interface."""
import argparse, json, socket, threading, re
from encryption import Identity, fingerprint

class ChatClient:
    def __init__(self, username, callback):
        if not re.fullmatch(r'[A-Za-z0-9_]{1,24}',username): raise ValueError('Use 1–24 letters, digits or underscores')
        self.username=username; self.callback=callback; self.identity=Identity(); self.online={}; self.verified={}; self.sock=None; self.guard=threading.RLock(); self.joined=False
    def connect(self,host,port):
        self.sock=socket.create_connection((host,port),timeout=5); self.sock.settimeout(None)
        self.send({'type':'join','username':self.username,'key':self.identity.public})
        threading.Thread(target=self.receive,daemon=True).start()
    def send(self,msg):
        with self.guard:
            if self.sock is None: raise ValueError('Not connected')
            self.sock.sendall((json.dumps(msg)+'\n').encode())
    def verify(self,name,expected):
        with self.guard:
            key=self.online.get(name)
            if not key or fingerprint(key)!=expected.strip().lower(): raise ValueError('Fingerprint does not match')
            self.verified[name]=key
    def private(self,name,text):
        if not text.strip() or len(text.encode())>8000: raise ValueError('Message must contain 1–8000 UTF-8 bytes')
        with self.guard:
            if not self.joined: raise ValueError('Join first')
            key=self.online.get(name)
            if not key or self.verified.get(name)!=key: raise ValueError('Verify the recipient fingerprint first')
            self.send({'type':'private','to':name,'payload':self.identity.encrypt(key,text,self.username,name)})
    def receive(self):
        sock=self.sock
        try:
            with sock.makefile('rb') as reader:
                while True:
                    line=reader.readline(16385)
                    if not line: break
                    if len(line)>16384: raise ValueError('Oversized response')
                    msg=json.loads(line); kind=msg['type']
                    with self.guard:
                        if kind=='joined': self.joined=True
                        elif kind=='users':
                            self.online=msg['online']; self.verified={n:k for n,k in self.verified.items() if self.online.get(n)==k}
                        elif kind=='private':
                            sender=msg['from']; key=self.online.get(sender)
                            try:
                                if not key or self.verified.get(sender)!=key: raise ValueError('Unverified sender')
                                if msg['to']!=self.username: raise ValueError('Wrong recipient')
                                msg['text']=self.identity.decrypt(key,msg.pop('payload'),sender,self.username)
                            except Exception:
                                msg={'type':'error','message':f'Message from {sender} rejected: unverified key or invalid ciphertext'}
                    self.callback(msg)
        except (OSError,ValueError,KeyError): pass
        finally:
            self.close(False); self.callback({'type':'disconnected'})
    def close(self,notify=True):
        with self.guard:
            if self.sock is not None:
                if notify:
                    try: self.send({'type':'quit'})
                    except OSError: pass
                try: self.sock.shutdown(socket.SHUT_RDWR)
                except OSError: pass
                self.sock.close(); self.sock=None
            self.joined=False

def main():
    p=argparse.ArgumentParser(); p.add_argument('--host',default='127.0.0.1'); p.add_argument('--port',type=int,default=5000); p.add_argument('--username',required=True); a=p.parse_args()
    def show(m):
        if m['type']=='private': print(f"{m['from']}: {m['text']}")
        else: print(m)
    c=ChatClient(a.username,show); c.connect(a.host,a.port)
    print('Your fingerprint:',fingerprint(c.identity.public)); print('/verify NAME FINGERPRINT | /msg NAME TEXT | /users | /quit')
    try:
        while True:
            line=input(); parts=line.split(maxsplit=2)
            try:
                if line=='/quit': break
                if line=='/users': c.send({'type':'list'})
                elif len(parts)==3 and parts[0]=='/verify': c.verify(parts[1],parts[2]); print('Verified')
                elif len(parts)==3 and parts[0]=='/msg': c.private(parts[1],parts[2])
                else: print('Invalid command')
            except (ValueError,OSError) as e: print(e)
    except (EOFError,KeyboardInterrupt): pass
    finally: c.close()
if __name__=='__main__': main()
