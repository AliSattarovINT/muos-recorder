import os, re, subprocess, time, fcntl
from pathlib import Path

os.environ.update(XDG_RUNTIME_DIR='/run', LC_ALL='C')

def wp(*args):
    return subprocess.check_output(['wpctl', *args], timeout=4, encoding='utf8')

def choose(cards, sinks):
    target = 'EarPods' if 'EarPods' in cards else 'audiocodec'
    return next((i for i, name in sinks if name == target), None)

def route(cards):
    block = wp('status').split('Sinks:',1)[1].split('├',1)[0].split('└',1)[0]
    sinks = []
    for i in re.findall(r'(\d+)\.\s+',block):
        info = wp('inspect',i)
        name = re.search(r'\balsa\.card_name = "([^"]+)"',info)
        if name and 'media.class = "Audio/Sink"' in info:
            sinks.append((i,name[1]))
    i = choose(cards, sinks)
    if not i:
        return False
    if not re.search(r'\*\s+'+i+r'\.',block):
        wp('set-default',i)
    return True

if __name__ == '__main__':
    lock = open('/run/recorder-route.lock','a')
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    last = None
    while True:
        try:
            cards = Path('/proc/asound/cards').read_text()
            if cards != last and route(cards):
                last = cards
        except (OSError,IndexError,subprocess.SubprocessError):
            pass
        time.sleep(1)
