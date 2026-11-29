# -*- coding: utf-8 -*-
"""gen_html.py <model.json> <proposed.json> <changes.json> <out.html> : ASCII upgrade schemas + review tables"""
import json, sys, html, re, collections
M = json.load(open(sys.argv[1], encoding='utf-8'))
P = json.load(open(sys.argv[2], encoding='utf-8'))
C = json.load(open(sys.argv[3], encoding='utf-8'))
OUT = sys.argv[4]
COV = json.load(open(sys.argv[5], encoding='utf-8')) if len(sys.argv) > 5 else None
TECH_NAMES = {'garpia_0': 'Harpia (Yaniv)', 'Surup': 'Shurup (Rostok)', 'semenyc_0': 'Semyonych (Malakhit)',
              'PowerPlug_Pripyat': 'Pripyat technician', 'Stepsel': 'Stepsel', 'Linza': 'Linza', 'LinzaM': 'Linza (second instance)',
              'Konder': 'Konder', 'Hors': 'Hors', 'nikolaj': 'Nikolaj', 'nikolaic': 'nikolaic', 'nikolaicM': 'nikolaicM',
              'kovyraska_0': 'Kovyraska', 'multik_0': 'Multik', 'serzant_ivajlov_0': 'Sergeant Ivailov', 'serzant_hmaruk_0': 'Sergeant Hmaruk',
              'serz_ivaj_0': 'serz_ivaj_0', 'medlak_0': 'Medlak', 'SerzEremeev': 'Sergeant Eremeev',
              'supack_technician_banzaj_0': 'Banzai (early)', 'supack_technician_banzaj_fourth_0': 'Banzai (later)'}
# mark what this build added or moved, compared with the model before it
for _s, _d in P.items():
    for _k, _n in _d['nodes'].items():
        if _n.get('missing'):
            continue
        _o = M.get(_s, {}).get('nodes', {}).get(_k)
        if not _o or _o.get('missing'):
            _n['new'] = True
        elif (_o.get('part'), _o.get('h'), _o.get('v')) != (_n.get('part'), _n.get('h'), _n.get('v')):
            _n['moved'] = True


def tech_table():
    if not COV:
        return ''
    rows = []
    techs = sorted({t for s in COV['nodes'].values() for v in s.values() for t in v['techs']}, key=lambda t: TECH_NAMES.get(t, t))
    head = ''.join(f'<th>{html.escape(NAMES[s].replace(" exoskeleton", "").replace("Exoskeleton (Neutral)", "Neutral"))}</th>' for s in ORDER)
    for t in techs:
        cells = []
        for s in ORDER:
            nodes = {k: v for k, v in COV['nodes'][s].items() if 'Faust' not in k}
            have = sum(1 for v in nodes.values() if t in v['techs'])
            cls = 'full' if have == len(nodes) else ('none' if have == 0 else 'part')
            cells.append(f'<td class="num cov-{cls}">{"all" if cls == "full" else (have or "—")}</td>')
        rows.append(f'<tr><td>{html.escape(TECH_NAMES.get(t, t))}<div class="sid"><code>{t}</code></div></td>{"".join(cells)}</tr>')
    return (f'<div class="tw"><table class="cov"><thead><tr><th>Technician</th>{head}</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>'
            '<p class="muted">"all" = every upgrade of that suit; a number = only that many (early technicians: containers, servos and leg actuators only, as in vanilla); — = none.</p>')
