# -*- coding: utf-8 -*-
"""panzer_page.py : Panzer (Exoskeleton_Dolg_Armor) rework proposal page - ASCII schema, totals, real-life review."""
import json, sys, re, html, runpy, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
G = runpy.run_path(os.path.join(HERE, 'gen_html.py'), run_name='lib') if False else None
sys.argv = ['gen_html.py', os.path.join(HERE, 'model.json'), os.path.join(HERE, 'built_page.json'), os.path.join(HERE, 'changes.json'),
            os.path.join(HERE, '_tmp_schema.html'), os.path.join(HERE, 'coverage.json')]
G = runpy.run_path(os.path.join(HERE, 'gen_html.py'))
render, box_label = G['render'], G['box_label']
STYLE = re.search(r'<style>.*?</style>', open(os.path.join(HERE, '_tmp_schema.html'), encoding='utf-8').read(), re.S).group(0)
S = 'Exoskeleton_Dolg_Armor'
P = S + '_'
built = json.load(open(os.path.join(HERE, 'model.json'), encoding='utf-8'))[S]
cur_nodes = {k: v for k, v in built['nodes'].items() if not v.get('missing')}
NOW_NODES = json.load(open(os.path.join(HERE, 'built.json'), encoding='utf-8'))[S]['nodes']      # installed build (Stock column)

# ------------------------------------------------------------------ proposal
# (sid, part, tier 1-3, row, label, gives[list], load_kg(+ = carry penalty, - = lighter suit), needs[sid], flash drive, why)
sys.path.insert(0, HERE)
from panzer_nodes import NEW
STOCK_KEEP = ['FaustPsyResist_Quest_1_1', 'AB_Slots1', 'AB_Slots2', 'MRG_Servo1', 'MRG_Servo2', 'MRG_Servo3', 'MRG_Speed1', 'MRG_Speed2', 'MRG_Speed3']
GRIP_KEEP = []
ROWL = {'Top': 'Down', 'Down': 'Top', 'None': 'Middle'}
sid = lambda x: x if x.startswith(('FaustPsy', 'AB_Slots')) else P + x
prop = {}
for s_, part, t, row, lab, gives, kg, req, fd, why in NEW:
    k = sid(s_)
    summ = list(gives)
    o = cur_nodes.get(k)
    n = {'part': part, 'h': t - 1, 'v': row, 'req': [sid(r) for r in req], 'block': [], 'lines': [ROWL[row]] * len(req) if req else ['None'],
         'items': [f'Blueprint_{S}_Upgrade_{fd}'] if fd else [], 'cost': [7500, 15000, 30000][t - 1], 'summary': summ, 'label': lab, 'why': why, 'kg': kg}
    if not o:
        n['new'] = True
    elif (o['part'], o['h'], o['v']) != (part, t - 1, row):
        n['moved'] = True
    prop[k] = n
for x in STOCK_KEEP + GRIP_KEEP:
    k = sid(x)
    prop[k] = dict(NOW_NODES[k])
    prop[k]['kg'] = 0
model_prop = {'list': list(prop), 'nodes': prop}
model_cur = {'list': built['list'], 'nodes': cur_nodes}

# ------------------------------------------------------------------ totals
def totals(nodes, real_kg):
    t = collections.Counter()
    for k, n in nodes.items():
        for g in n.get('summary', []):
            m = re.match(r'(Strike|Dur|Fire|Electro|Chem|Rad|Psy|Stam|Speed)\+([\d.]+)%', g)
            if m:
                t[m.group(1)] += float(m.group(2))
            m = re.match(r'(?:Cap|Max)\+([\d.]+)kg', g)
            if m:
                t['Cap'] += float(m.group(1))
            m = re.match(r'(Sway|Recoil|Spread)-([\d.]+)%', g)
            if m:
                t[m.group(1)] += float(m.group(2))
        kg = real_kg(k, n)
        if kg > 0:
            t['Load'] += kg
        elif kg < 0:
            t['Suit'] += kg
    return t


def cur_kg(k, n):
    for g in n.get('summary', []):
        m = re.match(r'([+-][\d.]+)kg$', g)
        if m:
            return float(m.group(1))
    return 0
TC, TP = totals(cur_nodes, cur_kg), totals(prop, lambda k, n: n['kg'])
BASE = {'Strike': 5.6, 'Fire': 32.5, 'Electro': 32.5, 'Chem': 36.0, 'Rad': 60.0, 'Psy': 20.0}
CAP = {'Strike': 10, 'Fire': 90, 'Electro': 90, 'Chem': 90, 'Rad': 85, 'Psy': 90}
PROT = [('Strike', 'Physical (strike)', 'rifles pierce at 1–3, Gauss 4; at 10 almost every round stops at the plate'),
        ('Fire', 'Thermal', 'fire anomalies, flamers'), ('Electro', 'Electrical', 'electro anomalies'),
        ('Chem', 'Chemical', 'acid anomalies, toxic gas'), ('Rad', 'Radiation', 'radiation fields, contaminated dust'),
        ('Psy', 'Psy (including the Faust quest upgrade)', 'psy fields, controllers')]
