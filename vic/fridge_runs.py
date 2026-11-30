"""Fridge run log from loads.json (data branch). Usage: git show origin/data:loads.json | python3 fridge_runs.py
House load L = solar A + alternator A - battery A (battery A: + = charging). Generator charging makes L meaningless,
so rows where the battery charges more than solar+alternator can give (A > sol + alt + 5) are flagged 'generator'.
Fridge A = L during the run - mean L of the off rows within 60 min before and after. Times shown in local (UTC-4).
"""
import json, sys, datetime as D

LOCAL = D.timedelta(hours=-4)
rows = json.load(sys.stdin)['rows']
for r in rows:
    r['L'] = (r.get('sol') or 0) + (r.get('alt') or 0) - (r['A'] or 0)
    r['gen'] = (r['A'] or 0) > (r.get('sol') or 0) + (r.get('alt') or 0) + 5
    r['f'] = r['on'].get('fridge')

runs, i = [], 0
while i < len(rows):
    if rows[i]['f'] == 1:
        j = i
        while j + 1 < len(rows) and rows[j + 1]['f'] == 1:
            j += 1
        prev = rows[i - 1] if i > 0 else None
        nxt = rows[j + 1] if j + 1 < len(rows) else None
        start = (prev['t'] + rows[i]['t']) / 2 if prev else rows[i]['t']
        end = (rows[j]['t'] + nxt['t']) / 2 if nxt else None
        runs.append((i, j, start, end, prev is not None))
        i = j + 1
    else:
        i += 1

def fmt(t):
    return (D.datetime.fromtimestamp(t, D.UTC) + LOCAL).strftime('%m-%d %H:%M')

print('| # | Start (local) | End (local) | Minutes | Fridge A (first → last) | Ah | Note |')
print('|---|---|---|---|---|---|---|')
for n, (i, j, start, end, seen_start) in enumerate(runs, 1):
    run = rows[i:j + 1]
    base = [r['L'] for r in rows if r['f'] == 0 and not r['gen']
            and (start - 3600 <= r['t'] < start or (end and end < r['t'] <= end + 3600))]
    note = []
    if not seen_start: note.append('start before recording')
    if end is None: note.append('still running')
    if any(r['gen'] for r in run): note.append('generator on: not measurable')
    if not base: note.append('no baseline')
    if note and ('generator on: not measurable' in note or not base):
        print(f"| {n} | {fmt(start)} | {fmt(end) if end else '—'} | {round(((end or run[-1]['t']) - start) / 60)} | — | — | {'; '.join(note)} |")
        continue
    b = sum(base) / len(base)
    amps = [r['L'] - b for r in run]
    # Ah: each row's fridge current holds from the midpoint before it to the midpoint after it
    ah = 0.0
    for k, r in enumerate(run):
        t0 = start if k == 0 else (run[k - 1]['t'] + r['t']) / 2
        t1 = (end or r['t']) if k == len(run) - 1 else (r['t'] + run[k + 1]['t']) / 2
        ah += amps[k] * (t1 - t0) / 3600
    mins = round(((end or run[-1]['t']) - start) / 60)
    print(f"| {n} | {fmt(start)} | {fmt(end) if end else '—'} | ~{mins} | {round(amps[0])} → {round(amps[-1])} | **{round(ah)}** | baseline {round(b)} A; ±10 min on times{'; ' + '; '.join(note) if note else ''} |")