PARTS = ['Barrel', 'Handguard', 'Body', 'PistolGrip', 'Stock']
PART_NAME = {'Barrel': 'BARREL column', 'Handguard': 'HANDGUARD column', 'Body': 'BODY column', 'PistolGrip': 'PISTOL GRIP column (containers)', 'Stock': 'STOCK column'}
ROWS = ['Top', 'None', 'Down']
ROWY = {'Top': 0, 'None': 2, 'Down': 4}
ROWN = {'Top': 'top', 'None': 'middle', 'Down': 'bottom'}
NAMES = {'Exoskeleton_Neutral_Armor': 'Exoskeleton (Neutral)', 'Exoskeleton_Mercenaries_Armor': 'Mercenary exoskeleton',
         'Exoskeleton_Svoboda_Armor': 'Freedom exoskeleton', 'Exoskeleton_Monolith_Armor': 'Monolith exoskeleton',
         'Exoskeleton_Dolg_Armor': 'Panzer (Duty exoskeleton)', 'BattleExoskeleton_Varta_Armor': 'Varta battle exoskeleton',
         'HeavyExoskeleton_Svoboda_Armor': 'Heavy Freedom exoskeleton', 'HeavyExoskeleton_Dolg_Armor': 'Heavy Duty exoskeleton',
         'HeavyExoskeleton_Monolith_Armor': 'Heavy Monolith exoskeleton', 'HeavyExoskeleton_Varta_Armor': 'Heavy Varta exoskeleton (Ultimate)'}
ORDER = list(NAMES)
ANCH = {s: re.sub(r'[^a-z0-9]+', '-', NAMES[s].lower()).strip('-') for s in ORDER}
CW, GAP, LW = 21, 6, 5
ROMAN = {'1': 'I', '2': 'II', '3': 'III', '4': 'IV', '5': 'V'}


def short(suit, sid):
    return sid.replace(suit + '_', '')


def box_label(sid, n):
    lab = n['label']
    kg = next((x for x in n['summary'] if x.endswith('kg') and not x.startswith('Cap')), '')
    if sid.endswith('_MRG_HandServos') or re.search(r'_MRG_Servo\d$', sid):
        lab = 'Hand servos ' + ('I' if sid.endswith('HandServos') else ROMAN[sid[-1]])
    elif sid in ('AB_Slots1', 'AB_Slots2'):
        lab = 'Belt slots ' + ROMAN[sid[-1]]
    elif lab == 'Rad container':
        lab = 'Rad container ' + sid[-1]
    elif lab == 'Capacity':
        lab = 'Capacity +15kg'
    elif lab.startswith('Faust'):
        lab = 'Faust psy (quest)'
    if kg and lab not in ('Capacity +15kg',):
        lab = f'{lab} {kg}'
    lab = lab.replace(' lining', '').replace('Titanium parts', 'Titanium').replace('Carbon housings', 'Carbon')
    return lab


def excl_groups(suit, nodes):
    pairs, seen = [], set()
    for k, n in nodes.items():
        for b in n.get('block', []):
            key = tuple(sorted((k, b)))
            if key not in seen:
                seen.add(key)
                pairs.append(key)
    letters = {}
    for i, (a, b) in enumerate(pairs):
        L = chr(ord('A') + i)
        letters.setdefault(a, []).append(L)
        letters.setdefault(b, []).append(L)
    return pairs, letters


