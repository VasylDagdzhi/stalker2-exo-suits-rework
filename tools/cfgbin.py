"""Experimental reader for Stalker 2 .cfg.bin (version 2).
Entry layout (reverse-engineered):
  i32 keyIdx, i32 keyIdx2, i32 valIdx, i32 extra, u8 flags
  if flags & 4: FString refname           (struct with ref/name, e.g. "[0].EffectPrototypeSIDs")
  if flags & 1: (record header) ...        handled heuristically
  i32 ?? (only if flags & 4), i32 childCount, children...
Indices are 1-based into the string table (0 = empty).

usage: cfgbin.py <file> record <SID>      -> pretty-print the record for SID
"""
import struct, sys


class Bin:
    def __init__(self, path):
        self.b = b = open(path, 'rb').read()
        self.ver, self.n, _ = struct.unpack_from('<iii', b, 0)
        o = 12; S = []
        for _ in range(self.n):
            l = struct.unpack_from('<i', b, o)[0]; o += 4
            if l < 0:
                S.append(b[o:o + 2 * (-l - 1)].decode('utf-16-le', 'replace')); o += -2 * l
            else:
                S.append(b[o:o + l - 1].decode('utf-8', 'replace')); o += l
        self.S, self.data0 = S, o
        self.index = {s: i for i, s in enumerate(S)}

    def s(self, i):
        return self.S[i - 1] if 1 <= i <= self.n else ''

    def i32(self, q):
        return struct.unpack_from('<i', self.b, q)[0]

    def fstr(self, q):
        ln = self.i32(q); q += 4
        if ln == 0:
            return '', q
        if ln < 0:
            s = self.b[q:q + 2 * (-ln - 1)].decode('utf-16-le', 'replace'); return s, q - 2 * ln
        return self.b[q:q + ln - 1].decode('utf-8', 'replace'), q + ln

    def entry(self, q, depth, out, maxdepth=12):
        b = self.b
        k1, k2, v, x = struct.unpack_from('<iiii', b, q)
        fl = b[q + 16]; q += 17
        name = None
        if fl & 5:
            name, q = self.fstr(q)
            url, q = self.fstr(q)
            if url:
                name = f'{name} @ {url}'
        cnt = self.i32(q); q += 4
        key = self.s(k1)
        val = self.s(v)
        tag = f' {{{name}}}' if name else ''
        if cnt or fl:
            out.append('   ' * depth + f'{key} : struct.begin{tag}   (fl={fl} x={x})' + (f' = {val}' if val else ''))
        else:
            out.append('   ' * depth + f'{key} = {val}' + (f'   (x={x})' if x else ''))
        if cnt < 0 or cnt > 5000 or depth > maxdepth:
            out.append('   ' * depth + f'!! bad count {cnt} at {q}')
            return q, False
        for _ in range(cnt):
            q, ok = self.entry(q, depth + 1, out)
            if not ok:
                return q, False
        if cnt or fl:
            out.append('   ' * depth + 'struct.end')
        return q, True

    def find_record(self, sid):
        i = self.index[sid] + 1
        pat = struct.pack('<ii', i, i)
        hits = []
        p = self.b.find(pat, self.data0)
        while p >= 0:
            # header candidates: v==0
            if self.i32(p + 8) == 0:
                hits.append(p)
            p = self.b.find(pat, p + 1)
        return hits


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    B = Bin(sys.argv[1])
    if sys.argv[2] == 'record':
        for sid in sys.argv[3:]:
            hs = B.find_record(sid)
            print(f'##### {sid}  candidates={hs}')
            for h in hs[:1]:
                out = []
                q, ok = B.entry(h, 0, out)
                print('\n'.join(out))
                print(f'(ok={ok}, end={q})')
