# -*- coding: utf-8 -*-
"""add_keys.py <chunk_in> <chunk_out> : add new text keys (UA + EN for all other slots) to a LocalizationDatabase zen chunk.
Keys come from MORE_KEYS below; existing keys are replaced (all languages) so text can be revised."""
import os, sys, struct
sys.path.insert(0, r'C:\Users\LJner\AppData\Local\Temp\claude\0ed93ef8c287523a\fa87120c-a2d8-4f7a-8e6b-57cb895b406d\scratchpad\tools')
sys.stdout.reconfigure(encoding='utf-8')
from autodb import parse, UA

MORE_KEYS = {}

import json as _json
_gen = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exo_generated_keys.json')
if os.path.exists(_gen):
    for _k, _v in _json.load(open(_gen, encoding='utf-8')).items():
        MORE_KEYS[_k] = tuple(_v)
for _k, _v in _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exo_upgrade_keys.json'), encoding='utf-8')).items():
    MORE_KEYS[_k] = tuple(_v)


def wstr(s):
    if s == '':
        return struct.pack('<i', 0)
    try:
        e = s.encode('ascii')
        return struct.pack('<i', len(e) + 1) + e + b'\0'
    except UnicodeEncodeError:
        e = s.encode('utf-16-le')
        return struct.pack('<i', -(len(e) // 2 + 1)) + e + b'\0\0'


def size_field(b):
    hs = struct.unpack_from('<I', b, 4)[0]
    exp_map = struct.unpack_from('<I', b, 32)[0]
    off = exp_map + 8
    assert struct.unpack_from('<Q', b, off)[0] == len(b) - hs - 4
    assert b[-4:] == b'\xc1\x83\x2a\x9e'
    return hs, off


b = open(sys.argv[1], 'rb').read()
hs, off = size_field(b)
start, ents, end = parse(b)
order = list(ents[0][1].keys())
gap0 = ents[0][4]
body = bytearray()
kept = 0
for key, langs, e0, e1, gap in ents:
    if key in MORE_KEYS:
        continue
    body += wstr(key) + gap + struct.pack('<i', len(langs))
    for li in langs:
        body += struct.pack('<q', li) + wstr(langs[li])
    kept += 1
for key, (ua, en) in MORE_KEYS.items():
    body += wstr(key) + gap0 + struct.pack('<i', len(order))
    for li in order:
        body += struct.pack('<q', li) + wstr(ua if li == UA else en)
count = kept + len(MORE_KEYS)
new = bytearray(b[:start]) + struct.pack('<i', count) + body + b[end:]
struct.pack_into('<Q', new, off, len(new) - hs - 4)
s2, e2, end2 = parse(bytes(new))
assert len(e2) == count
size_field(bytes(new))
open(sys.argv[2], 'wb').write(new)
print(f'{len(ents)} -> {count} entries; size {len(b)} -> {len(new)}')
for k in MORE_KEYS:
    print(k, [e for e in e2 if e[0] == k][0][1].get(UA)[:40])