def absval(k, pct):
    return min(CAP[k], BASE[k] * (1 + pct / 100))
def bar(v, cap):
    return f'{v:.1f}' if cap == 10 else f'{v:.0f}'
tot_rows = ''.join(
    f'<tr><td>{lab}<div class="sid">{html.escape(why)}</div></td><td class="num">{bar(BASE[k], CAP[k])}</td>'
    f'<td class="num">{bar(absval(k, TC[k]), CAP[k])} <span class="sid">(+{TC[k]:g}%)</span></td>'
    f'<td class="num"><b>{bar(absval(k, TP[k]), CAP[k])}</b> <span class="sid">(+{TP[k]:g}%)</span></td><td class="num">{CAP[k]}</td></tr>'
    for k, lab, why in PROT)
other_rows = ''.join(f'<tr><td>{lab}</td><td class="num">{a}</td><td class="num"><b>{b}</b></td></tr>' for lab, a, b in (
    ('Durability', f'+{TC["Dur"]:g}%', f'+{TP["Dur"]:g}%'),
    ('Stamina regeneration', f'+{TC["Stam"]:g}%', f'+{TP["Stam"]:g}%'),
    ('Bleeding', '—', 'stops faster (hemostatic liner)'),
    ('Health', '—', 'slow regeneration (auto-injector)'),
    ('Movement speed (leg actuators)', f'+{TC["Speed"]:g}%', f'+{TP["Speed"]:g}%'),
    ('Arm servos: sway / recoil / spread', '−30% / −25% / −10%', '−30% / −25% / −10%'),
    ('Artifact slots', '3 built in + 5 container upgrades', '5 built in, all radiation-protected')))
def carry(t, cap_bonus):
    suit = 30 + t['Suit']
    bonus = 60 + t['Cap'] - t['Load']
    return 50 + min(bonus, cap_bonus[0]), 80 + min(bonus, cap_bonus[1]), suit, bonus
cc, cp = carry(TC, (90, 140)), carry(TP, (250, 250))
carry_rows = (f'<tr><td>Carry bonus from the suit and its upgrades</td><td class="num">+{cc[3]:g} kg</td><td class="num"><b>+{cp[3]:g} kg</b></td></tr>'
              f'<tr><td>No-penalty weight</td><td class="num">{cc[0]:g} kg <span class="sid">(game cap +90)</span></td><td class="num"><b>{cp[0]:g} kg</b></td></tr>'
              f'<tr><td>Maximum weight</td><td class="num">{cc[1]:g} kg <span class="sid">(game cap +140)</span></td><td class="num"><b>{cp[1]:g} kg</b></td></tr>'
              f'<tr><td>Suit weight (counts against those)</td><td class="num">{cc[2]:g} kg</td><td class="num"><b>{cp[2]:g} kg</b></td></tr>'
              f'<tr><td>Free load before slowing down</td><td class="num">{cc[0]-cc[2]:g} kg</td><td class="num"><b>{cp[0]-cp[2]:g} kg</b></td></tr>')

# ------------------------------------------------------------------ real-life review of vanilla either/or pairs
PAIRS = [
 ('Psy damper', 'Radiation lining', 7, 'No', 'A psy damper is electronics in the collar/helmet; a radiation shield is a layer on the torso. Different parts, different places.'),
 ('Capacity (back frame)', 'Ceramic plates', 6, 'No', 'A load frame sits on the back, plates in the front carrier. The only real limit is total mass, which the carry penalty already covers.'),
 ('Carbon housings', 'Titanium parts', 3, 'No', 'Covers and frame are different components; real exos use both.'),
 ('Electrical lining', 'Fire lining', 2, 'No', 'Firefighter and electrician suits stack Nomex over a dielectric layer.'),
 ('Electro + Chem', 'Fire + Chem', 3, 'Partly', 'Both are full-suit composite layers; wearing two adds bulk at the joints. A real suit could carry both at a mobility cost, which the weight penalty models.'),
 ('Chemical lining', 'Fire lining', 2, 'No', 'CBRN suits combine a flame-resistant shell with a chemical barrier as standard.'),
 ('Carbon housings', 'Steel plates', 1, 'No', 'Unrelated parts.'),
 ('Ceramic plates', 'Servo tuning', 1, 'No', 'Unrelated parts.'),
 ('Radiation lining', 'Titanium parts', 1, 'No', 'Unrelated parts.'),
]
pair_rows = ''.join(f'<tr><td>{a}</td><td>{b}</td><td class="num">{n}</td><td class="{"warn" if v=="Partly" else ""}"><b>{v}</b></td><td>{html.escape(w)}</td></tr>' for a, b, n, v, w in PAIRS)