def render(suit, model, show_clash, base=None):
    nodes = {k: v for k, v in model['nodes'].items() if not v.get('missing') and v.get('part')}
    _, letters = excl_groups(suit, nodes)
    out = []
    for part in PARTS:
        pn = {k: v for k, v in nodes.items() if v['part'] == part}
        if not pn:
            continue
        W = LW + 3 * CW + 2 * GAP
        grid = [[[' ', ''] for _ in range(W)] for _ in range(5)]
        bits = collections.defaultdict(set)

        def x0(t):
            return LW + t * (CW + GAP)

        def put(y, x, s, cls=''):
            for i, ch in enumerate(s):
                if 0 <= x + i < W:
                    grid[y][x + i] = [ch, cls]
        for r in ROWS:
            put(ROWY[r], 0, {'Top': 'TOP', 'None': 'MID', 'Down': 'BOT'}[r], 'lab')
        slots = collections.defaultdict(list)
        for k, n in pn.items():
            slots[(n['h'], n['v'])].append(k)
        notes = []
        for (h, v), ks in slots.items():
            ks = sorted(ks)
            n = pn[ks[0]]
            if len(ks) > 1:
                lab = ' / '.join(box_label(k, pn[k]).split(' +')[0].split(' -')[0] for k in ks)
                cls = 'clash'
            else:
                lab = box_label(ks[0], n)
                cls = 'new' if n.get('new') else ('moved' if n.get('moved') else '')
                if 'Faust' in ks[0] or 'AB_Slots' in ks[0]:
                    cls = cls or 'ext'
            mk = ''.join('×' + L for L in letters.get(ks[0], []))
            if n.get('items'):
                mk += '⚑'
            if cls in ('new', 'moved'):
                mk = '★' + mk
            inner = CW - 2
            body = lab[:inner - len(mk) - (1 if mk else 0)]
            txt = '[' + body.ljust(inner - len(mk)) + mk + ']'
            put(ROWY[v], x0(h), txt, cls or 'node')
        # connectors
        for k, n in pn.items():
            for r in n['req']:
                if r not in pn:
                    if r in nodes:
                        notes.append(f'      {box_label(k, n)} also needs {box_label(r, nodes[r])} ({nodes[r]["part"]})')
                    continue
                rn = pn[r]
                if rn['h'] != n['h'] - 1:
                    notes.append(f'      {box_label(k, n)} (tier {n["h"] + 1}) also needs {box_label(r, rn)} (tier {rn["h"] + 1})')
                    continue
                xs = x0(rn['h']) + CW
                xe = x0(n['h']) - 1
                xm = xs + 2
                y1, y2 = ROWY[rn['v']], ROWY[n['v']]
                for x in range(xs, xm):
                    bits[(y1, x)] |= {'L', 'R'}
                bits[(y1, xm)] |= {'L'}
                if y1 != y2:
                    step = 1 if y2 > y1 else -1
                    bits[(y1, xm)] |= {'D' if step > 0 else 'U'}
                    for y in range(y1 + step, y2, step):
                        bits[(y, xm)] |= {'U', 'D'}
                    bits[(y2, xm)] |= {'U' if step > 0 else 'D'}
                bits[(y2, xm)] |= {'R'}
                for x in range(xm + 1, xe):
                    bits[(y2, x)] |= {'L', 'R'}
                grid[y2][xe] = ['►', 'wire']
        CH = {frozenset('LR'): '─', frozenset('UD'): '│', frozenset('DR'): '┌', frozenset('DL'): '┐', frozenset('UR'): '└',
              frozenset('UL'): '┘', frozenset('LRD'): '┬', frozenset('LRU'): '┴', frozenset('UDR'): '├', frozenset('UDL'): '┤',
              frozenset('UDLR'): '┼', frozenset('L'): '─', frozenset('R'): '─'}
        for (y, x), b in bits.items():
            if grid[y][x][0] == ' ':
                grid[y][x] = [CH.get(frozenset(b), '+'), 'wire']
        head = ' ' * LW + ''.join(f'tier {t + 1}'.ljust(CW + GAP) for t in range(3))
        lines = [f'<span class="sec">{html.escape(PART_NAME[part])}</span>', f'<span class="lab">{html.escape(head.rstrip())}</span>']
        for row in grid:
            s, cur, buf = '', None, ''
            for ch, cls in row:
                if cls != cur:
                    if buf:
                        s += f'<span class="{cur}">{html.escape(buf)}</span>' if cur else html.escape(buf)
                    cur, buf = cls, ''
                buf += ch
            if buf:
                s += f'<span class="{cur}">{html.escape(buf)}</span>' if cur else html.escape(buf)
            lines.append(s.rstrip())
        for nt in sorted(set(notes)):
            lines.append(f'<span class="note">{html.escape(nt)}</span>')
        out.append('\n'.join(lines))
    return '\n\n'.join(out)


def slot(n):
    return f'{n["part"]} {n["h"] + 1} · {ROWN[n["v"]]}' if n.get('part') else '—'


def fx(n):
    s = [x for x in n.get('summary', [])]
    return ', '.join(s) if s else '—'


