"""Tkinter graphical client; networking events cross into Tk via a queue."""
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import queue, threading
from client import ChatClient
from encryption import fingerprint

class App:
    def __init__(self, root):
        self.root=root; root.title('SE239 | Private Chat'); root.geometry('850x620'); root.minsize(650,480)
        self.events=queue.Queue(); self.client=None; self.generation=0
        top=ttk.Frame(root,padding=12); top.pack(fill='x')
        self.host=tk.StringVar(value='127.0.0.1'); self.port=tk.StringVar(value='5000'); self.name=tk.StringVar()
        for label,var,width in [('Host',self.host,17),('Port',self.port,7),('Username',self.name,15)]:
            ttk.Label(top,text=label).pack(side='left',padx=3); ttk.Entry(top,textvariable=var,width=width).pack(side='left',padx=3)
        self.connect_button=ttk.Button(top,text='Connect',command=self.connect); self.connect_button.pack(side='left',padx=5)
        ttk.Button(top,text='Disconnect',command=self.disconnect).pack(side='left')
        self.status=tk.StringVar(value='Disconnected'); ttk.Label(root,textvariable=self.status,padding=(12,0)).pack(anchor='w')
        body=ttk.Frame(root,padding=12); body.pack(fill='both',expand=True)
        side=ttk.Frame(body); side.pack(side='left',fill='y',padx=(0,12)); ttk.Label(side,text='Online users').pack(anchor='w')
        self.users=tk.Listbox(side,width=23,exportselection=False); self.users.pack(fill='y',expand=True)
        ttk.Button(side,text='Verify selected user',command=self.verify).pack(fill='x',pady=4)
        ttk.Button(side,text='Refresh users',command=lambda:self.action(lambda:self.client.send({'type':'list'}))).pack(fill='x')
        ttk.Button(side,text='My fingerprint',command=self.show_key).pack(fill='x',pady=4)
        self.chat=tk.Text(body,wrap='word',state='disabled',font=('TkDefaultFont',12)); self.chat.pack(side='left',fill='both',expand=True)
        bottom=ttk.Frame(root,padding=12); bottom.pack(fill='x'); self.message=ttk.Entry(bottom); self.message.pack(side='left',fill='x',expand=True); self.message.bind('<Return>',lambda _:self.send())
        ttk.Button(bottom,text='Send private message',command=self.send).pack(side='left',padx=5)
        root.protocol('WM_DELETE_WINDOW',self.exit); root.after(80,self.poll)
    def log(self,text):
        self.chat.configure(state='normal'); self.chat.insert('end',text+'\n'); self.chat.see('end'); self.chat.configure(state='disabled')
    def connect(self):
        if self.client: return
        try:
            host=self.host.get(); port=int(self.port.get()); self.generation+=1; gen=self.generation
            c=ChatClient(self.name.get().strip(),lambda m:self.events.put((gen,m))); self.client=c
        except ValueError as e: messagebox.showerror('Login',str(e)); return
        self.connect_button.configure(state='disabled'); self.status.set('Connecting…')
        def worker():
            try: c.connect(host,port)
            except (OSError,ValueError) as e: self.events.put((gen,{'type':'failed','message':str(e)}))
        threading.Thread(target=worker,daemon=True).start()
    def disconnect(self):
        c=self.client; self.client=None; self.generation+=1
        if c: threading.Thread(target=c.close,daemon=True).start()
        self.users.delete(0,'end'); self.status.set('Disconnected'); self.connect_button.configure(state='normal')
    def action(self,fn):
        try:
            if not self.client or not self.client.joined: raise ValueError('Connect and log in first')
            fn()
        except (ValueError,OSError) as e: messagebox.showerror('Chat',str(e))
    def selected(self):
        selection=self.users.curselection()
        if not selection: raise ValueError('Select an online user')
        return self.users.get(selection[0]).split(' ')[0]
    def show_key(self):
        def run():
            key=fingerprint(self.client.identity.public); self.root.clipboard_clear(); self.root.clipboard_append(key); messagebox.showinfo('Your fingerprint (copied)',key+'\nShare directly with your peer.')
        self.action(run)
    def verify(self):
        def run():
            name=self.selected(); expected=simpledialog.askstring('Verify '+name,'Paste fingerprint obtained directly from this peer:')
            if expected is not None: self.client.verify(name,expected); self.refresh(); self.log('Verified '+name)
        self.action(run)
    def refresh(self):
        selected=None
        if self.users.curselection(): selected=self.selected()
        self.users.delete(0,'end')
        with self.client.guard:
            for name,key in sorted(self.client.online.items()):
                if name==self.client.username: continue
                self.users.insert('end',name+(' [verified]' if self.client.verified.get(name)==key else ' [unverified]'))
                if name==selected: self.users.selection_set('end')
    def send(self):
        def run():
            name=self.selected(); text=self.message.get(); self.client.private(name,text); self.log(f'Me → {name} (submitted): {text}'); self.message.delete(0,'end')
        self.action(run)
    def poll(self):
        while True:
            try: gen,m=self.events.get_nowait()
            except queue.Empty: break
            if gen!=self.generation: continue
            kind=m['type']
            if kind=='joined': self.status.set('Connected as '+m['username']); self.log('Joined. Verify peers before sending.')
            elif kind=='users': self.refresh()
            elif kind=='private': self.log(m['from']+' → Me: '+m['text'])
            elif kind=='sent': self.log('Relay forwarded message to '+m['to'])
            elif kind in ('error','failed'): 
                self.log('Error: '+m['message'])
                if kind=='failed' or not self.client.joined: self.disconnect()
            elif kind=='disconnected': self.log('Connection closed'); self.disconnect()
        self.root.after(80,self.poll)
    def exit(self): self.disconnect(); self.root.destroy()
if __name__=='__main__':
    root=tk.Tk(); App(root); root.mainloop()
