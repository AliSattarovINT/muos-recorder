import os, signal, subprocess as sp, shutil, time, re, threading, wave, json, socket, math, queue, select, collections, audioop
from pathlib import Path
RESERVE = 64000000
BATTERY = Path('/sys/class/power_supply/axp2202-battery/capacity')
HALL = BATTERY.with_name('hallkey')
BRIGHT = Path('/opt/muos/config/settings/general/brightness')

def backlight(value):
    base = Path('/sys/kernel/debug/dispdbg')
    for key,data in [('name','disp0'),('command','setbl'),('param',str(value)),('start','1\n')]:
        (base/key).write_text(data)

class Lid:
    def __init__(self):
        self.saved = None
        self.check_at = 0

    def restore(self):
        if self.saved is not None:
            try:backlight(self.saved)
            except OSError:return
            self.saved = None

    def dark(self, recording, now, timed=False):
        if not recording:
            self.restore()
            return False
        if now >= self.check_at:
            self.check_at = now + .2
            try:
                closed = HALL.read_text().strip() == '0'
            except OSError:
                closed = False
            if not closed and not timed:
                self.restore()
            elif self.saved is None:
                try:
                    self.saved = min(255,max(1,int(BRIGHT.read_text())))
                    backlight(0)
                except (ValueError,OSError):
                    self.restore()
        return self.saved is not None


def microphone(base=Path('/proc/asound')):
    choices = []
    for line in (base/'pcm').read_text().splitlines():
        match = re.match(r'(\d+)-(\d+):.*capture [1-9]', line)
        if not match:
            continue
        card, dev = map(int, match.groups())
        folder = base/('card%d' % card)
        if not (folder/'usbid').exists():
            continue
        name = (folder/'id').read_text().strip()
        apple = (folder/'usbid').read_text().lower().startswith('05ac:')
        choices.append((not apple, 'plughw:%d,%d' % (card, dev), name))
    return min(choices)[1:] if choices else (None, 'No USB capture')


cfg=Path(__file__).with_name('settings.json')
profiles={'Voice':(0,80,1),'Concert':(-18,40,1),'Interview':(-3,100,1),'Nature':(3,40,1),'Manual':(0,0,0)}
options={
 'Mode':list(profiles),'Gain dB':list(range(-36,13)),'Limiter':[1,0],'Low cut Hz':[80,100,120,0,40],
 'Storage':['SD1','SD2'],'Format':['WAV','MP3 128','MP3 192','MP3 320'],'Rate Hz':[48000,44100],
 'Pre-record s':[0,5],'Monitor':[0,1],'Screen off s':[0,15,30,60],
 'Peak hold s':[2,1,3,5],'Seek s':[10,5,15,30],'Save at %':[5,8,10,15]}
def device_label():
    try:
        dev,name=microphone()
        if not dev:return 'No mic'
        return 'EarPods' if 'earpods' in name.lower() else name[:9]
    except (OSError,ValueError):
        return 'No mic'

def settings():
    try: data=json.loads(cfg.read_text())
    except (ValueError,OSError): data={}
    if not isinstance(data,dict):data={}
    c={k:data.get(k) if data.get(k) in v else v[0] for k,v in options.items()}
    c['Gain dB']=data.get('Gain dB',0) if data.get('Gain dB',0) in options['Gain dB'] else 0
    return c
def save(c):
    temp=cfg.with_suffix('.new')
    with temp.open('w') as f:
        json.dump(c,f)
        f.flush()
        os.fsync(f.fileno())
    temp.replace(cfg)
def storage(c):
    base=Path('/mnt/mmc' if c['Storage']=='SD1' else '/mnt/sdcard')
    if not os.path.ismount(base) or os.statvfs(base).f_flag & 1:
        raise OSError('Card missing or read-only')
    return base/'ROMS/RECORDER'
