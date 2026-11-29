import sys, os, re
sys.path.insert(0, sys.argv[1]); from cfgbin import Bin
B = Bin(sys.argv[2])
for s in sys.argv[3:]:
    try: hs = B.find_record(s)
    except KeyError: print('NOKEY', s); continue
    for h in hs:
        out = []
        try: B.entry(h, 0, out)
        except Exception: continue
        if out and re.match(r'^\s*' + re.escape(s) + r'\s*:', out[0]):
            print('\n'.join(out)); break