# ------------------------------------------------------------------ node table
SEC = {'Barrel': 'Chest plates', 'Handguard': 'Outer shell (NBC)', 'Body': 'Power and frame', 'PistolGrip': 'Belt and life support', 'Stock': 'Modules (head)'}
def node_rows():
    out = []
    for part in ['Barrel', 'Handguard', 'Body', 'PistolGrip']:
        for k, n in sorted(((k, n) for k, n in prop.items() if n['part'] == part), key=lambda x: (x[1]['h'], ['Top', 'None', 'Down'].index(x[1]['v']))):
            st = 'new' if n.get('new') else ('moved' if n.get('moved') else '')
            needs = ', '.join(prop[r]['label'] for r in n['req']) or '—'
            fd = f' ⚑ flash drive {n["items"][0][-1]}' if n['items'] else ''
            kg = n['kg']
            kgs = f'+{kg:g} kg load' if kg > 0 else (f'{kg:g} kg suit' if kg < 0 else '—')
            was = ''
            if k in cur_nodes and st == 'moved':
                o = cur_nodes[k]
                was = f'<div class="was">was {o["part"]} {o["h"]+1} · {["top","middle","bottom"][["Top","None","Down"].index(o["v"])]} ({html.escape(o["label"])})</div>'
            out.append(f'<tr class="{st}"><td class="slot">{SEC[part]}<br>{n["h"]+1} · {["top","middle","bottom"][["Top","None","Down"].index(n["v"])]}{was}</td>'
                       f'<td><b>{html.escape(n["label"])}</b><div class="sid"><code>{html.escape(k.replace(P, ""))}</code></div></td>'
                       f'<td>{html.escape(", ".join(g for g in n["summary"] if not g.endswith("kg") or g.startswith("Cap")) or "—")}</td>'
                       f'<td class="num">{kgs}</td><td>{html.escape(needs)}{fd}</td><td>{html.escape(n["why"])}</td>'
                       f'<td>{st and f"<span class=pill-{st}>{st}</span>"}</td></tr>')
    return ''.join(out)

