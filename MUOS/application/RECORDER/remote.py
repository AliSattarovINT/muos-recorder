import os, fcntl, select, struct, time, subprocess
from pathlib import Path

os.environ['XDG_RUNTIME_DIR'] = '/run'
event = struct.Struct('llHHi')

def device(name):
    for path in Path('/sys/class/input').glob('event*/device/name'):
        if path.read_text().strip() == name:
            return '/dev/input/' + path.parents[1].name
    raise FileNotFoundError(name)

def playing():
    for p in Path('/proc').glob('[0-9]*/cmdline'):
        try:
            if p.read_bytes().split(b'\0')[0].endswith(b'/songo5/runtime/sbc_4_3_rcv8'):
                return True
        except OSError:
            continue
    return False

def press(count):
    import socket
    try:
        with socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM) as bus:
            bus.sendto(bytes([count]),'\0muos.recorder2')
        return
    except OSError:
        pass
    if not playing():
        return
    button = ('a','r1','l1')[count-1]
    code = int((Path('/opt/muos/device/config/input/code/button')/button).read_text())
    with open(device('muOS-Keys'),'wb',buffering=0) as pad:
        for value in (1,0):
            pad.write(event.pack(0,0,1,code,value)+event.pack(0,0,0,0,0))
            if value:
                time.sleep(.09)

def seek(remote, button):
    if not playing():
        return
    code = int((Path('/opt/muos/device/config/input/code/button')/button).read_text())
    with open(device('muOS-Keys'),'wb',buffering=0) as pad:
        def send(value):
            pad.write(event.pack(0,0,1,code,value)+event.pack(0,0,0,0,0))
        end = time.monotonic()+30
        try:
            send(1)
            while time.monotonic()<end and playing():
                if select.select([remote],[],[],.3)[0]:
                    data = remote.read(event.size)
                    if not data or event.unpack(data)[2:] == (1,164,0):
                        break
        finally:
            send(0)

def listen(remote):
    fcntl.ioctl(remote,0x40044590,1)
    count = 0
    down = False
    until = 0
    while True:
        if not select.select([remote],[],[],max(0,until-time.monotonic()) if count else None)[0]:
            if down and count in (2,3):
                seek(remote, 'r2' if count==2 else 'l2')
            elif not down:
                press(count)
            down = False
            count = 0
            continue
        data = remote.read(event.size)
        if not data:
            return
        _,_,kind,key,value = event.unpack(data)
        if kind != 1:
            continue
        if key in (114,115) and value:
            subprocess.run(['wpctl','set-volume','-l','1.0','@DEFAULT_AUDIO_SINK@',
                            '4%+' if key==115 else '4%-'],timeout=2)
        elif key==164 and value==1 and not down:
            down = True
            count += 1
            until = time.monotonic()+.36
        elif key==164 and value==0 and down:
            down = False
            until = time.monotonic()+.36
            if count==3:
                press(count)
                count = 0

if __name__=='__main__':
    lock=open('/run/earpods-remote.lock','a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    while True:
        try:
            with open(device('Apple, Inc. EarPods'),'rb',buffering=0) as remote:
                listen(remote)
        except (OSError,subprocess.TimeoutExpired):
            pass
        time.sleep(1)
