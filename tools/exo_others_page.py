# -*- coding: utf-8 -*-
"""Review page for the Panzer-style rework of the other nine exoskeletons (reads exo_plan.json)."""
import json, html, os

HERE = os.path.dirname(os.path.abspath(__file__))
P = json.load(open(os.path.join(HERE, 'exo_plan.json'), encoding='utf-8'))
E = html.escape
CAP = {'Strike': 10, 'Fire': 90, 'Electro': 90, 'Chem': 90, 'Rad': 85, 'Psy': 90}
NAMES = {'Strike': 'Physical', 'Fire': 'Thermal', 'Electro': 'Electrical', 'Chem': 'Chemical', 'Rad': 'Radiation', 'Psy': 'Psy'}
COLS = [('Barrel', 'Chest plates'), ('Handguard', 'Outer shell / NBC'), ('Body', 'Power and frame'), ('PistolGrip', 'Belt and life support')]
ROWN = {'Top': 'top', 'None': 'middle', 'Down': 'bottom'}
CLASS_TXT = {'std': 'Standard · 2nd generation', 'battle': "Battle · Loners' exo, upgraded", 'heavy': 'Heavy · 1st generation', 'gen3': 'Prototype · 3rd generation'}


def fmt(k, v):
    return f'{v:.1f}' if k == 'Strike' else f'{v:.0f}'


def carry_kg(rows):
    t = 0
    for r in rows:
        for g in r['gives']:
            if g.startswith('Cap+'):
                t += int(g[4:-2])
    return t


def suit_section(sid, p):
    cls = p['class']
    rows = p['rows']
    fire_chem_bp = next((r['blueprint'] for r in rows if r['role'] == 'protectionThermal_protectionChemica_Left_3_1'), [])
    up_kg = 0
    body = []
    for part, title in COLS:
        cells = []
        for r in [r for r in rows if r['part'] == part]:
            skip = r['skip']
            needs = list(r['needs'])
            needs_lab = ', '.join(next(x['label'] for x in rows if x['role'] == n) for n in needs) or '—'
            bp = r['blueprint']
            bp_note = ''
            if bp:
                bp_note = f'<span class="chip bp">blueprint {", ".join(bp)} (vanilla)</span>'
            elif r['fd_panzer'] and not r['vanilla'] and r['role'] == 'MRG_Rebreather' and fire_chem_bp:
                bp_note = f'<span class="chip bp">blueprint {", ".join(fire_chem_bp)} (as fire + chem)</span>'
            elif r['fd_panzer'] and not r['vanilla']:
                bp_note = '<span class="chip open">no blueprint</span>'
            src = (f'<span class="chip van">vanilla</span><code>{E(r["vanilla"])}</code>' if r['vanilla']
                   else '<span class="chip uniq">unique to this suit</span>' if r['unique'] else '<span class="chip new">new</span>')
            gives = ', '.join(g for g in r['gives']) or '—'
            kg = r['kg']
            if not skip:
                up_kg += kg
            kgs = (f'+{kg:g}' if kg > 0 else f'{kg:g}') + ' kg' if kg else '—'
            if skip:
                cells.append(f'<tr class="skip"><td>{r["tier"]} · {ROWN[r["row"]]}</td><td><b>{E(r["label"])}</b></td>'
                             f'<td colspan="4">Left out: {E(skip)}.</td></tr>')
                continue
            was = f'<div class="was">vanilla: {E(", ".join(r["vanilla_was"] or []))}</div>' if r['vanilla'] else ''
            cells.append(f'<tr><td class="pos">{r["tier"]} · {ROWN[r["row"]]}</td><td><b>{E(r["label"])}</b><div class="src">{src}</div>{was}</td>'
                         f'<td>{E(gives)}</td><td class="num">{kgs}</td><td>{E(needs_lab)}</td><td>{bp_note}</td></tr>')
        body.append(f'<tr class="grp"><th colspan="6">{title}</th></tr>' + ''.join(cells))
    tot_rows = ''.join(
        f'<tr><td>{NAMES[k]}</td><td class="num">{fmt(k, p["base"][k])}</td><td class="num"><b>{fmt(k, p["totals"][k])}</b></td>'
        f'<td class="num muted">{CAP[k]}</td></tr>' for k in ('Strike', 'Fire', 'Electro', 'Chem', 'Rad', 'Psy'))
    cap_up = carry_kg([r for r in rows if not r['skip']])
    max_w = 80 + min(250, p['carry'] + cap_up)
    dropped = ''.join(f'<li><code>{E(k)}</code> <span class="muted">({E(", ".join(s or []))})</span></li>' for k, s in p['dropped'])
    reused = sum(1 for r in rows if r['vanilla'])
    newbase = (f'<p class="note"><b>New base protection</b> (physical {fmt("Strike", p["base"]["Strike"])}, fire {fmt("Fire", p["base"]["Fire"])}, electric {fmt("Electro", p["base"]["Electro"])}, chemical {fmt("Chem", p["base"]["Chem"])}, radiation {fmt("Rad", p["base"]["Rad"])}, psy {fmt("Psy", p["base"]["Psy"])}); {E(p["new_base"])}.</p>' if p['new_base'] else '')
    return f'''
<section class="suit" id="{sid}">
  <div class="suit-head">
    <h2>{E(p["label"])}</h2>
    <span class="chip cls {cls}">{CLASS_TXT[cls]}</span>
    <code class="sid">{sid}</code>
  </div>
  <div class="facts">
    <div><span class="k">Suit weight</span><span class="v">{p['suit_kg']} kg → {p['suit_kg'] + up_kg:g} kg fully upgraded</span></div>
    <div><span class="k">Maximum carry</span><span class="v">{80 + p['carry']} kg → {max_w} kg fully upgraded</span></div>
    <div><span class="k">Reused vanilla upgrades</span><span class="v">{reused} of the {len(rows)} upgrades</span></div>
  </div>
  {newbase}
  <div class="grid2">
    <div class="tw"><table class="tree"><thead><tr><th>Tier · row</th><th>Upgrade</th><th>Gives</th><th>Weight</th><th>Needs</th><th>Blueprint</th></tr></thead>
      <tbody>{"".join(body)}</tbody></table></div>
    <div class="side">
      <div class="tw"><table class="tot"><thead><tr><th>Protection</th><th>Base</th><th>Full</th><th>Cap</th></tr></thead><tbody>{tot_rows}</tbody></table></div>
      <h3>Leaves the tree</h3>
      <ul class="drop">{dropped or '<li class="muted">nothing</li>'}</ul>
    </div>
  </div>
</section>'''


