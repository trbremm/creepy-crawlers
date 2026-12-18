"""Explicit, device-local example bank. No imports from conversation history."""
import ctypes as c
import json
import os
from pathlib import Path
import tempfile
import time
import uuid
from .ear import RATE, features, match


def capture():
    """One bounded recording from Windows' default input, in RAM."""
    if os.name!='nt':
        raise RuntimeError('Microphone capture requires Windows.')
    from ctypes import wintypes as w
    class Format(c.Structure):
        _pack_=1
        _fields_=[('tag',w.WORD),('channels',w.WORD),('rate',w.DWORD),('bps',w.DWORD),
                  ('align',w.WORD),('bits',w.WORD),('extra',w.WORD)]
    class Header(c.Structure):
        _fields_=[('data',c.c_void_p),('size',w.DWORD),('used',w.DWORD),('user',c.c_size_t),
                  ('flags',w.DWORD),('loops',w.DWORD),('next',c.c_void_p),('reserved',c.c_size_t)]
    mm=c.WinDLL('winmm')
    device=w.HANDLE()
    fmt=Format(1,1,RATE,2*RATE,2,16,0)
    buf=c.create_string_buffer(2*RATE*4)
    h=Header(c.addressof(buf),len(buf))
    def check(code):
        if code:
            raise RuntimeError(f'Microphone error {code}. Check the default input and desktop permissions.')
    check(mm.waveInOpen(c.byref(device),-1,c.byref(fmt),0,0,0))
    args=(device,c.byref(h),c.sizeof(h))
    try:
        check(mm.waveInPrepareHeader(*args))
        try:
            check(mm.waveInAddBuffer(*args))
            check(mm.waveInStart(device))
            print('Listening for four seconds. Speak now.',flush=True)
            deadline=time.monotonic()+5
            while not h.flags & 1 and time.monotonic()<deadline:
                time.sleep(.025)
            if not h.flags & 1:
                raise RuntimeError('Microphone timed out.')
            return buf.raw[:h.used]
        finally:
            mm.waveInReset(device)
            mm.waveInUnprepareHeader(*args)
    finally:
        mm.waveInClose(device)


def location():
    from .catalog import ROOT
    p=(Path(os.environ['LOCALAPPDATA'])/'Pandora'/'ear-v1.json').resolve()
    if p.is_relative_to(ROOT.resolve()) or any((f/'.git').exists() for f in p.parents):
        raise RuntimeError('Choose a local profile outside Git.')
    return p


def save(path, bank):
    if not bank:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile('w',dir=path.parent,delete=False) as out:
        json.dump(bank,out)
    try:
        os.replace(out.name,path)
    finally:
        Path(out.name).unlink(missing_ok=True)


def session(entries, path, quiet, read=input, record=capture):
    from .speech import turn, bridge
    bank=json.loads(path.read_bytes()) if path.exists() else []
    previous=[]
    print('Local phrase ear. /teach, /reject, /list, /fix ID, /forget ID, /erase or /quit.')
    print('Enter records four seconds. Typed questions also work. Examples stay on this PC.')
    while True:
        line=read('> ').strip()
        if line=='/quit':
            return 0
        if line=='/list':
            for item in bank:
                print(item['id'],item['text'] or '[reject]')
            continue
        if line=='/erase':
            if read('Type ERASE to remove all voice examples: ')=='ERASE':
                bank.clear()
                save(path,bank)
            continue
        if line.startswith('/fix '):
            item=next((x for x in bank if x['id']==line.split(' ',1)[1]),None)
            if item is None:
                print('No such example.')
                continue
            label=read('New question, /reject to block, or Enter to cancel: ').strip()
            if label:
                item['text']='' if label=='/reject' else label
                save(path,bank)
            continue
        if line.startswith('/forget '):
            bank=[item for item in bank if item['id']!=line.split(' ',1)[1]]
            save(path,bank)
            continue
        if line and line.startswith('/') and line not in ('/teach','/reject'):
            print('Unknown command.')
            continue
        if line in ('/teach','/reject',''):
            if not bank and not line:
                print('Use /teach first.')
                continue
            if line:
                label=read('Question to associate: ').strip() if line=='/teach' else ''
                if line=='/teach' and not label:
                    continue
                if read('Save a voice example locally? Type yes to record: ')!='yes':
                    continue
            try:
                query=features(record())
            except RuntimeError as err:
                print(err)
                continue
            if not query:
                print('No clear audio. Try again.')
                continue
            if line:
                bank.append(dict(id=uuid.uuid4().hex[:12],text=label,frames=query))
                save(path,bank)
                print('Saved',bank[-1]['id'])
                continue
            guess=match(bank,query)
            print('Possible question:',guess or '[no match]')
            line=read('Type yes to ask, type a replacement, or Enter to discard: ').strip()
            if line=='yes':
                line=guess
            if not line or line.startswith('/'):
                continue
        try:
            answer,previous,spoken=turn(entries,line,previous,practice=False)
            print(answer)
            for i,key in enumerate(previous,1):
                print(i,key)
            if not quiet:
                bridge('speak',text=spoken)
        except (RuntimeError, ValueError) as err:
            print(err)


def run(entries, opts):
    if os.name!='nt':
        print('Use Windows for microphone capture.')
        return 1
    try:
        return session(entries,location(),opts.quiet)
    except (EOFError,KeyboardInterrupt):
        return 0
    except (OSError,ValueError,RuntimeError,KeyError):
        print('Could not open or update the local ear. Check local storage and audio settings.')
        return 1
