"""modgrep.py <root> <regex> [context] : grep text .cfg files under root (long-path safe), print file:line"""
import sys, os, re
sys.stdout.reconfigure(encoding='utf-8')
root, pat = sys.argv[1], re.compile(sys.argv[2])
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 0
for dp, dn, fn in os.walk('\\\\?\\' + root):
    for f in fn:
        if not f.endswith('.cfg'):
            continue
        p = os.path.join(dp, f)
        try:
            L = open(p, encoding='utf-8-sig', errors='replace').read().splitlines()
        except OSError:
            continue
        for i, l in enumerate(L):
            if pat.search(l):
                print(f'{p[len(root) + 4:]}:{i + 1}')
                for k in range(max(0, i - ctx), min(len(L), i + ctx + 1)):
                    print('    ' + L[k])
