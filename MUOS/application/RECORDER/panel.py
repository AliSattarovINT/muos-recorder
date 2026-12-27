import ctypes as c
import os, struct
from pathlib import Path
import time
from types import SimpleNamespace
s=c.CDLL('libSDL2-2.0.so.0')
g=c.CDLL('libSDL2_gfx-1.0.so.0')
for f in (s.SDL_CreateWindow,s.SDL_CreateRenderer,s.SDL_JoystickOpen):
    f.restype=c.c_void_p
FULLSCREEN=1
QUIT,KEYDOWN,JOYAXISMOTION,JOYHATMOTION,JOYBUTTONDOWN=256,768,1536,1538,1539
K_UP,K_DOWN,K_a,K_b,K_x,K_y,K_ESCAPE=1073741906,1073741905,97,98,120,121,27
ttf=c.CDLL('libSDL2_ttf-2.0.so.0')
for f in (ttf.TTF_OpenFont,ttf.TTF_RenderUTF8_Blended,s.SDL_CreateTextureFromSurface):
    f.restype=c.c_void_p
fonts={}
textures={}
language='English'
def quit():
    for tex,_,_ in textures.values():s.SDL_DestroyTexture(tex)
    textures.clear()
    for font in fonts.values():ttf.TTF_CloseFont(font)
    fonts.clear()
    ttf.TTF_Quit()
    s.SDL_Quit()
def init():
    if s.SDL_Init(0x220)<0:
        raise RuntimeError('SDL init')
    if ttf.TTF_Init():raise RuntimeError('SDL_ttf init')
def window(size,flags):
    global r
    w=c.c_void_p(s.SDL_CreateWindow(b'RECORDER',0,0,640,480,flags))
    r=c.c_void_p(s.SDL_CreateRenderer(w,-1,0))
    if not r: raise RuntimeError('SDL renderer')
    s.SDL_RenderSetLogicalSize(r,640,480)
    return SimpleNamespace(fill=fill,blit=blit)
def fill(rgb):
    s.SDL_SetRenderDrawColor(r,*rgb,255)
    s.SDL_RenderClear(r)
def face(text):
    name='liberation/LiberationSans-Bold.ttf'
    if language in ('简体中文','日本語') or any(ord(ch)>0x2fff for ch in text):
        name='truetype/noto/NotoSans%s-VF.ttf'%('JP' if language=='日本語' else 'SC')
    if name not in fonts:
        font=c.c_void_p(ttf.TTF_OpenFont(('/usr/share/fonts/'+name).encode(),20))
        if not font:raise RuntimeError(name)
        if 'Noto' in name:ttf.TTF_SetFontStyle(font,1)
        fonts[name]=font
    return fonts[name]

def blit(data,pos,width=None,scale=1,align='left'):
    text,color=data
    if not text:return
    key=(language,text,color)
    if key not in textures:
        font=face(text)
        rgba=int.from_bytes(bytes.fromhex(color[1:]+'ff'),'little')
        surface=c.c_void_p(ttf.TTF_RenderUTF8_Blended(font,text.encode(),c.c_uint(rgba)))
        if not surface:return
        tex=c.c_void_p(s.SDL_CreateTextureFromSurface(r,surface))
        s.SDL_FreeSurface(surface)
        if not tex:return
        w,h=c.c_int(),c.c_int()
        s.SDL_QueryTexture(tex,None,None,c.byref(w),c.byref(h))
        if len(textures)>=180:
            old=textures.pop(next(iter(textures)))
            s.SDL_DestroyTexture(old[0])
        textures[key]=(tex,w.value,h.value)
    tex,w,h=textures[key]
    x,y=pos
    span=width or 620-x
    w,h=min(round(w*scale),span),round(h*scale)
    if align=='right':x+=span-w
    if align=='center':x+=(span-w)//2
    dest=(c.c_int*4)(x,y+8-h//2,w,h)
    s.SDL_RenderCopy(r,tex,None,dest)
def rect(screen,color,box):
    x,y,w,h=box
    g.boxRGBA(r,x,y,x+w,y+h,*color,255)
def sdl_events():
    b=c.create_string_buffer(64)
    while s.SDL_PollEvent(b):
        t=c.c_uint.from_buffer(b).value
        a=b.raw[12]
        yield SimpleNamespace(type=t,key=c.c_int.from_buffer(b,20).value,button=a,axis=a,
            value=(0,{1:1,4:-1}.get(b.raw[13],0)) if t==JOYHATMOTION else c.c_short.from_buffer(b,16).value/32768)
def events(close=os.close):
    for path in Path('/sys/class/input').glob('event*/device/name'):
        if path.read_text().strip()=='muOS-Keys':
            fd=os.open('/dev/input/'+path.parents[1].name,os.O_RDONLY|os.O_NONBLOCK)
            break
    else:
        while True:
            yield list(sdl_events())
    try:
        while True:
            batch=[e for e in sdl_events() if e.type==QUIT]
            try:
                data=os.read(fd,24*64)
            except BlockingIOError:
                data=b''
            for _,_,kind,key,value in struct.iter_unpack('llHHi',data):
                if kind==1 and value==1 and key in (304,305,306,307,308,309,310,311,314,315):
                    batch.append(SimpleNamespace(type=JOYBUTTONDOWN,button=key-304))
                if kind==3 and key==17 and value:
                    batch.append(SimpleNamespace(type=JOYHATMOTION,value=(0,-value)))
                if kind==3 and key==16 and value:
                    batch.append(SimpleNamespace(type=JOYHATMOTION,value=(value,0)))
            yield batch
    finally:
        close(fd)

display=SimpleNamespace(init=init,set_mode=window,flip=lambda:s.SDL_RenderPresent(r))
noop=lambda:None
joystick=SimpleNamespace(init=noop,get_count=s.SDL_NumJoysticks,Joystick=lambda i:SimpleNamespace(init=lambda:s.SDL_JoystickOpen(i)))
font=SimpleNamespace(init=noop,Font=lambda *_:SimpleNamespace(render=lambda t,aa,col:(t,col)))
Color=lambda x:x
draw=SimpleNamespace(rect=rect)
event=SimpleNamespace(get=events().__next__)
from time import sleep
time=SimpleNamespace(Clock=lambda:SimpleNamespace(tick=lambda hz:sleep(1/hz)))