def node_table(suit):
    cur, pro = M[suit]['nodes'], P[suit]['nodes']
    rows = []
    keys = [k for k in P[suit]['list'] if k in pro] + [k for k in cur if k not in pro]
    keys += [k for k in pro if k not in keys]
    seen = set()
    for k in keys:
        if k in seen:
            continue
        seen.add(k)
        n = pro.get(k) or cur.get(k)
        if n.get('missing'):
            rows.append(f'<tr class="ghost"><td>—</td><td><code>{html.escape(short(suit, k))}</code></td><td colspan="4">Listed on the suit but has no record in the game (vanilla leftover). Never shown.</td><td>ghost</td></tr>')
            continue
        status = 'removed' if k not in pro else ('new' if pro[k].get('new') else ('moved' if pro[k].get('moved') else ''))
        was = ''
        if status == 'moved' and k in cur and not cur[k].get('missing'):
            was = f'<div class="was">was {slot(cur[k])}</div>'
        nodes = pro if k in pro else cur
        needs = ', '.join(box_label(r, nodes[r]) if r in nodes and not nodes[r].get('missing') else short(suit, r) for r in n.get('req', [])) or '—'
        excl = ', '.join(box_label(b, nodes[b]) if b in nodes and not nodes[b].get('missing') else short(suit, b) + ' (missing)' for b in n.get('block', [])) or '—'
        items = ' ⚑ ' + ', '.join(i.replace('Blueprint_', '').replace(suit + '_', '') for i in n.get('items', [])) if n.get('items') else ''
        rows.append(f'<tr class="{status}"><td class="slot">{slot(n)}{was}</td><td><b>{html.escape(box_label(k, n))}</b><div class="sid"><code>{html.escape(short(suit, k))}</code></div></td>'
                    f'<td>{html.escape(fx(n))}</td><td>{html.escape(needs)}{html.escape(items)}</td><td>{html.escape(excl)}</td><td class="num">{n.get("cost") or ""}</td>'
                    f'<td>{status and f"<span class=pill-{status}>{status}</span>"}</td></tr>')
    return ('<div class="tw"><table class="nodes"><thead><tr><th>Slot (column, tier, row)</th><th>Upgrade</th><th>Gives</th><th>Needs first</th>'
            '<th>Excludes</th><th>Cost</th><th>Change</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>')


def excl_table():
    rows = []
    for suit in ORDER:
        nodes = P[suit]['nodes']
        pairs, _ = excl_groups(suit, {k: v for k, v in nodes.items() if not v.get('missing')})
        for i, (a, b) in enumerate(pairs):
            na, nb = nodes.get(a, {}), nodes.get(b, {})
            if na.get('missing') or nb.get('missing') or not na or not nb:
                kind = 'points at a missing node'
                cls = 'warn'
            elif a in nb.get('block', []) and b in na.get('block', []):
                kind = 'either / or'
                cls = ''
            else:
                kind = 'one-way: only ' + (box_label(a, na) if b in na.get('block', []) else box_label(b, nb)) + ' blocks'
                cls = 'warn'
            def cell(k, n):
                if not n or n.get('missing'):
                    return f'<td colspan="2"><code>{html.escape(short(suit, k))}</code> (no record)</td>'
                return f'<td><b>{html.escape(box_label(k, n))}</b><div class="slot">{slot(n)}</div></td><td>{html.escape(fx(n))}</td>'
            rows.append(f'<tr class="{cls}"><td>{html.escape(NAMES[suit])}</td><td class="grp">×{chr(65 + i)}</td>{cell(a, na)}{cell(b, nb)}<td>{html.escape(kind)}</td></tr>')
    return ('<div class="tw"><table class="excl"><thead><tr><th>Suit</th><th>Mark</th><th>Upgrade A</th><th>A gives</th><th>Upgrade B</th>'
            '<th>B gives</th><th>Kind</th></tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div>')