def clock(t):return '%02d:%02d'%divmod(int(t),60)
def info(c):
    try: charge=int(BATTERY.read_text())
    except (OSError,ValueError):charge=-1
    try:
        free=shutil.disk_usage(storage(c).parents[1]).free
    except OSError:free=0
    fmt=c['Format']
    rate=c['Rate Hz']*2 if fmt=='WAV' else int(fmt[4:])*125
    return charge,free,'%02dh%02dm'%divmod(max(0,free-RESERVE)//(rate*60),60)
def duration(path):
    if path.suffix.lower()=='.wav':
        with wave.open(str(path)) as w:return w.getnframes()/w.getframerate()
    return float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(path)],timeout=2))
class Metadata:
    def __init__(self):
        self.pending=queue.Queue()
        self.values={}
        self.version=0
        threading.Thread(target=self.worker,daemon=True).start()
    def get(self,path):
        try:
            st=path.stat()
        except OSError:return 'Unavailable'
        key=(path,st.st_size,st.st_mtime_ns)
        if key not in self.values:
            self.values[key]='...'
            self.pending.put(key)
        return self.values[key]
    def worker(self):
        while True:
            key=self.pending.get()
            path,size,_=key
            try:
                label=clock(duration(path)+.5)+' %.2f MB'%(size/1e6)
            except Exception:
                label='Empty' if not size else 'Unreadable'
            self.values[key]=label
            self.version+=1
            self.pending.task_done()

def stopproc(p):
    if p and p.poll() is None:
        p.terminate()
        try:p.wait(.35)
        except sp.TimeoutExpired:
            p.kill()
            try:p.wait(.25)
            except sp.TimeoutExpired:pass
def raw(rate):return ['-f','s16le','-ar',str(rate),'-ac','1']
def source(dev,output=False):
    status=sp.check_output(['wpctl','status'],timeout=2).decode()
    card=dev.split(':')[1].split(',')[0]
    section='Sinks:' if output else 'Sources:'
    for node in re.findall(r'(\d+)\.\s+',status.split(section,1)[-1].split('├',1)[0].split('Streams:')[0]):
        props=sp.check_output(['wpctl','inspect',node],timeout=1).decode()
        if ('Audio/Sink' if output else 'Audio/Source') in props and 'alsa.card = "'+card+'"' in props:
            return re.search(r'object.serial = "(\d+)"',props)[1]
    raise OSError('USB source not ready')
def player(rate,device='default'):
    return sp.Popen(['aplay','-q','-D',device,'-t','raw','-f','S16_LE','-c','1','-r',str(rate)],stdin=sp.PIPE,bufsize=0)
def writepipe(p,data):
    while data:
        if not select.select([],[p.stdin],[],1)[1]:raise OSError('Audio timeout')
        data=data[p.stdin.write(data[:2048]):]
def finish(p):
    p.stdin.close()
    if p.wait(4):raise OSError('Encoder/output error')

