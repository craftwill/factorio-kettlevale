"""Check free memory and competing Windows processes before renders and local tests."""
import ctypes as c, time, os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
kernel=c.WinDLL('kernel32',use_last_error=True)
kernel.CreateToolhelp32Snapshot.restype=c.c_void_p
class Entry(c.Structure):
    _fields_=[('size',c.c_uint),('uses',c.c_uint),('pid',c.c_uint),('heap',c.c_void_p),('mod',c.c_uint),('threads',c.c_uint),('ppid',c.c_uint),('pri',c.c_long),('flags',c.c_uint),('exe',c.c_wchar*260)]
def rendering():
    return 'bpy' in sys.modules or os.getenv('FARM_RENDER')=='1' or Path(sys.argv[0]).name=='material_pass.py'
def conflict(render=False):
    games=0
    snap=c.c_void_p(kernel.CreateToolhelp32Snapshot(2,0))
    if snap.value==c.c_void_p(-1).value: raise c.WinError()
    try:
        p=Entry()
        p.size=c.sizeof(p)
        if not kernel.Process32FirstW(snap,c.byref(p)):raise c.WinError()
        while True:
            exe=p.exe.lower()
            if p.pid!=os.getpid():
                if exe=='blender.exe' or render and exe.startswith('escapefromtarkov'):return p.exe
                if exe=='factorio.exe':
                    games+=1
                    if not render or games>1:return p.exe
            if not kernel.Process32NextW(snap,c.byref(p)):return ''
    finally:kernel.CloseHandle(snap)
def available():
    mem=(c.c_ulonglong*8)()
    mem[0]=64
    if not kernel.GlobalMemoryStatusEx(c.byref(mem)):raise c.WinError()
    return mem[2]/2**30
def status(msg):
    with (ROOT/'design/STATUS.md').open('a',encoding='utf8') as f:f.write(time.strftime('%H:%M ')+msg+'\n')
def wait(what,timeout=None):
    start=time.monotonic()
    (ROOT/"renders/blob-pass").mkdir(parents=True,exist_ok=True)
    while True:
        busy=conflict(rendering())
        free=available()
        ok=free>=3.5 and not busy
        entry=f'{time.strftime("%H:%M:%S")} {free:.3f} GiB  {what}  '+('ready' if ok else 'waiting '+busy)
        with (ROOT/'renders/blob-pass/memory.log').open('a') as log:print(entry,file=log)
        if ok:return
        print(entry,flush=True)
        if os.getenv('FARM_SHORT_RENDER') and 'bpy' in sys.modules:
            print('FARM_RELEASE_MEMORY',flush=True)
            raise RuntimeError('Retry this frame after freeing the renderer')
        if timeout is not None and time.monotonic()-start>=timeout:
            status(f'{what} still waiting after {timeout/60:g} minutes. {free:.3f} GiB free. {busy}')
            raise TimeoutError(what)
        time.sleep(60 if timeout is None else min(12,max(0,timeout-(time.monotonic()-start))))
if __name__=='__main__':wait(' '.join(sys.argv[1:]))