dropped = [k for k in cur_nodes if k not in prop]
page = f'''<title>Panzer Exo Rework</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;600&family=Oswald:wght@500&display=swap">
{STYLE}
<main>
<header class="intro">
<h1>Panzer exo rework</h1>
<p>The new upgrade tree for the Duty Panzer exoskeleton (<code>{S}</code>), built as a sealed heavy assault suit. Installed on 29 November 2026 (not yet tested in game); prices are temporarily 150 coupons for testing. Each column has three tiers (left to right) and three rows. Arrows show what an upgrade needs first.</p>
<div class="legend"><span class="new">[★ new]</span><span class="moved">[★ moved]</span><span class="ext">[from another mod or quest]</span><span>⚑ needs a Panzer flash drive or quest item</span></div>
</header>
<section class="decide">
<h2>The upgrade spots</h2>
<p>The suit screen has five upgrade columns, each tied to a marker on the suit picture. Two of the markers sit on top of each other, which is why you see four spots:</p>
<div class="tw"><table><thead><tr><th>Column</th><th>Marker position (vanilla)</th><th>Where it points</th><th>Proposed role</th></tr></thead><tbody>
<tr><td>Barrel</td><td class="slot">48.6, −80.2</td><td>upper chest</td><td>Chest plates: ballistic protection and the carrier</td></tr>
<tr class="warn"><td>Handguard</td><td class="slot">53.0, −75.2</td><td>upper chest, 6 units from Barrel: the two overlap</td><td>Outer shell (NBC): fire, chemical, electrical. Marker moved to the shoulder so it gets its own spot (exact numbers tuned from a screenshot).</td></tr>
<tr><td>Body</td><td class="slot">−0.8, 56.2</td><td>belly</td><td>Power and frame: power cell, sprint, back frame, radiation shield, psy damper</td></tr>
<tr><td>PistolGrip</td><td class="slot">72.7, 172.7</td><td>hip / belt</td><td>Belt and life support: hip power pack, hip actuators, hemostatic liner, auto-injector. Free now that the exo has its 5 radiation-protected artifact slots built in.</td></tr>
<tr><td>Stock</td><td class="slot">−49.9, −234</td><td>head ("Modules")</td><td>Modules: Faust psy quest, belt slots, arm servos I–III, leg actuators I–III, unchanged</td></tr>
</tbody></table></div>
</section>
<section>
<h2>Can upgrades really exclude each other?</h2>
<p class="muted">Every either/or pair in the vanilla exo trees, checked against how real protective suits are built. Your doubt holds: none of them is a physical conflict. The real limits are mass and bulk, and the rework already charges every heavy material against the carry limits. So the proposed Panzer has <b>no either/or locks</b>: every upgrade can be installed together.</p>
<div class="tw"><table><thead><tr><th>Upgrade A</th><th>Upgrade B</th><th>Suits</th><th>Real conflict?</th><th>Why</th></tr></thead><tbody>{pair_rows}</tbody></table></div>
</section>
<section>
<h2>Panzer tree (installed)</h2>
<div class="pw"><pre class="schema">{render(S, model_prop, False)}</pre></div>
<details><summary>Panzer tree before this build</summary><div class="pw"><pre class="schema">{render(S, model_cur, False)}</pre></div></details>
</section>
<section>
<h2>Every proposed upgrade</h2>
<p class="muted">Percentages scale the Panzer's own base value (that is how the game applies them). "Load" is taken off both carry limits (the game can only lower a suit's own weight); "suit" lowers the suit's weight. Prices follow the vanilla tiers (7,500 / 15,000 / 30,000 coupons). The four Panzer flash drives: 1 ceramic face, 2 the three shell composites, 3 titanium skeleton and psy damper, 4 auto-injector.</p>
<div class="tw"><table class="nodes"><thead><tr><th>Column · slot</th><th>Upgrade</th><th>Gives</th><th>Weight</th><th>Needs first</th><th>What it is</th><th>Change</th></tr></thead><tbody>{node_rows()}</tbody></table></div>
<p class="muted">Removed from the tree: {", ".join(html.escape(cur_nodes[k]["label"]) for k in dropped) or "nothing"}. The five container upgrades go because the slots and their radiation protection are built into the suit. The modules column stays as it is.</p>
</section>
<section>
<h2>What a fully upgraded Panzer gets</h2>
<p class="muted">Everything can be installed together. Protection is shown on the game's own scale (strike capped at 10, radiation at 85, the rest at 90).</p>
<div class="tw"><table><thead><tr><th>Protection</th><th>Base Panzer</th><th>Before, fully upgraded</th><th>Now, fully upgraded</th><th>Game cap</th></tr></thead><tbody>{tot_rows}</tbody></table></div>
<div class="tw"><table><thead><tr><th>Other</th><th>Before</th><th>Now</th></tr></thead><tbody>{other_rows}</tbody></table></div>
<h3>Carrying, fully upgraded</h3>
<div class="tw"><table><thead><tr><th></th><th>Before</th><th>Now</th></tr></thead><tbody>{carry_rows}</tbody></table></div>
<p class="muted">The 140 kg barrier is a hard game limit: the effect caps allow at most +140 kg on maximum weight and +90 kg on no-penalty weight, whatever the suit gives. The proposal raises both caps to +250 kg. That limit is global, so artifacts and backpacks can then also stack past it.</p>
</section>
<section class="decide">
<h2>For your review</h2>
<ol>
<li><b>Carry past 140 kg:</b> the game's carry caps go up to +250 kg. Power cell, back frame, titanium skeleton, heavy drives and the two hip upgrades add +90 kg in total, so the fully upgraded Panzer carries more than today even after the plates and shell take their weight.</li>
<li><b>Protection that matters:</b> each fully upgraded protection now lands near the game cap. The ceramic face takes strike to the cap of 10, where even AP rifle rounds stop at the plate. The heat coating, Faraday mesh and sealed joints get the biggest boosts, because their real counterparts are what keep people alive next to fire, high voltage and toxic gas. Radiation gains are deliberately modest for the lead layers and large for sealing and breathing, as in reality.</li>
<li><b>No either/or locks</b> on the Panzer. Mass is the limit instead.</li>
<li><b>Four columns rebuilt:</b> chest plates, outer shell, power and frame, and belt and life support. 12 upgrades are new; the vanilla ones keep their names and move to where they belong. The modules column stays.</li>
<li><b>Artifact slots:</b> 5 built in, all radiation-protected (exo class). The container upgrades leave the tree.</li>
<li><b>Handguard marker moved</b> to the shoulder so all five columns get their own spot.</li>
<li><b>Saves:</b> vanilla upgrades keep their names, so ones already installed stay installed; they only move on the screen.</li>
<li><b>Prices:</b> vanilla tier prices. Your earlier merged fix set every Panzer upgrade to 150 coupons; say if that should stay.</li>
</ol>
</section>
</main>'''
open(os.path.join(HERE, 'panzer_rework.html'), 'w', encoding='utf-8').write(page)
json.dump(model_prop, open(os.path.join(HERE, 'panzer_proposal.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('dropped', dropped)
print('totals now', dict(TC)); print('totals new', dict(TP)); print('carry', cc, cp)