def clash_rows():
    rows = []
    for suit in ORDER:
        nodes = {k: v for k, v in M[suit]['nodes'].items() if not v.get('missing') and v.get('part')}
        occ = collections.defaultdict(list)
        for k, n in nodes.items():
            occ[(n['part'], n['h'], n['v'])].append(k)
        for (p, h, v), ks in sorted(occ.items()):
            if len(ks) > 1:
                fix = []
                for k in ks:
                    pn = P[suit]['nodes'].get(k)
                    if pn and (pn['part'], pn['h'], pn['v']) != (p, h, v):
                        fix.append(f'{box_label(k, pn)} → {slot(pn)}')
                src = 'Triple Artifact Belt' if any('AB_Slots' in k for k in ks) else 'vanilla data'
                rows.append(f'<tr><td>{html.escape(NAMES[suit])}</td><td class="slot">{p} {h + 1} · {ROWN[v]}</td><td>{html.escape(" + ".join(box_label(k, nodes[k]) for k in ks))}</td>'
                            f'<td>{src}</td><td>{html.escape("; ".join(fix))}</td></tr>')
    return ('<div class="tw"><table><thead><tr><th>Suit</th><th>Slot</th><th>Nodes on the same spot</th><th>Comes from</th><th>Proposed fix</th></tr></thead><tbody>'
            + ''.join(rows) + '</tbody></table></div>')


def changes_list(suit):
    items = [c for c in C.get(suit, []) if not c.startswith(('Belt slots I/II', 'Hand servos split'))]
    return ''.join(f'<li>{html.escape(c)}</li>' for c in items)


suits_html = []
for s in ORDER:
    ch = changes_list(s)
    suits_html.append(f'''<section class="suit" id="{ANCH[s]}">
<h2>{html.escape(NAMES[s])}</h2>
<p class="code"><code>{s}</code></p>
{('<ul class="chg">' + ch + '</ul>') if ch else '<p class="muted">Only the shared changes (servo line, belt slots).</p>'}
<h3>Layout as installed</h3>
<div class="pw"><pre class="schema">{render(s, P[s], False)}</pre></div>
<details><summary>Layout before this build</summary><div class="pw"><pre class="schema">{render(s, M[s], True)}</pre></div></details>
<details><summary>Every upgrade on this suit ({sum(1 for k in P[s]['nodes'] if not P[s]['nodes'][k].get('missing'))} nodes)</summary>{node_table(s)}</details>
</section>''')

nav = ''.join(f'<a href="#{ANCH[s]}">{html.escape(NAMES[s].replace(" exoskeleton", "").replace("Exoskeleton (Neutral)", "Neutral"))}</a>' for s in ORDER)

