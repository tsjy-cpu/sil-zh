import os, pty, time, select, signal, re
pid, fd = pty.fork()
if pid == 0:
    os.environ['TERM']='xterm-256color'; os.environ['LANG']='en_US.UTF-8'
    os.chdir(os.path.expanduser('~/sil-zh'))
    os.execv(os.path.expanduser('~/sil-zh/sil'), ['sil'])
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
    return s
pump(3)
os.write(fd,b'a'); pump(4)
os.write(fd,b' '); pump(2)
os.write(fd,b'?'); p1=pump(2)
os.write(fd,b' '); p2=pump(2)
os.write(fd,b' '); p3=pump(2)
out = '=== Sil-Q 帮助第 1 页 ===\n'+plain(p1)+'\n=== 第 2 页 ===\n'+plain(p2)+'\n=== 第 3 页 ===\n'+plain(p3)
path=os.path.expanduser('~/storage/shared/Download/DSH-Go/sil-help-test.txt')
open(path,'w',encoding='utf-8').write(out)
print('saved', path, len(out))
try: os.kill(pid, signal.SIGTERM)
except Exception: pass