class Audio:
    def __init__(self,c,path=None,offset=0):
        self.c=c
        self.play=path
        self.input_name=''
        self.offset=offset
        self.path=None
        self.rate=c['Rate Hz']
        self.frames=0
        self.error=''
        self.ready=self.pause=self.end=self.done=False
        self.write=False
        self.db=self.high=-60
        self.hold=self.clip=0
        self.trace=collections.deque(maxlen=74)
        self.thread=threading.Thread(target=self.run,daemon=True)
    def start(self):
        self.thread.start()
        return self
    def meter(self,data):
        now=time.monotonic()
        peak=audioop.max(data,2)
        self.db=max(-60,20*math.log10(max(1,peak)/32768))
        if self.db>=self.high or now>=self.hold:
            self.high=self.db
            self.hold=now+self.c['Peak hold s']
        if peak>=32760:self.clip=now+1.5
        self.trace.append(round(25*(peak/32768)**.45))
    def process(self,data):
        gain=10**(self.c['Gain dB']/20)
        peak=audioop.max(data,2)
        if peak>=32760 or peak*gain>=32767:self.clip=time.monotonic()+1.5
        if self.c['Limiter']:
            self.limit=min(30000/max(1,peak),self.limit*1.05,gain)
            gain=self.limit
        return audioop.mul(data,2,gain)
    def run(self):
        src=out=monitor=wav=file=reader=None
        c=self.c
        rate=self.rate
        self.limit=4
        try:
            if self.play:
                src=sp.Popen(['ffmpeg','-nostdin','-v','error','-ss',str(self.offset),'-i',str(self.play),*raw(rate),'-'],stdout=sp.PIPE,bufsize=0)
                out=player(rate)
            else:
                dev,name=microphone()
                if not dev:raise OSError('Connect USB mic')
                self.input_name='EarPods' if 'earpods' in name.lower() else name[:13]
                src=sp.Popen(['pw-record','--target='+source(dev),'--channels=1','--rate='+str(rate),'--format=s16','--latency=40ms','-'],stdout=sp.PIPE,bufsize=0)
                if c['Monitor']:
                    monitor=sp.Popen(['pw-play','--target='+source(dev,True),'--channels=1','--rate='+str(rate),'--format=s16','--latency=40ms','-'],stdin=sp.PIPE,bufsize=0)
            ring=collections.deque()
            held=0
            last=time.monotonic()
            while not self.end:
                if self.play and self.pause:
                    last=time.monotonic()
                    time.sleep(.04)
                    continue
                if not select.select([src.stdout],[],[],.1)[0]:
                    if time.monotonic()-last>3:raise OSError('Audio timeout - check USB')
                    continue
                data=src.stdout.read(rate//50*2)
                if not data:
                    if not self.play or src.wait(1):raise OSError('Audio unavailable')
                    break
                last=time.monotonic()
                self.ready=True
                if self.play:
                    self.meter(data)
                    writepipe(out,data)
                    self.frames+=len(data)//2
                    continue
                data=self.process(data)
                self.meter(data)
                if monitor:writepipe(monitor,audioop.mul(data,2,.15))
                if not self.write:
                    ring.append(data)
                    held+=len(data)
                    while held>rate*2*c['Pre-record s']:held-=len(ring.popleft())
                    continue
                if self.pause:continue
                if self.path is None:
                    root=storage(c)
                    root.mkdir(exist_ok=True,parents=True)
                    fmt=c['Format']
                    suffix='.wav' if fmt=='WAV' else '.mp3'
                    stem=time.strftime('REC_%Y-%m-%d_%H-%M-%S')
                    for i in range(1000):
                        path=root/(stem+('_%d'%i if i else '')+suffix)
                        try:file=path.open('xb');break
                        except FileExistsError:continue
                    if not file:raise OSError('Name conflict')
                    self.path=path
                    args=['ffmpeg','-nostdin','-v','error','-probesize','4096','-analyzeduration','1',*raw(rate),'-i','-']
                    if c['Low cut Hz']:args+=['-af','highpass=f='+str(c['Low cut Hz'])]
                    if fmt=='WAV':
                        wav=wave.open(file,'wb')
                        wav.setparams((1,2,rate,0,'NONE',''))
                        if c['Low cut Hz']:
                            out=sp.Popen(args+raw(rate)+['-'],stdin=sp.PIPE,stdout=sp.PIPE,bufsize=0)
                            def drain():
                                try:
                                    while True:
                                        block=out.stdout.read(8192)
                                        if not block:break
                                        wav.writeframesraw(block)
                                except Exception:
                                    self.error='WAV write error'
                                    self.end=True
                                    out.stdout.close()
                            reader=threading.Thread(target=drain,daemon=True)
                            reader.start()
                    else:
                        out=sp.Popen(args+['-codec:a','libmp3lame','-b:a',fmt[4:]+'k','-f','mp3','-'],stdin=sp.PIPE,stdout=file,bufsize=0)
                ring.append(data)
                while ring:
                    block=ring.popleft()
                    if out:writepipe(out,block)
                    else:wav.writeframesraw(block)
                    self.frames+=len(block)//2
                if self.frames>=rate*10800:self.end=True
        except Exception as e:self.error=str(e)[:36]
        finally:
            stopproc(src)
            stopproc(monitor)
            try:
                if out:
                    if self.play and self.end:stopproc(out)
                    else:finish(out)
            except Exception as e:
                stopproc(out)
                self.error=str(e)[:36]
            try:
                if reader:reader.join(2)
                if wav:wav.close()
                if file:
                    file.flush()
                    os.fsync(file.fileno())
            except Exception:self.error='File write failed'
            finally:
                if file:
                    try:file.close()
                    except OSError:self.error='File close failed'
            self.done=True

def actions(p,bus):
    for e in p.event.get():
        if e.type==p.QUIT:yield 'exit'
        if e.type==p.JOYBUTTONDOWN:
            yield {0:'A',1:'B',2:'Y',3:'X',4:'L',5:'R',6:'exit',7:'menu',10:'name',11:'arm'}.get(e.button,'')
        if e.type==p.JOYHATMOTION:
            x,y=e.value
            yield 'up' if y>0 else 'down' if y<0 else 'left' if x<0 else 'right' if x>0 else ''
    try:
        if bus.recv(1)==bytes([1]):yield 'remote'
    except BlockingIOError:pass

def stamp_matches(path,stamp):
    current=path.stat()
    return os.path.samestat(current,stamp) and current.st_size==stamp.st_size and current.st_mtime_ns==stamp.st_mtime_ns

def main():
    import panel as p
    os.environ['XDG_RUNTIME_DIR']='/run'
    bus=socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM)
    bus.bind('\0muos.recorder2')
    bus.setblocking(False)
    p.init()
    screen=p.window(None,1)
    mint='#64e6c6'
    red='#ff866c'
    def label(text,y,x=24,color='#edf4fa'):
        p.blit((text[:37],color),(x,y))
    def box(x,y,w,h,color=(35,65,84)):p.rect(screen,color,(x,y,w,h))
    lid=Lid()
    c=settings()
    keys=list(options)
    page='list'
    idx=row=0
    a=None
    files=[]
    cache=Metadata()
    refresh=0
    note='Ready'
    last=time.monotonic()
    asleep=False
    drawn=None
    alphabet=' ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_'
    signal.signal(signal.SIGTERM,lambda *_:exit())
    try:
        while True:
            now=time.monotonic()
            if now>=refresh:
                charge,free,left=info(c)
                mic_name=device_label()
                if page=='settings':preview=info(draft)
                refresh=now+2
                if not a:
                    try:
                        base=storage(c)
                        files=sorted((f for f in base.glob('*') if f.suffix.lower() in ('.wav','.mp3') and f.is_file()),key=lambda f:f.stat().st_mtime,reverse=True)
                    except OSError as err:
                        files=[]
                        note=str(err)
                    idx=min(idx,max(0,len(files)-1))
                elif not a.play and (free<=RESERVE or 0<=charge<=c['Save at %']):
                    a.error='Auto stop: battery or space'
                    a.end=True
            if a and a.done:
                note=a.error or ('Saved' if a.path else 'Ready')
                a=None
                refresh=0
                last=now
                continue
            recording=bool(a and a.write)
            inputs=list(actions(p,bus))
            if inputs:
                last=now
                if asleep:inputs=[k for k in inputs if k=='remote']
            asleep=bool(recording and c['Screen off s'] and now-last>=c['Screen off s'])
            dark=lid.dark(recording,now,asleep)
            for k in inputs:
                if k=='exit':return
                if not k or (dark and k!='remote'):continue
                try:
                    step=1 if k in ('down','right','R') else -1
                    if page=='settings':
                        key=keys[row]
                        if k in ('B','menu'):
                            page='list'
                            note='Ready'
                            break
                        elif k=='A':
                            storage(draft)
                            save(draft)
                            c=draft
                            idx=refresh=0
                            page='list'
                            note='Settings saved'
                            break
                        elif k in ('down','up'):row=(row+step)%len(keys)
                        elif k in ('left','right'):
                            values=options[key]
                            draft[key]=values[(values.index(draft[key])+step)%len(values)]
                            if key=='Mode' and draft[key]!='Manual':
                                draft['Gain dB'],draft['Low cut Hz'],draft['Limiter']=profiles[draft[key]]
                            elif key in ('Gain dB','Limiter','Low cut Hz'):draft['Mode']='Manual'
                            note='A Save   B Cancel'
                            preview=info(draft)
                        continue
                    if page=='name':
                        if k=='B':page='list';note='Ready';break
                        elif k in ('left','right'):cursor=(cursor+step)%len(alphabet)
                        elif k=='X':text=text[:-1]
                        elif k=='A' and len(text)<24:text+=alphabet[cursor]
                        elif k=='menu' and text.strip():
                            dest=selected.with_name(text.strip()+selected.suffix)
                            if dest.exists():raise OSError('Name exists')
                            selected.rename(dest)
                            page='list'
                            note='Renamed'
                            refresh=0
                            break
                        continue
                    if page in ('remove','confirm'):
                        if k=='B':
                            page='list'
                            note='Cancelled'
                            break
                        if page=='remove' and k=='X':
                            page='confirm'
                            break
                        if k!='A':continue
                        permanent=page=='confirm'
                        page='list'
                        refresh=0
                        if selected.parent!=storage(c) or selected.is_symlink() or not selected.is_file() or not stamp_matches(selected,stamp):
                            raise OSError('File changed - cancelled')
                        if permanent:
                            selected.unlink()
                            note='Deleted'
                        else:
                            dest=selected.parent/'.archive'/str(time.time_ns())
                            dest.mkdir(parents=True)
                            selected.rename(dest/selected.name)
                            note='Archived'
                        files.remove(selected)
                        idx=min(idx,max(0,len(files)-1))
                        break
                    if a:
                        if a.end:continue
                        if k=='B' or (k=='remote' and (a.write or a.play)):
                            a.end=True
                        elif a.play and k in ('left','right','L','R'):
                            offset=max(0,a.offset+a.frames/a.rate+step*c['Seek s'])
                            a.end=True
                            a.thread.join(1)
                            if a.done:a=Audio(c,a.play,offset).start()
                        elif k in ('A','remote','X'):
                            if a.play or a.write:a.pause=not a.pause
                            else:a.write=True
                        elif not a.play and k in ('L','R'):
                            c['Gain dB']=min(12,max(-36,c['Gain dB']+step))
                            c['Mode']='Manual'
                        continue
                    if k=='menu':
                        draft=c.copy()
                        preview=info(draft)
                        page='settings'
                        note='A Save   B Cancel'
                        break
                    elif k in ('A','remote','arm'):
                        if free<=RESERVE or 0<=charge<=c['Save at %']:raise OSError('Battery or space low')
                        if k=='arm' and not c['Pre-record s']:raise OSError('Enable Pre-record in Settings')
                        a=Audio(c)
                        a.write=k!='arm'
                        a.start()
                        idx=0
                    elif files:
                        selected=files[idx]
                        if k in ('up','down'):idx=(idx+step)%len(files)
                        if k=='X':a=Audio(c,selected).start()
                        if k=='Y':
                            stamp=selected.stat()
                            page='remove'
                            break
                        if k=='name':page='name';text='';cursor=1;note='';break
                except (ValueError,OSError) as err:note=str(err)[:36]
            if dark or asleep:
                time.sleep(.21)
                continue
            state=(page,idx,row,note,refresh,cache.version)
            if not a and page=='list' and drawn==state:
                time.sleep(.075)
                continue
            drawn=state if not a and page=='list' else None
            screen.fill((12,21,34))
            label('REC 2.0.2',18,24,mint)
            label('BAT %s%%'%(charge if charge>=0 else '--'),18,180,red if charge<=15 else mint)
            label(c['Storage']+' '+left,18,390)
            box(24,49,590,2)
            if page=='settings':
                label('SETTINGS     %02d / %02d'%(row+1,len(keys)),68,24,mint)
                for i,key in enumerate(keys):
                    y=102+i*24
                    if i==row:box(16,y-4,604,22)
                    val=draft[key]
                    if key in ('Limiter','Monitor'):val='ON' if val else 'OFF'
                    label(key,y)
                    label(str(val),y,386,mint)
                label('%.2f GB   %s free'%(preview[1]/1e9,preview[2]),420)
                label(note,450,24,mint)
            elif page=='name':
                label('RENAME    '+selected.suffix,80,24,mint)
                label(text+'_',150)
                label(alphabet[cursor:].ljust(1)[:24],215,80,mint)
                label('^',240,80)
                label('Left/Right Pick   A Add   X Erase',340)
                label('START Save    B Cancel',390)
                label(note,440)
            elif page in ('remove','confirm'):
                label('Silim mi?' if page=='confirm' else 'Recording options',94,24,red)
                label(selected.name,150)
                label(selected.name[37:],178)
                if page=='confirm':
                    label('Cannot be undone',240,24,red)
                    label('A Yes, delete    B Cancel',320)
                else:
                    label('A Archive',240,24,mint)
                    label('X Delete permanently',288,24,red)
                    label('B Cancel',350)

            elif a:
                mode='PLAY' if a.play else 'REC' if a.write else 'ARMED'
                if a.pause:mode='PAUSE'
                if not a.ready:mode='OPEN'
                if a.end:mode='SAVE'
                label(mode+'   '+clock(a.offset+a.frames/a.rate),78,24,red if a.write else mint)
                label('%+.1f dBFS'%a.db,78,342)
                if now<a.clip:label('CLIP',78,548,red)
                for n in range(37):
                    color=(36,57,79)
                    if n<(60+a.db)*37/60:
                        color=(68,226,179) if n<29 else (252,189,62) if n<34 else (255,83,85)
                    box(24+n*16,122,12,30,color)
                box(24+int((60+a.high)*9.8),116,2,43,(255,255,255))
                label('-60      -45      -30     -15     0',166)
                box(24,245,592,1)
                for j,h in enumerate(tuple(a.trace)):box(24+8*j,245-h*2,5,4*h,(94,203,191))
                label(a.play.name if a.play else '%s  %+d dB   %s'%(c['Mode'],c['Gain dB'],c['Format']),316)
                if a.path and a.path.exists():label('%.2f MB'%(a.path.stat().st_size/1e6),352)
                if not a.play and a.input_name:
                    source_text='%d Hz  %s'%(a.rate,a.input_name)
                    label(source_text,352,616-16*len(source_text),mint)
                label('A Record' if mode=='ARMED' else 'A Pause/Resume   B Stop',402,24,mint)
                label('Left/Right Seek' if a.play else 'L1/R1 Gain    B Stop & Save',442)
            else:
                label('%s %s  %d Hz  %s'%(c['Mode'],c['Format'],c['Rate Hz'],mic_name),68,24,mint)
                first=idx//6*6
                for j,f in enumerate(files[first:first+6],first):
                    y=110+(j-first)*36
                    if j==idx:box(16,y-6,604,28)
                    size=cache.get(f)
                    title=f.stem.removeprefix('REC_')
                    label(title[:36-len(size)],y)
                    label(size,y,616-16*len(size),mint)
                if not files:label('No recordings',170)
                label(note,336,24,red if 'error' in note.lower() else mint)
                label('A Record  X Play  Y Delete  R2 Arm',382)
                label('L2 Rename   START Settings',414)
                label('SELECT Exit',446)
            p.display.flip()
            time.sleep(.035 if a else .075)
    finally:
        if a:
            a.end=True
            a.thread.join(7)
        lid.restore()
        p.quit()
        bus.close()
if __name__=='__main__':main()