page = f'''<title>Exo Upgrade Schema</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;600&family=Oswald:wght@500&display=swap">
<style>
/* Layout: a field technician's sheet - one narrow reading column, schemas in monospace panels that scroll sideways on their own */
:root {{
  --bg: #eceee8; --panel: #f7f8f4; --fg: #1d221d; --muted: #5d665c; --line: #c9cec3;
  --accent: #9a5b00; --new: #23784a; --moved: #1d5aa6; --clash: #b0261d; --ext: #6b4fa0;
  --f-display: 'Oswald', 'Arial Narrow', sans-serif; --f-body: 'IBM Plex Sans', system-ui, sans-serif; --f-mono: 'IBM Plex Mono', Consolas, monospace;
}}
@media (prefers-color-scheme: dark) {{ :root:not([data-theme="light"]) {{
  --bg: #111511; --panel: #181e18; --fg: #dbe2d8; --muted: #93a090; --line: #2e372e;
  --accent: #e3a33a; --new: #66c58c; --moved: #7cadf2; --clash: #f2776d; --ext: #b9a0ec; color-scheme: dark }} }}
:root[data-theme="dark"] {{ --bg: #111511; --panel: #181e18; --fg: #dbe2d8; --muted: #93a090; --line: #2e372e;
  --accent: #e3a33a; --new: #66c58c; --moved: #7cadf2; --clash: #f2776d; --ext: #b9a0ec; color-scheme: dark }}
body {{ background: var(--bg); color: var(--fg); font: 15px/1.55 var(--f-body);
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); padding-block: 24px 64px; }}
main {{ max-width: 1080px; margin: 0 auto; display: grid; gap: 28px; }}
h1, h2 {{ font-family: var(--f-display); font-weight: 500; letter-spacing: .02em; text-wrap: balance; margin: 0; }}
h1 {{ font-size: 2.1rem; text-transform: uppercase; }}
h2 {{ font-size: 1.45rem; text-transform: uppercase; }}
h3 {{ font-size: .8rem; text-transform: uppercase; letter-spacing: .12em; color: var(--muted); margin: 18px 0 6px; }}
p {{ max-width: 68ch; margin: 0; }}
.muted, .code {{ color: var(--muted); }}
code {{ font-family: var(--f-mono); font-size: .82em; }}
nav {{ position: sticky; top: env(safe-area-inset-top, 0px); z-index: 5; background: var(--bg); border-bottom: 1px solid var(--line);
  display: flex; flex-wrap: wrap; gap: 4px 14px; padding: 8px 0; font-size: .85rem; }}
body::before {{ content: ""; position: fixed; inset: 0 0 auto; height: env(safe-area-inset-top, 0px); z-index: 10; background: var(--bg); }}
nav a {{ color: var(--accent); text-decoration: none; }} nav a:hover, nav a:focus-visible {{ text-decoration: underline; }}
.intro {{ display: grid; gap: 12px; }}
.legend {{ display: flex; flex-wrap: wrap; gap: 8px 18px; font-size: .85rem; font-family: var(--f-mono); }}
.pw, .tw {{ overflow-x: auto; background: var(--panel); border: 1px solid var(--line); border-radius: 4px; }}
pre.schema {{ margin: 0; padding: 14px 16px; font: 12.5px/1.35 var(--f-mono); }}
.sec {{ color: var(--accent); font-weight: 600; }}
.lab {{ color: var(--muted); }}
.wire {{ color: var(--muted); }}
.note {{ color: var(--muted); font-style: italic; }}
.new {{ color: var(--new); font-weight: 600; }} .moved {{ color: var(--moved); font-weight: 600; }}
.clash {{ color: var(--clash); font-weight: 600; }} .ext {{ color: var(--ext); }}
details {{ margin-top: 10px; }} summary {{ cursor: pointer; color: var(--accent); font-size: .9rem; }}
summary:focus-visible {{ outline: 2px solid var(--accent); outline-offset: 2px; }}
table {{ border-collapse: collapse; width: 100%; font-size: .84rem; font-variant-numeric: tabular-nums; }}
th, td {{ text-align: left; vertical-align: top; padding: 7px 10px; border-bottom: 1px solid var(--line); }}
th {{ font-size: .72rem; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); white-space: nowrap; }}
td.slot, .slot {{ font-family: var(--f-mono); font-size: .8rem; white-space: nowrap; color: var(--muted); }}
.was {{ font-size: .75rem; color: var(--moved); }}
.sid {{ color: var(--muted); }}
td.num {{ text-align: right; font-family: var(--f-mono); }}
.grp {{ font-family: var(--f-mono); color: var(--accent); }}
tr.warn td {{ color: var(--clash); }}
tr.removed td {{ text-decoration: line-through; color: var(--muted); }}
tr.ghost td {{ color: var(--muted); font-style: italic; }}
[class^="pill-"] {{ font-size: .72rem; text-transform: uppercase; letter-spacing: .08em; font-weight: 600; }}
.pill-new {{ color: var(--new); }} .pill-moved {{ color: var(--moved); }} .pill-removed {{ color: var(--clash); text-decoration: none; }}
.cov-full {{ color: var(--new); font-weight: 600; }} .cov-part {{ color: var(--accent); }} .cov-none {{ color: var(--muted); }}
.suit {{ display: grid; gap: 6px; padding-top: 10px; border-top: 2px solid var(--fg); }}
ul.chg {{ margin: 4px 0 0; padding-left: 20px; max-width: 80ch; }}
.decide ol {{ margin: 0; padding-left: 22px; display: grid; gap: 8px; max-width: 80ch; }}
@media (prefers-reduced-motion: reduce) {{ * {{ scroll-behavior: auto !important; }} }}
</style>
<main>
<header class="intro">
<h1>Exo upgrade schema</h1>
<p>The upgrade screens of all 10 player exoskeletons as built and installed on 29 November 2026 (exo rework v3: Panzer v2 tree, artifact slots built into the suits), read from the game data plus every installed mod. Each column has three tiers (left to right) and three rows (top, middle, bottom). Arrows show what an upgrade needs first. Each suit also keeps its layout from before this pass, for comparison.</p>
<div class="legend"><span class="new">[★ new]</span><span class="moved">[★ moved]</span><span class="clash">[A / B] two nodes on one spot</span><span class="ext">[from another mod or quest]</span><span>×A = either/or pair A</span><span>⚑ needs a flash drive or quest item</span></div>
</header>
<nav aria-label="Suits">{nav}</nav>
<section class="decide" id="review">
<h2>What this build changed</h2>
<ol>
<li><b>Hand servos in three tiers</b> on the Stock middle row, each needing the one before. I: sway −10%, recoil −10%. II: sway −10%, recoil −8%, spread −5%. III: sway −10%, recoil −7%, spread −5%. The totals stay −30% / −25% / −10%. The Faust psy node stays where it is: quests fire on installing that exact node and add it to technicians by name, so it cannot move.</li>
<li><b>Old single servo node removed</b> from the Body column on the Varta battle, Heavy Monolith and Panzer exos. The Stock line replaces it. On a saved suit where it is already installed, the effect may drop off.</li>
<li><b>Artifact belt slots moved</b> from Body tier 1/2 bottom to Stock tier 2/3 top, for every armor. They overlapped a vanilla node on all 10 exos (table below). No other armor upgrade in the game or in your mods uses those spots. Belt slots I has no line leading into it.</li>
<li><b>Vanilla overlaps fixed</b> on the Mercenary, Monolith, Varta, Heavy Freedom and Panzer exos: one of the two nodes moves to the free row of the same tier. Requirements stay the same; only the row changes.</li>
<li><b>Heavy Freedom one-way block fixed:</b> psy III now also blocks radiation III, like the other direction.</li>
<li><b>Heavy Duty row typo fixed:</b> the fire lining's row was written <code>top</code> instead of <code>Top</code>.</li>
<li><b>Ghost entries dropped:</b> the Neutral and Heavy Monolith exos listed an upgrade that has no record (chemical + fire III, bottom). Neutral chemical + fire III still blocks that missing node, which is harmless, so it was left alone.</li>
<li><b>Panzer:</b> ceramic plates had two connection lines for one requirement; now one.</li>
<li><b>Technicians:</b> every technician who services a suit can now install all of its nodes, including the belt slots. Nikolaj was the only one missing them (table below).</li>
</ol>
<p class="muted">Not changed, to check in game: six nodes on the Heavy Freedom and Heavy Duty exos each need two upgrades that block each other (marked ⇄ in the node tables). Vanilla uses this for "either one of these" paths, so a node like Heavy Duty electrical II should unlock after you buy chemical I <i>or</i> fire I. If it stays locked after one of them, the game reads "needs" as "all of these" and those six nodes can never be installed; tell me and I will rewire them.</p>
</section>
<section>
<h2>Technicians</h2>
<p class="muted">Who can install the exo upgrades. A technician installs an upgrade only when its name is in that technician's list. The lists are OXA's (it replaces 15 of them), or vanilla's, plus the merged fix's additions. The Faust psy upgrade is added by the quest.</p>
{tech_table()}
</section>
<section>
<h2>Nodes that were on the same spot (before this build)</h2>
<p class="muted">Two upgrades with the same column, tier and row are drawn on top of each other on the upgrade screen. The last column shows where this build put them.</p>
{clash_rows()}
</section>
<section>
<h2>Either / or upgrades</h2>
<p class="muted">Buying one locks the other. The marks match the ×A, ×B tags in the schemas.</p>
{excl_table()}
</section>
{''.join(suits_html)}
</main>'''
open(OUT, 'w', encoding='utf-8').write(page)
print('wrote', OUT, len(page))
