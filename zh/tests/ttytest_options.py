import os, pty, time, select, signal, re
pid, fd = pty.fork()
if pid == 0:
    os.environ['TERM']='xterm-256color'; os.environ['LANG']='en_US.UTF-8'
    os.chdir(os.path.expanduser('~'))
    os.execv(os.path.expanduser('~/../usr/bin/silq'), ['silq', 'zh', '-uU0_a653'])
def pump(sec):
    out=b''; t0=time.time()
    while time.time()-t0<sec:
        r,_,_=select.select([fd],[],[],0.2)
        if r:
            try: d=os.read(fd,65536)
            except OSError: return out
            if not d: return out
            out+=d
    return out
def plain(d):
    s=d.decode('utf-8',errors='replace')
    s=re.sub(r'\x1b\[[0-9;?]*[A-Za-z]|\x1b[()][A-Za-z0-9]', ' ', s)
    return ' '.join(s.split())
pump(7)
os.write(fd, b'O'); pump(1)
os.write(fd, b'a'); d=pump(2); print('INTERFACE:', plain(d)[:1000])
os.write(fd, b'\x1b'); pump(1)
os.write(fd, b'b'); d=pump(2); print('VISUAL:', plain(d)[:1000])
try: os.kill(pid, signal.SIGTERM)
except Exception: pass
