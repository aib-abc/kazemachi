"""Read-only source snapshots and a second, byte-verified exhibition copy.
Uses a new user-owned path on the internal SSD. Never repairs or prunes a drive."""
from pathlib import Path
import math, sys, os, shutil, time, hashlib, json, zipfile
root=Path(__file__).resolve().parent
here=root.parent
fallback=Path(os.environ.get('TIDE_BACKUP',str(here.parent/'Tide-Backup')))
flag=fallback/'.tide-snapshot'
sourceTag='TIDE / Flight / 2026-12-27'
def init():
    if not fallback.exists():
        fallback.mkdir()
        flag.write_text(sourceTag,encoding='utf8')
    if not flag.exists() or flag.read_text(encoding='utf8')!=sourceTag:raise ValueError('Target is not the flight snapshot')
    if shutil.disk_usage(fallback).free<13*2**30:raise ValueError('Low SSD headroom')
    return fallback
def hashfile(path):
    sha=hashlib.sha256()
    with path.open('rb',buffering=8*2**20) as s:
        for data in iter(lambda:s.read(8*2**20),b''):sha.update(data)
    return sha.hexdigest()
def clone(src,dst,expected=None):
    dst.parent.mkdir(exist_ok=True,parents=True)
    tmp=dst.with_name(dst.name+'.copying')
    if dst.is_file() and src.stat().st_size==dst.stat().st_size:
        code=expected or hashfile(src)
        if hashfile(dst)==code:return code
    sha=hashlib.sha256()
    with src.open('rb',buffering=4*2**20) as s,tmp.open('wb',buffering=4*2**20) as w:
        while True:
            buf=s.read(8*2**20)
            if not buf:break
            sha.update(buf);w.write(buf)
        w.flush()
        os.fsync(w.fileno())
    key=sha.hexdigest()
    if expected is not None and key!=expected:raise IOError('Source changed '+str(src))
    if hashfile(tmp)!=key:raise IOError('Copy differs '+str(src))
    tmp.replace(dst)
    shutil.copystat(src,dst)
    print('Verified copy',dst,round(src.stat().st_size/1.e6,1),'MB',flush=True)
    return key
def mirror(src):
    backup=init()
    rel=src.resolve().relative_to(here)
    return clone(src,backup/rel)
def stage(target):
    b=init()
    return b/target.resolve().relative_to(here)
