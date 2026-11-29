"""Minimal Unreal .locres reader/writer (versions 0-3).

read_locres(path)  -> (version, OrderedDict[(namespace, key)] = (source_hash, text))
write_locres(path, entries, version=3)
CLI:
  locres.py find <file> <regex>          search keys and values
  locres.py stats <file>
  locres.py dump <file> <out.tsv>
"""
import struct, sys, re, collections, zlib

MAGIC = bytes.fromhex('0E147475674A03FC4A15909DC3377F1B')


def L(p):
    import os
    p = os.path.abspath(p)
    return p if p.startswith('\\\\?\\') else '\\\\?\\' + p


class R:
    def __init__(self, b):
        self.b, self.o = b, 0

    def u8(self):
        v = self.b[self.o]; self.o += 1; return v

    def i32(self):
        v = struct.unpack_from('<i', self.b, self.o)[0]; self.o += 4; return v

    def u32(self):
        v = struct.unpack_from('<I', self.b, self.o)[0]; self.o += 4; return v

    def i64(self):
        v = struct.unpack_from('<q', self.b, self.o)[0]; self.o += 8; return v

    def fstr(self):
        n = self.i32()
        if n == 0:
            return ''
        if n > 0:
            s = self.b[self.o:self.o + n - 1].decode('latin-1'); self.o += n; return s
        n = -n
        s = self.b[self.o:self.o + 2 * (n - 1)].decode('utf-16-le'); self.o += 2 * n; return s


def read_locres(path):
    b = open(L(path), 'rb').read()
    r = R(b)
    if b[:16] == MAGIC:
        r.o = 16
        ver = r.u8()
    else:
        ver = 0
    strings = None
    if ver >= 1:
        off = r.i64()
        save = r.o
        r.o = off
        n = r.i32()
        strings = []
        for _ in range(n):
            s = r.fstr()
            if ver >= 2:
                r.i32()  # refcount
            strings.append(s)
        r.o = save
    if ver >= 2:
        r.u32()  # entries count
    out = collections.OrderedDict()
    nns = r.u32()
    for _ in range(nns):
        if ver >= 2:
            r.u32()
        ns = r.fstr()
        nk = r.u32()
        for _ in range(nk):
            if ver >= 2:
                r.u32()
            key = r.fstr()
            sh = r.u32()
            if ver >= 1:
                idx = r.i32()
                text = strings[idx] if 0 <= idx < len(strings) else ''
            else:
                text = r.fstr()
            out[(ns, key)] = (sh, text)
    return ver, out


# ---- writer -----------------------------------------------------------------
def _crc_tab():
    t = []
    for i in range(256):
        c = i
        for _ in range(8):
            c = (c >> 1) ^ 0xEDB88320 if c & 1 else c >> 1
        t.append(c)
    return t

# UE FCrc::StrCrc32 (deprecated variant used for locres key hashes) operates per TCHAR,
# feeding all 4 bytes of each char (wchar as uint32 on some, 2 on Windows).  UE uses
# FTextKey::GetKeyHash -> CityHash64 in newer versions; for v2/v3 locres it is
# FCrc::StrCrc32 of the string.  We reproduce StrCrc32 (each char fed as 4 bytes LE).
_T = _crc_tab()

def str_crc32(s):
    crc = 0xFFFFFFFF
    for ch in s:
        c = ord(ch)
        for _ in range(4):
            crc = (crc >> 8) ^ _T[(crc ^ c) & 0xFF]
            c >>= 8
    return (~crc) & 0xFFFFFFFF


def _wfstr(s):
    if s == '':
        return struct.pack('<i', 0)
    try:
        enc = s.encode('ascii')
        return struct.pack('<i', len(enc) + 1) + enc + b'\x00'
    except UnicodeEncodeError:
        enc = s.encode('utf-16-le')
        return struct.pack('<i', -(len(enc) // 2 + 1)) + enc + b'\x00\x00'


def write_locres(path, entries, version=3):
    """entries: OrderedDict[(ns,key)] = (source_hash, text)"""
    by_ns = collections.OrderedDict()
    for (ns, key), (sh, text) in entries.items():
        by_ns.setdefault(ns, []).append((key, sh, text))
    strings, sidx, refc = [], {}, []
    for ns, items in by_ns.items():
        for key, sh, text in items:
            if text not in sidx:
                sidx[text] = len(strings); strings.append(text); refc.append(0)
            refc[sidx[text]] += 1
    body = bytearray()
    body += struct.pack('<I', len(entries))
    body += struct.pack('<I', len(by_ns))
    for ns, items in by_ns.items():
        body += struct.pack('<I', str_crc32(ns)) + _wfstr(ns)
        body += struct.pack('<I', len(items))
        for key, sh, text in items:
            body += struct.pack('<I', str_crc32(key)) + _wfstr(key)
            body += struct.pack('<I', sh) + struct.pack('<i', sidx[text])
    header_len = 16 + 1 + 8
    off = header_len + len(body)
    tail = bytearray(struct.pack('<i', len(strings)))
    for s, rc in zip(strings, refc):
        tail += _wfstr(s) + struct.pack('<i', rc)
    with open(L(path), 'wb') as f:
        f.write(MAGIC + bytes([version]) + struct.pack('<q', off) + body + tail)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1]
    if cmd == 'find':
        ver, d = read_locres(sys.argv[2])
        rx = re.compile(sys.argv[3])
        n = 0
        for (ns, k), (sh, t) in d.items():
            if rx.search(k) or rx.search(t):
                print(f'[{ns}] {k} = {t[:160]!r}')
                n += 1
                if n > 200:
                    print('...'); break
    elif cmd == 'stats':
        ver, d = read_locres(sys.argv[2])
        nss = collections.Counter(ns for ns, k in d)
        print('version', ver, 'entries', len(d), 'namespaces', len(nss))
        for ns, c in nss.most_common(15):
            print(f'  {c:7d} [{ns}]')
    elif cmd == 'dump':
        ver, d = read_locres(sys.argv[2])
        with open(sys.argv[3], 'w', encoding='utf-8') as f:
            for (ns, k), (sh, t) in d.items():
                f.write(f'{ns}\t{k}\t{sh}\t' + t.replace('\\', '\\\\').replace('\t', '\\t').replace('\n', '\\n').replace('\r', '\\r') + '\n')