CSS = '''
<title>Exoskeleton Rework Plan</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&family=IBM+Plex+Sans+Condensed:wght@600;700&family=IBM+Plex+Mono:wght@400;500&display=swap">
<style>
/* layout: a technician's spec sheet - one wide reading column, each suit a self-contained block with its tree beside its totals */
:root {
  --bg: #f3f2ee; --panel: #fbfaf7; --fg: #1d211c; --muted: #646b60; --line: #d6d6cc;
  --accent: #6b7f2a; --van: #2f6f8f; --new: #8a5a12; --bp: #7a3e8c; --open: #a23b2a;
  --f-body: "IBM Plex Sans", system-ui, sans-serif; --f-head: "IBM Plex Sans Condensed", "Arial Narrow", sans-serif;
  --f-mono: "IBM Plex Mono", ui-monospace, Consolas, monospace;
}
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {
  --bg: #161814; --panel: #1d201b; --fg: #e4e6dd; --muted: #9aa092; --line: #343a31;
  --accent: #b5c96a; --van: #79b6d4; --new: #e0aa5a; --bp: #c999db; --open: #ef8a77; color-scheme: dark } }
:root[data-theme="dark"] {
  --bg: #161814; --panel: #1d201b; --fg: #e4e6dd; --muted: #9aa092; --line: #343a31;
  --accent: #b5c96a; --van: #79b6d4; --new: #e0aa5a; --bp: #c999db; --open: #ef8a77; color-scheme: dark }
body { background: var(--bg); color: var(--fg); font-family: var(--f-body); font-size: 15px; line-height: 1.5;
  padding-left: max(16px, env(safe-area-inset-left, 0px)); padding-right: max(16px, env(safe-area-inset-right, 0px)); padding-block: 28px 64px; }
main { max-width: 1180px; margin: 0 auto; display: grid; gap: 28px; }
h1, h2, h3 { font-family: var(--f-head); text-wrap: balance; margin: 0; letter-spacing: .01em; }
h1 { font-size: 2rem; } h2 { font-size: 1.35rem; } h3 { font-size: 1rem; margin-top: 4px; }
p { margin: 0; max-width: 72ch; }
code { font-family: var(--f-mono); font-size: .82em; overflow-wrap: anywhere; }
.muted { color: var(--muted); }
.intro { display: grid; gap: 12px; }
.rules { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 14px; }
.rule { background: var(--panel); border: 1px solid var(--line); border-radius: 6px; padding: 14px 16px; display: grid; gap: 6px; min-width: 0; }
.rule h3 { font-size: .95rem; }
.eyebrow { font-family: var(--f-mono); font-size: .72rem; text-transform: uppercase; letter-spacing: .08em; color: var(--accent); }
nav.toc { display: flex; flex-wrap: wrap; gap: 6px 14px; font-size: .9rem; }
nav.toc a { color: var(--fg); text-decoration: none; border-bottom: 1px solid var(--line); }
nav.toc a:hover, nav.toc a:focus-visible { border-color: var(--accent); outline: none; }
.suit { border-top: 2px solid var(--fg); padding-top: 14px; display: grid; gap: 14px; }
.suit-head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 8px 12px; }
.sid { color: var(--muted); }
.facts { display: flex; flex-wrap: wrap; gap: 8px 28px; }
.facts div { display: grid; }
.k { font-family: var(--f-mono); font-size: .72rem; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); }
.v { font-variant-numeric: tabular-nums; }
.grid2 { display: grid; grid-template-columns: minmax(0, 1fr) 300px; gap: 18px; align-items: start; }
@media (max-width: 900px) { .grid2 { grid-template-columns: minmax(0, 1fr); } }
.side { display: grid; gap: 10px; min-width: 0; }
.tw { overflow-x: auto; min-width: 0; }
table { border-collapse: collapse; width: 100%; font-size: .86rem; }
th, td { text-align: left; padding: 6px 8px; border-bottom: 1px solid var(--line); vertical-align: top; }
thead th { font-family: var(--f-mono); font-size: .7rem; text-transform: uppercase; letter-spacing: .06em; color: var(--muted); font-weight: 500; }
tr.grp th { font-family: var(--f-head); font-size: .9rem; padding-top: 14px; color: var(--accent); border-bottom: 1px solid var(--fg); }
tr.skip td { color: var(--muted); font-style: italic; }
.tree { min-width: 760px; }
.num, .pos { font-variant-numeric: tabular-nums; white-space: nowrap; }
.src { margin-top: 2px; display: flex; flex-wrap: wrap; gap: 4px; align-items: center; }
.was { font-size: .76rem; color: var(--muted); }
.chip { display: inline-block; font-family: var(--f-mono); font-size: .66rem; text-transform: uppercase; letter-spacing: .05em;
  padding: 1px 6px; border-radius: 3px; border: 1px solid currentColor; white-space: nowrap; }
.chip.van { color: var(--van); } .chip.new { color: var(--new); } .chip.bp { color: var(--bp); } .chip.open { color: var(--open); }
.chip.cls { color: var(--accent); } .chip.uniq { color: var(--accent); }
.note { font-size: .88rem; border-left: 3px solid var(--accent); padding-left: 10px; max-width: 90ch; }
.drop { margin: 0; padding-left: 18px; font-size: .84rem; display: grid; gap: 2px; }
.decide { background: var(--panel); border: 1px solid var(--accent); border-radius: 6px; padding: 14px 16px; display: grid; gap: 8px; }
.decide ol { margin: 0; padding-left: 20px; display: grid; gap: 6px; }
</style>'''


