"""exestr.py <file> <regex> : ASCII and UTF-16LE strings in a binary that match regex"""
import sys, re, mmap
sys.stdout.reconfigure(encoding='utf-8')
pat = re.compile(sys.argv[2], re.I)
with open(sys.argv[1], 'rb') as f:
    m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    seen = set()
    for x in re.finditer(rb'[\x20-\x7e]{6,200}', m):
        s = x.group().decode()
        if pat.search(s) and s not in seen:
            seen.add(s); print('A', s)
    for x in re.finditer(rb'(?:[\x20-\x7e]\x00){6,200}', m):
        s = x.group().decode('utf-16-le')
        if pat.search(s) and s not in seen:
            seen.add(s); print('W', s)
