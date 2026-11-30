"""Zorba daily energy report (Ah) from the recorder files on the data branch.
Usage: python3 vic/system_report.py <history.json> <loads.json>
Days are local days (UTC - 4). All numbers in Ah at the battery, never kWh (owner's rule).
- Solar / alternator: integrated charger output.
- Generator: rows where the battery charges more than solar + alternator can give (A > sol + alt + 5).
  'Gen into battery' = battery Ah gained in those rows; loads met by the generator are not seen.
- House use (no generator): solar + alternator - battery current, integrated over non-generator rows.
- Fridge: runs from loads.json (see fridge_runs.py), per local day of the run start.
Each row's value holds until the next row, at most 15 min (longer gaps are not counted).
"""
import json, sys, datetime as D, collections

LOCAL = D.timedelta(hours=-4)
MAXDT = 900
hist = json.load(open(sys.argv[1]))['rows']   # [t, soc, battA, solarA, ahLeft, solarAhToday, altA, fuelV]
loads = json.load(open(sys.argv[2]))['rows']
day = lambda t: (D.datetime.fromtimestamp(t, D.UTC) + LOCAL).date()

R = collections.defaultdict(lambda: collections.defaultdict(float))
for i, x in enumerate(hist[:-1]):
    t, soc, A, sol, alt = x[0], x[1], x[2], x[3] or 0, x[6] or 0
    if A is None: continue
    dt = hist[i + 1][0] - t
    if dt > MAXDT: R[day(t)]['gap_h'] += dt / 3600; continue
    h = dt / 3600; d = R[day(t)]
    d['hours'] += h
    d['solar'] += sol * h; d['alt'] += alt * h
    if A > sol + alt + 5:
        d['gen_h'] += h; d['gen_in'] += A * h; d['gen_peakA'] = max(d['gen_peakA'], A)
    else:
        d['use'] += (sol + alt - A) * h; d['use_h'] += h
for x in hist:
    d = R[day(x[0])]
    if x[1] is not None:
        d.setdefault('soc_first', x[1]); d['soc_last'] = x[1]
        d['soc_min'] = min(d.get('soc_min', 999), x[1]); d['soc_max'] = max(d.get('soc_max', -1), x[1])

# fridge runs (same logic as fridge_runs.py), only from loads.json
for r in loads:
    r['L'] = (r.get('sol') or 0) + (r.get('alt') or 0) - (r['A'] or 0)
    r['gen'] = (r['A'] or 0) > (r.get('sol') or 0) + (r.get('alt') or 0) + 5
    r['f'] = r['on'].get('fridge')
i = 0
while i < len(loads):
    if loads[i]['f'] != 1: i += 1; continue
    j = i
    while j + 1 < len(loads) and loads[j + 1]['f'] == 1: j += 1
    if i == 0 or j + 1 >= len(loads): i = j + 1; continue          # start or end not seen
    start = (loads[i - 1]['t'] + loads[i]['t']) / 2; end = (loads[j]['t'] + loads[j + 1]['t']) / 2
    run = loads[i:j + 1]; d = R[day(start)]
    if any(r['gen'] for r in run):
        d['fridge_runs_gen'] += 1; i = j + 1; continue
    base = [r['L'] for r in loads if r['f'] == 0 and not r['gen'] and (start - 3600 <= r['t'] < start or end < r['t'] <= end + 3600)]
    if not base: i = j + 1; continue
    b = sum(base) / len(base); ah = 0
    for k, r in enumerate(run):
        t0 = start if k == 0 else (run[k - 1]['t'] + r['t']) / 2
        t1 = end if k == len(run) - 1 else (r['t'] + run[k + 1]['t']) / 2
        ah += (r['L'] - b) * (t1 - t0) / 3600
    d['fridge_runs'] += 1; d['fridge_ah'] += ah; d['fridge_min'] += (end - start) / 60
    i = j + 1

print('| Day | Hours recorded | SoC first→last (min–max) | Solar Ah | Alternator Ah | Generator h / Ah into battery | '
      'House use Ah (no-gen hours) | Fridge runs / Ah |')
print('|---|---|---|---|---|---|---|---|')
for k in sorted(R):
    d = R[k]
    if not d['hours']: continue
    soc = f"{d.get('soc_first', 0):.0f}→{d.get('soc_last', 0):.0f} ({d.get('soc_min', 0):.0f}–{d.get('soc_max', 0):.0f})"
    gen = f"{d['gen_h']:.1f} h / {d['gen_in']:.0f}" if d['gen_h'] else '—'
    use = f"{d['use']:.0f} ({d['use_h']:.1f} h)"
    fr = f"{int(d['fridge_runs'])} / {d['fridge_ah']:.0f}" if d['fridge_runs'] else '—'
    if d['fridge_runs_gen']: fr += f" (+{int(d['fridge_runs_gen'])} during gen)"
    print(f"| {k} | {d['hours']:.1f} | {soc} | {d['solar']:.0f} | {d['alt']:.0f} | {gen} | {use} | {fr} |")