def main():
    toc = ''.join(f'<a href="#{s}">{E(p["label"])}</a>' for s, p in P.items())
    secs = ''.join(suit_section(s, p) for s, p in P.items())
    page = CSS + f'''
<main>
  <header class="intro">
    <span class="eyebrow">Exoskeleton rework · built 2026-11-29, in testing</span>
    <h1>All ten exoskeletons, rebuilt like the Panzer</h1>
    <p>Each suit gets the Panzer's four columns: chest plates, outer shell and NBC, power and frame, belt and life support. The modules column stays as it is. Installed on 2026-11-29 and waiting for in-game testing.</p>
  </header>
  <div class="rules">
    <div class="rule"><span class="eyebrow">Protection</span><h3>Same material, same protection</h3>
      <p class="muted">A layer adds the same amount on every suit as on the Panzer. The game only accepts a percentage of the suit's own base, so each suit gets its own percentages. The base decides where a suit ends: a better suit underneath stays better.</p></div>
    <div class="rule"><span class="eyebrow">Generations</span><h3>Old heavy, modern standard, one prototype</h3>
      <p class="muted">Heavy exos are first-generation frames on Bulat-class suits: weaker protection, heavier plates, but crude strong servos (+125 kg). Panzer, Freedom, Monolith and Mercenary are second generation. «Штурм» is the third-generation prototype.</p></div>
    <div class="rule"><span class="eyebrow">Psy</span><h3>Three psy tiers on every exo</h3>
      <p class="muted">Psy screen I, Psy screen II and the psy damper (+10, +15, +20 psy) in the middle row of the belt and life-support column. Vanilla psy upgrades fill tiers II and III.</p></div>
    <div class="rule"><span class="eyebrow">Saves</span><h3>Vanilla upgrades reused by role</h3>
      <p class="muted">Each vanilla upgrade fills the role that matches what it is, so installed upgrades stay. A vanilla blueprint requirement can't be removed by a patch, so it stays for now. Flash drives get replaced by documents and schematics in a later iteration.</p></div>
  </div>
  <div class="decide">
    <span class="eyebrow">Decided</span>
    <ol>
      <li>Heavy exos: no protection bonus; they keep their big carry and heavier plates.</li>
      <li>Loners' exo keeps its lower bullet protection (physical 9.0 fully upgraded).</li>
      <li>Varta battle exo: new base just above the Loners' exo, ends below Panzer and Monolith.</li>
      <li>«Штурм» ПСЗ-21W: third-generation base, every cap, 40 kg, +125 kg carry, sprint built in, two unique modules, no blueprints.</li>
      <li>Three psy tiers on every exo, the Panzer included.</li>
    </ol>
  </div>
  <nav class="toc" aria-label="Suits">{toc}</nav>
  {secs}
</main>'''
    open(os.path.join(HERE, 'exo_others_plan.html'), 'w', encoding='utf-8').write(page)
    print('written', len(page))


if __name__ == '__main__':
    main()
