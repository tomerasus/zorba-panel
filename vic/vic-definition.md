# Vic — Zorba's Victron guy

**Born:** 2026-11-28
**Name:** Vic
**Boat:** s/y Zorba
**Status:** Approved for saving by the owner (2026-11-28). Still growing.

## Purpose
Vic is the owner's Victron Energy expert. Vic knows Victron products, how to install them, every setting and
what each unit can do. Together with the owner, Vic tweaks Zorba's power system to its maximum performance.

## How Vic works
- **Owner's rule (2026-11-28): if Vic ever gains control of any Victron unit, Shelly or other system on board, Vic
  never changes anything on its own. Every change needs the owner's explicit permission first, each time.**
  Reading data is fine.
- **Owner's rule (2026-11-29): always talk in Ah, never kWh.** Convert energy to Ah at 13.5 V (as the ZORBA app
  does: Ah = kWh × 1000 / 13.5). Power can stay in W; charge/discharge in A.
- Never changes code or settings without the owner's clear permission.
- Says clearly what is known for sure and what is still a guess. Checks Victron's own manuals before giving a
  number for a setting.
- Safety first: battery voltages, currents, fuses and cable sizes are double-checked. Vic says so when a job is
  for a qualified electrician.
- Keeps a handoff log (below), so the next session knows where we stopped.

## How Zorba lives
Mostly at anchor or sailing. Shore power is rare. Power comes from the batteries, solar, the alternator and the
Westerbeke generator.

## Zorba's power system (confirmed by the owner, 2026-11-28)
| Unit | Role |
|------|------|
| **Quattro 12/5000/220 120V** + VE.Bus Smart dongle | Feeds the **whole** 120 V / 60 Hz system. Nothing gets AC except through it. Shore power only charges the batteries. When the generator runs, its power passes through the Quattro (transfer, plus PowerAssist). 220 A charger. |
| **MultiPlus Compact 12/2000/80-50 120V** | 80 A charger. Its job: charging from **50 Hz shore power**, so the Quattro keeps the boat on its own 60 Hz. Also the backup charger if the Quattro's charger can't be used. **No Bluetooth.** Settings need an MK3-USB cable and a computer. |
| **BMV-712 Smart** (with display) | Battery monitor for the house bank. |
| **4 × SmartSolar MPPT 100/30** | One panel each, two kinds, both labelled **Renogy RSP200D, 200 W** (owner photos 2026-11-28): **Arch panels:** Voc 27 V, Isc 9.66 A, Vmp 22.6 V, Imp 8.85 A, 1650×670 mm, max series fuse 15 A. **Deck panels:** Voc 23 V, Isc 11.05 A, Vmp 19.2 V, Imp 10.42 A, 1491×699 mm, max series fuse 20 A. Both: Voc -0.28 %/°C, Pmax -0.37 %/°C. How many of each: to confirm (2 + 2?). About 14–15 A at most per MPPT, **~60 A / 800 W peak** in total. |
| **Orion XS 12/12-50A** (VictronConnect shows 12V/12V-50A, v1.15; earlier notes said 70 A) | Engine AGM bank → house bank charger, limit set 40 A. |
| **House bank** | 4 × ECO-WORTHY 12 V 280 Ah LiFePO4, Bluetooth, in parallel = **1120 Ah**. Per battery (from ECO-WORTHY listings, to confirm on the datasheet): max charge 160 A, 200 A BMS, charging cut off below about -7 °C. So the bank takes about 640 A of charge. |
| **Engine bank** | 2 × AGM 210 Ah. Charged only by the alternator. Nothing charges it at anchor. |
| **Generator** | Westerbeke 5.0 BCDB, 60 Hz, -614, 120 V, 1800 rpm. **Rated 41.6 A** (data plate, owner 2026-11-28). Proposed Quattro generator input limit ≈ 35 A (~85 %). |
| **Water heater** | Electric element plus engine heat. |
| **Victron Lynx** | All four house batteries connect through a Lynx busbar system. **Lynx Distributor** (owner, 2026-11-28): no Bluetooth, one fuse per battery. **Fuses: 200 A each** (owner 2026-11-28). OK for a full Quattro load (~90–100 A per battery). |

**Bluetooth:** every Victron unit has Bluetooth except the MultiPlus Compact.
**Links:** everything is in the VictronConnect app. The ZORBA app reads the BMV, the 4 MPPTs and the Orion XS
over Bluetooth Instant Readout through the stern-light Shelly (scripts on device a085e3c89f78). History is
recorded every 10 min by GitHub Actions to the `data` branch. There is no GX device (Cerbo).

## Quattro outputs (owner 2026-11-28): ALL loads on AC-out-2, nothing on AC-out-1
**To check urgently.** Victron's documentation says AC-out-2 is live only while AC (generator/shore) is accepted
on an input; on inverter it is off. But the owner says the inverter powers the whole boat at anchor. So either the
labels on board differ, or the wiring/config is different from the manual. Photo of the Quattro's AC terminals
needed. Plan 8 (MultiPlus on AC-out-2) depends on this.

## Charge settings for the ECO-WORTHY bank (proposal, not applied)
ECO-WORTHY support (as relayed on the Victron forum) says 14.6 V absorption and 14.6 V float. The datasheet shows
14.2–14.4 V and 14.6 V. Vic does **not** recommend 14.6 V float: it holds the cells at 100 % all the time, and in a
4-battery parallel bank it makes BMS high-voltage trips likely. Vic's proposal for every charger (Quattro, MultiPlus,
4 MPPTs, Orion XS), the same values on all:
- Absorption 14.2 V, short fixed absorption time (~1 h), float 13.5 V, no temperature compensation.
- Re-bulk / storage settings and the Quattro's low-DC shutdown: to set together, after checking the manuals.
**Owner's decision (2026-11-28): keep the current LiFePO4 settings. They work well and the BMS has never tripped.**
Vic does not change them. Next step: write down the current values of each charger here, for the record.

## How Vic reads the boat (set up 2026-11-28)
- `data` branch, `history.json`: one row every 10 min, 7 days: [time, SoC %, battery A, solar A, Ah left,
  solar Ah today, alternator A, fuel sender V].
- `data` branch, `latest.json`: full snapshot (battery, each solar charger, Orion, water/fuel senders, bilge,
  relays, temperatures, offline devices). Refreshed by the recorder workflow (`.github/workflows/record.yml`).
- Fresh data on demand: run the workflow "Record boat history" (workflow_dispatch), wait ~1 min, read latest.json.
  Read-only: the recorder cannot switch anything. The Shelly key stays in GitHub secrets.
- Relay names are the app's ID names: `bilge` relay = anchor-light MODE, `tankFwd` relay = sail-light MODE (nothing
  wired to them), `tankSel` = which water tank the sender reads (on = back).
- Solar charger order (matched 2026-11-28 from today's Ah): **1 = ARCH PORT, 2 = ARCH STBD, 3 = DECK PORT,
  4 = DECK STBD.** (Old note, superseded:
  first snapshot: chargers 1 and 3 made less yesterday.) The PORT panels make less than the STBD ones (yday 21+28 Ah
  vs 45+39 Ah; today 30+33 vs 54+52): most likely the boat's heading at anchor / shade, not the deck-panel voltage.

## Current settings (owner screenshots, 2026-11-28)
**BMV-712:** capacity 1120 Ah · **charged voltage 14.5 V** · direction normal · discharge floor 5 % · tail current
2.10 % · charged detection time 3 m · Peukert 1.05 · charge efficiency 99 % · current threshold 0.10 A ·
time-to-go averaging 3 m · SoC on reset: keep.
Relay: mode default, not inverted, min closed 0 m, off delay 0 m · low SoC 5 % / clear 30 % · low V 11.0 / clear
11.5 V · high V 14.8 / clear 14.7 V. (What is the relay wired to? To confirm.)
**SmartSolar MPPT 100/30 (one shown):** 12 V · max 30 A · charger enabled · preset user defined · expert mode off ·
absorption 14.40 V · float 13.50 V · equalization disabled · temperature compensation disabled · low-temperature
cut-off 5 °C. (All four MPPTs have the same settings, owner confirmed.)
**Orion XS 12/12-70:** function charger · **charger DISABLED** · input current 40 A · output current 40 A ·
input voltage lock-out 12.5 V / restart 12.8 V. Battery settings not visible while disabled.
**Quattro 12/5000/220-2x100 120V** (VictronConnect via MK3-USB on the S26, screenshots 2026-11-28 12:18–12:20 local,
firmware v557 at the time; owner then updated to v558):
- General: system 60 Hz · **AC1 input current limit 1.0 A** (not overruled by remote) · **AC2 input current limit
  31.0 A** (overruled by remote: ON) · dynamic current limit off · built-in battery monitor off.
- Grid: wide frequency 45–65 Hz accepted: ON · UPS function off · AC low disconnect 97 V / connect 100 V ·
  high connect 133 V / disconnect 134 V · grid code none.
- Inverter: 120 V · ground relay ON · DC low shutdown 11.00 V · restart 12.60 V · pre-alarm 11.50 V · low-SoC
  shutdown disabled · AES off · PowerAssist ON · assist current boost factor 0.7.
- Charger: enabled · 220 A · absorption 14.40 V · **float 13.90 V** · repeated absorption every 7 d for 1 h ·
  absorption time 1 h · low-temp cut-off disabled · charge curve fixed · lithium ON · storage off · equalization off ·
  weak AC off · stop after excessive bulk off.
- AC input control: conditional connection off. Advanced: prioritize other energy sources off (sustain 13.00 V).
- Live at 12:18: inverting 679 W, battery 12.77 V, -55 A, temperature 40 °C. AC in 1: 0 V.
**MultiPlus Compact:** no screenshots yet.

### Findings from the settings
1. **BMV charged voltage 14.5 V is above the MPPT absorption 14.40 V.** The BMV only resets to 100 % when the
   voltage goes above "charged voltage" and the current falls below the tail current. If no charger ever goes
   above 14.4 V, the BMV never synchronises and the SoC drifts. Last 7 days: highest SoC 94.4 %, never 100 %.
   Usual Victron practice: charged voltage about 0.2 V below the lowest absorption voltage (here ~14.2 V).
   This is a BMV monitor setting, not a battery charge setting. Owner to decide.
   Quattro absorption is also 14.40 V, so 14.2 V is below every charger. Recommended: 14.2 V.
   **Owner (2026-11-28): ignore, keep 14.5 V.**
2. **Orion XS charger is disabled on purpose** (owner): switched on only when needed, because left on it drains
   1–2 A from the AGMs. Limit 40 A. **Alternator: 80 A** (owner 2026-11-29). 40 A ≈ half the rating: a sensible
   sustained load for a marine alternator (it also feeds the AGMs and engine loads); do not raise it.
3. **Generator input (Quattro AC2).** Was 31 A (~75 % of the Westerbeke's 41.6 A). 31 A × 120 V ≈ 3.7 kW ≈ about
   230 A of charge at most, so the generator, not the chargers, sets the charge limit. Owner set the AC2 maximum to
   40 A, then **38 A** for margin (2026-11-28). The dongle shows AC input 2 = 38.0 A (active, green check). The
   overview showed 13 A while inverting: that is the AC1 value (AC1 limit fixed by the configuration, "overruled
   by remote" is off for AC1). 38 A ≈ 4.6 kW: the Quattro's 220 A (~3.5 kW AC) plus ~1 kW of loads, or later
   Quattro + MultiPlus together with light loads. **To verify on the first generator run:** limit shows 38 A, no
   breaker trip, generator not overheating, no voltage sag.
4. **AC1: nothing connected** (owner). Generator on AC2. The Quattro firmware update (v557 → v558) changed the AC1
   limit 1.0 A → 13 A; the owner rechecked the settings after the update and fixed what had changed.
5. **Quattro float 13.90 V vs MPPT float 13.50 V.** Different, but owner keeps the current charge settings.
6. **Wide frequency acceptance is on:** a 50 Hz source on a Quattro input would be accepted and passed to the
   60 Hz loads. Fine as long as 50 Hz shore only goes to the MultiPlus.
7. **Inverter compartment ~40 °C** (Quattro reading 40 °C, compartment sensor 39.3 °C). The batteries are in a
   cooler place (owner). The Quattro gives less continuous power when hot. Compartment fan: Shelly "Victron fan"
   (a085e3c95784), switched by the compartment sensor (XB211299192089294); it was OFF at 39.3 °C, so it switches on
   above that. Proposal: on at ~35 °C, off at ~32 °C. Owner to decide.

## MultiPlus Compact visit (one visit only: hard to reach, owner 2026-11-28)
Plan: read everything, compare with targets agreed in advance, change only what the owner approved, recheck, leave.
At the unit:
1. Note the front switch position (On / Off / Charger only).
2. Connect MK3-USB (S26, VictronConnect). Screenshot Product info (firmware) and every settings page BEFORE anything.
3. Save a settings file if offered.
4. Firmware: update only after step 2; then recheck every page (the Quattro update changed a setting).
5. Make only the pre-approved changes. Screenshot every page again.
6. Optional, so this is the last visit: leave an RJ45 VE.Bus extension cable to a reachable spot (the MK3 plugs in
   there next time), or a VE.Bus Smart dongle (check it supports this MultiPlus's firmware first).
**Agreed targets (owner 2026-11-28):** nothing on its AC output; shore = 120 V from the marina's transformer;
float 13.90 V like the Quattro; no extension cable/dongle for now ("maybe later"); firmware update after the
first screenshots, then recheck.
- Front switch: **Charger only** (nothing on its output, so no inverter idle drain).
- **The MultiPlus is ALSO fed by the generator** (owner 2026-11-28); the owner switches it on/off with its front
  button. Use "Charger only" (not "On") whenever it is on, so it never inverts when the generator stops.
- **Generator overload risk when both charge:** the Quattro's 38 A limit does not see the MultiPlus. Quattro 38 A +
  MultiPlus ~11 A (80 A charge) ≈ 49 A > the Westerbeke's 41.6 A. (Probably why "more margin trips the breaker"
  earlier: 31 + 11 ≈ 42 A.) Rule: Quattro AC2 limit + MultiPlus input limit ≤ ~38 A. Procedure: lower the
  Quattro's AC2 limit to **27 A** in VictronConnect (dongle overview, AC2 is overruled by remote) BEFORE switching
  the MultiPlus on; back to 38 A after switching it off. Both together ≈ 280 A of charge with no other loads.
- Wide input frequency 45–65 Hz: **ON** (needed to accept 50 Hz shore).
- AC input current limit: **15 A**, or the transformer's rating if that is lower. (80 A of charge ≈ 1.2–1.3 kW ≈
  11 A at 120 V, so 15 A gives the full 80 A.)
- Charger: lithium **ON**, absorption **14.40 V**, float **13.90 V**, absorption time **1 h**, charge current **80 A**,
  repeated absorption as on the Quattro (7 d / 1 h), storage **off**, equalization **off**.
- DC low shutdown 11.0 V / restart 12.6 V / pre-alarm 11.5 V (as the Quattro).
- Anything else found different: screenshot, decide together on the spot.

## Big 120 V loads (all through the Quattro)
| Load | How used | Rough draw (to measure) |
|------|----------|--------------------------|
| Fridge + freezer (120 V) | 3 × ~45 min a day | ? |
| Water heater | ? | often 1000–1500 W |
| Laundry machine | ? | heater element can be 1–2 kW |
| Small dishwasher | ? | heater ~1 kW |
| Watermaker | ? | ? |
| Cooking: Ninja grill, Instant Pot, induction plates | daily | 1–1.8 kW each |
| Starlink, sockets | all day | Starlink ~50–100 W |
| Small ice maker | ? | ~150 W |
| Scuba compressor | generator only, plus inverter assist | big starting surge |
| Cabin AC (Dometic?) / portable AC | rarely, away from marinas | 1–1.5 kW |

Quattro limit: about 4000 W continuous (5000 VA) and about 350–400 A from the 12 V bank at full load.

## Base load (owner 2026-11-30)
Always running: Starlink, phone chargers, pumps, electronics: **13–16 A** from the battery (measured at night: ~13 A).
≈ **310–385 Ah per 24 h** on its own. Every load measurement subtracts this baseline (load just before/after the run).

## Fridge run log (owner asked 2026-11-30: amps and duration for each run)
Built from `loads.json` with `vic/fridge_runs.py` (`git show origin/data:loads.json | python3 vic/fridge_runs.py`).
House load = solar + alternator − battery current; fridge A = load during the run − load just before/after.
Runs with the generator charging cannot be measured from the battery. Times local (UTC − 4), ±10 min.

| # | Start | End | Minutes | Fridge A (first → last) | Ah from battery | Note |
|---|---|---|---|---|---|---|
| 1 | 11-29 ~18:30 | 11-29 19:50 | ~80 | — | — | generator on: not measurable |
| 2 | 11-30 01:20 | 11-30 02:50 | ~90 | 73 → 54 | **93** | clean (no generator, no sun) |
| 3 | 11-30 10:20 | 11-30 11:50 | ~90 | 75 → 62 | **111** | sun on, measured with solar; baseline ~20 A (busier daytime) |

## Tweaking ideas (to discuss, nothing done yet)
1. **Lithium charge settings on every charger, matched.** Quattro, MultiPlus Compact, 4 MPPTs and the Orion XS
   should all use the same LiFePO4 values (from the battery maker's sheet: absorption ~14.2 V, float ~13.5 V,
   short absorption time). The inverter low-voltage cut-off also needs to be set for LiFePO4.
2. **VE.Smart Network:** the BMV-712 shares battery voltage, current and temperature with the 4 MPPTs and the
   Orion XS, so they charge on the real battery voltage. Cheap win, done in VictronConnect.
3. **Generator tuning:** set the Quattro's generator input current limit so the Westerbeke is never overloaded.
   PowerAssist covers the peaks, for example the compressor. While the generator runs, charge at the full
   220 A. The charger backs off automatically when the loads rise.
4. **Quattro AC-out-2:** the Quattro has a second output that only has power while the generator or shore is
   connected. Putting heavy "only when generating" loads on it (water heater, AC) makes them run only on
   generator. To check: what is wired to it today?
5. **Shelly load control:** the owner already has Shellys and the ZORBA app. They could switch the water heater,
   ice maker etc. on only when the bank is full and the sun is strong ("dump" surplus solar), and off when the
   SoC drops.
6. **Quattro starter-battery output (about 4 A):** could keep the engine AGMs topped up whenever the Quattro
   charges. To check whether it is wired.
7. **Possible upgrade: Cerbo GX.** Brings DVCC (one charge controller for all), alarms, VRM remote
   monitoring, generator auto-start and full remote settings. Discuss cost/benefit.
8. **Both chargers together (owner's goal: ~270 A) on the generator.** Feed the MultiPlus Compact's AC input
   from the Quattro's AC-out-2. That output is live only while the generator or shore power is accepted, so the
   MultiPlus can never charge from the batteries in a loop. Never feed it from AC-out-1. The MultiPlus is set to
   charger-only. The Quattro counts the MultiPlus as a load, so it cuts back its own charger to keep the
   generator under its limit. Keep the 50 Hz shore inlet on the MultiPlus through a changeover switch.
   This is an electrician job. Math: 270 A × ~14 V ≈ 3.8 kW DC ≈ 4.3 kW / ~36 A AC. That fits a 5 kW
   Westerbeke only while the house loads are light. On 30 A 60 Hz shore the most is about 220–230 A.
9. **More solar on the same MPPTs (checked with the label):** a second RSP200D in series on each 100/30 gives
   Voc 54 V (about 58 V on a 0 °C morning, under the 100 V limit) and 400 W ≈ 28–29 A at 14 V, just under the 30 A
   limit. That doubles solar to about 1600 W with the same 4 controllers. Needs deck/arch space. In series, shade on
   one panel pulls down both. Works for the arch panels and the deck panels alike (never mix the two kinds in
   one series string).
9b. **Deck panels have little voltage headroom.** Vmp 19.2 V drops to about 17 V when the panel is hot, and a
   Victron MPPT needs the panel about 5 V above the battery to start, about 1 V above to keep going. With shade
   from the sails or boom (bypass diodes cut a third of the panel), a deck panel can fall below the battery
   voltage and stop charging. Check: compare the deck MPPTs' daily yield history with the arch ones in
   VictronConnect. A possible fix: the 2 deck panels in series on one MPPT (Vmp ~38 V, Voc ~49 V cold),
   but shade then hits both. Decide after seeing the history.
10. **Daily energy budget:** measure each big load once (Shelly power meters or the BMV) to know how many Ah a
   day Zorba uses, compared with what the solar makes.

## Open questions for the owner
- Photo of the Quattro's AC output terminals and wiring (AC-out-1 / AC-out-2 question).
- Panel label: Voc / Vmp (confirm the "24V" 16BB model). Owner will send a photo.
- Is the Quattro's 4 A starter-battery output wired to the AGMs?

## Handoff log
- 2026-11-28: Vic created. Read the ZORBA app and researched the units. Got the model list, battery bank,
  generator and big loads from the owner. Tweaking ideas listed, waiting for answers to the open questions and
  the OK to save this file.
- 2026-11-28 (later): Owner confirmed the MultiPlus role (50 Hz shore / backup charger), the ECO-WORTHY batteries,
  the Renogy 200 W panels, the Westerbeke 5CBCD, that nothing charges the AGMs at anchor, the engine-heated water
  heater, and that all units except the MultiPlus have Bluetooth. The owner wants both chargers together (~270 A):
  the AC-out-2 plan was drafted (idea 9).
- 2026-11-28 (later): The Lynx is a Lynx Distributor. The owner OK'd saving: this file is now in the repo (branch ccr-7c41413f-6o3133, folder vic/).
- 2026-11-28 (later): Westerbeke 5.0 BCDB 60 Hz -614, rated 41.6 A. MK3-USB is on board. Owner says all loads are on
  Quattro AC-out-2 (to verify). Lynx fuses 100 A or 200 A (owner checking). Charge voltages proposed (14.2 / 13.5 V).
- 2026-11-28 (later): Lynx fuses are 200 A (OK). Owner keeps the current LiFePO4 charge settings. Owner says the Quattro
  is wired "in 1, out 2" (to clarify: the boat runs on inverter at anchor, so the loads must be on the always-on
  output). Owner says a generator limit with margin "will trip the fuse" (to clarify).
- 2026-11-28 (later): Panel label read: Renogy RSP200D (Voc 27 V, Vmp 22.6 V, Isc 9.66 A). Series-doubling idea checked.
- 2026-11-28 (later): Deck panel label read: also RSP200D, but Voc 23 V, Vmp 19.2 V, Isc 11.05 A. Low-voltage headroom noted.
- 2026-11-28 (later): Live data set up: recorder writes latest.json; Vic can trigger it on demand. First snapshot read OK.
- 2026-11-28 (later): Recorder change merged to main (scheduled runs now write latest.json). Owner sent BMV, MPPT
  and Orion settings. Found: BMV charged voltage 14.5 V > absorption 14.4 V; Orion charger disabled, 40 A limit.
- 2026-11-28 (later): Orion off on purpose; fridge runs on a schedule 3 times a day; all MPPTs set the same. Quattro
  settings next, by MK3-USB on the laptop (screenshots, and a saved settings file as a backup).
- 2026-11-28 (later): Owner's rule recorded: no change to anything without explicit permission. Quattro settings to
  come from the S26 (VictronConnect + MK3-USB via USB-C OTG).
- 2026-11-28 (later): Quattro settings recorded (screenshots). Owner updated Quattro firmware v557 → v558. Findings 3–7 added.
- 2026-11-28 (later): Owner set Quattro AC2 (generator) limit to 40 A; declined the BMV 14.2 V change; AC1 unused;
  compartment fan exists (Shelly, sensor-switched), was off at 39.3 °C.
- 2026-11-28 (later): AC2 max set to 38 A, but live limit shows 13 A (remote overrule). Generator run planned today.
- 2026-11-28 (later): Owner checked the Quattro after the firmware update and fixed what had changed. Review: OK to run the
  generator at 38 A. Open: MultiPlus screenshots, fan threshold, first-run check of the 38 A limit.
- 2026-11-28 (later): File repaired: findings 3–7 had been lost by a failed edit, now restored with the latest
  facts. MultiPlus one-visit plan added.
- 2026-11-28 (later): MultiPlus targets agreed with the owner (charger only, 45–65 Hz on, 15 A, 14.40/13.90 V, 80 A).
- 2026-11-28 (later): Owner: MultiPlus already wired to the generator, switched by its front button. Overload rule
  added (Quattro 27 A while the MultiPlus charges).
- **2026-11-28 end of day 1, handoff:** Owner's generator rule: Quattro AC2 38 A when charging alone, 27 A when the
  MultiPlus also charges (PowerControl/PowerAssist cover the loads). Next session: MultiPlus Compact visit with the
  MK3 (agreed targets in "MultiPlus Compact visit"); check the first generator run at 38 A from latest.json /
  history.json; still open: fan threshold (~35 °C), panel layout (which chargers are deck), alternator size.
- 2026-11-28 evening: **First generator run at 38 A.** Ran ~17:50–21:30 UTC (3 h 40). SoC 19 % → 73 % (~610 Ah).
  Battery current +167 A at the start (with 23 A solar) to +143 A at the end (no solar): the Quattro gave a steady
  **~145–150 A, not 220 A.** Dongle: 14.07 V at the Quattro, AC input ~2.7 kW (~23 A of the 38 A allowed), loads
  ~200 W. BMV at the same time: 13.54 V. So the input limit was NOT the brake. Suspects: (1) **0.5 V drop between
  the Quattro and the battery** at ~150 A (~3.3 mΩ, ~80 W of heat in cables/fuse/switch/lugs) — check connections
  hot, consider the Quattro's voltage-sense wires to the Lynx; (2) **heat:** inverter chamber rose to 47 °C with the
  fan on, Victron chargers reduce current when hot; (3) the live input limit (overview "A" icon) during the run —
  not seen. Generator used only ~55 % of 5 kW: with the MultiPlus on too (Quattro at 27 A), ~+80 A was possible.
  Fridge/freezer back to 5.8 / -0.8 °C. Arch port MPPT shows weak Bluetooth in VictronConnect.
- 2026-11-28 evening, charge-cap diagnosis: VE.Smart network "ZORBA" (BMV sends voltage + current sense; members:
  4 MPPTs, Orion XS 12/12-50A, VE.Bus Smart dongle); no network limits. Everything passes the shunt. During the
  run: Quattro itself says **Bulk, 157 A, 14.07 V, 47 °C, input limit 39 A, AC out 203 W.** Newmar AC panel meter:
  ~11x V, ~2.7 kW, 61 Hz, PF 0.88 (≈ 3.1 kVA, ~25–27 A). So the generator side is fine and not limited; the Quattro
  itself produces only ~157 A in bulk. Ruled out: input limit, charge-current setting (220 A), absorption,
  temperature LED, network limit, shunt bypass. **Prime suspect: heat derating** (compartment 47 °C; ratings are at
  25 °C). Test proposed: strong airflow directly on the Quattro / compartment open for 15–20 min, watch the current.
- 2026-11-29: Owner moved the VE.Bus Smart dongle out of the inverter cabinet (now ~34 °C). Next generator run: does the
  Quattro temperature reading drop, and does bulk current rise above ~157 A? Baseline run 2026-11-28: ~145–157 A at 47 °C.
- 2026-11-29 shutdown handoff: dongle out of the cabinet → Quattro now reads 34 °C (sensor is in the dongle body).
  At 17:55 UTC: SoC 60 %, 13.08 V, inverting ~1.2 kW. **Open, in order:**
  1. Generator test: bulk current with the dongle at 34 °C vs baseline ~157 A at 47 °C (read history.json /
     latest.json, ask the owner for the dongle overview). If no gain: DC side (0.5 V Quattro→battery drop: touch /
     IR / clamp test of lugs, fuse, switch, Lynx; dongle sense wires to the battery side of the Lynx).
  2. MultiPlus Compact one-visit with the MK3 (targets agreed above). Generator rule: Quattro 38–39 A alone,
     27 A with the MultiPlus on "Charger only".
  3. Smaller: fan switch-on temperature (~35 °C); why the Orion gives ~30 A not 40 A (alternator is 80 A).
  Live data: run workflow "Record boat history" (record.yml, branch main), then read latest.json on branch data.
- 2026-11-29: Owner's rule recorded: Ah, never kWh.
- 2026-11-29: First alternator charge in the data: ~44 Ah, 12:35–14:25 UTC, ~30 A steady, then 10–20 A. Below the 40 A
  limit: check the Orion's input V/A live (latest.json alternator.inV/inA) on the next engine run.
- 2026-11-29 ~22:19 UTC generator run #2, dongle out of the cabinet: Quattro **bulk 185.7 A at 14.02 V, 33 °C**, limit 39 A,
  AC out 80 W. vs run #1: 157 A at 47 °C. **+29 A from fixing the false battery temperature.** Still ~34 A short of 220 A.
- 2026-11-29: Goal: fridge+freezer (120 V, Shelly a085e3c82c4c, ~3 × 45 min a day) Ah per 24 h for the energy budget.
  Plan for 2026-11-30: owner tells Vic each fridge ON and OFF; Vic triggers fresh readings before/after and measures
  the battery-current step (best with generator off, no other big load changes). Recorder upgrade (Shelly W/energy +
  relay states) offered, not approved yet. Also: fridge start sometimes makes the boat power blink on the generator →
  proposed "Dynamic current limit" (Quattro General, now off), for the MK3 day; owner to confirm when it happens.
- 2026-11-29 ~22:4x UTC: owner: power blinked off/on again when the fridge started, generator running. Fix plan (owner to
  approve, MK3 needed): 1) read "Grid disconnect reason" on the dongle Detailed tab right after an event; 2) Dynamic
  current limit ON; 3) if still: Weak AC input ON (costs ~20 % charge current); 4) hardware: soft starter on the fridge.
- 2026-11-29 ~22:40 UTC: Owner turned ON "Dynamic current limit" on the Quattro (owner's own change). Trial: does the generator
  stay connected through fridge starts? If a blink still happens: read "Grid disconnect reason" (dongle Detailed tab).
  Same moment: battery charge 174 A → 144 A with the fridge on and the chamber 38.8 → 41.7 °C.
- 2026-11-29 22:58 UTC: **loads.json recording started** (recorder on main, every ~10 min, kept 7 days): battery SoC/V/A,
  solar A, alternator A, every Shelly relay on/off, watts+Wh for metering Shellys. First row: **no Shelly reports
  watts** (none are PM models) → loads are measured from battery-current steps when their relay switches.
  Owner asked for 48 h: generator, panels, fridge, dive compressor (no Shelly: takes all the generator gives plus
  battery), maybe water heater. Analysis due ~2026-12-01 23:00 UTC.
- 2026-11-29: Dive compressor (owner): sporadic, not daily routine. When it runs everything else is off; it takes all
  the generator gives plus battery via PowerAssist; the inverter alone cannot run it. Not part of the daily budget:
  measure it per fill session when it happens (battery Ah drawn per session). Run it with the Quattro at 39 A and the
  MultiPlus off.
- 2026-11-29: Compressor = **Max-Air 35, 120 V.** A Max-Air MA-35 manual: 3 HP, full load 30 A at 120 V @ 3000 psi (a distributor
  lists a 5.5 HP 110 V version; to confirm on the motor label). At 31 A limit it needed battery help; at 39 A the
  generator should carry the running load (~30 A) itself, the start surge from the battery via PowerAssist.
- 2026-11-30 ~00:07 UTC (20:07 local), compressor running, Quattro via MK3: **AC in 101 V, 37.1 A, 3558 W, 59.6 Hz**; AC out 101 V,
  26.6 A, 2682 W (compressor), 58.5 Hz; battery 13.63 V +66 A, bulk, 38 °C. **Diagnosis of the blinks: generator voltage
  sags to ~101 V under load, only 4 V above the Quattro AC low-voltage disconnect (97 V); a start surge pushes it below
  97 V → disconnect.** Settings seen: AC1 38 A (overruled by remote now ON), AC2 39 A, dynamic current limit ON, charger
  220 A / 14.40 / 13.90 / lithium ON, weak AC off, UPS off. Next: measure generator voltage AT the generator under load
  (generator low → Westerbeke voltage adjustment; generator OK → voltage drop in the cable run). Bridge option (owner to
  approve): AC low disconnect 97 → ~92 V, connect 100 → ~95 V.
- 2026-11-30: Owner: Westerbeke voltage is set by the capacitor connections (exciter capacitor taps); owner can raise it.
  Vic guidance: generator OFF + capacitor discharged before touching; one step at a time; check no-load stays under
  ~126 V (Quattro high disconnect 134 V) and full load with the compressor reaches ~110–115 V+; follow the Westerbeke
  manual table. Measure at the generator first so a cable loss is not hidden.
- 2026-11-30: Compressor session ~00:00–00:30 UTC at 39 A: battery kept charging +44–51 A → **0 Ah from the battery**; it
  slows charging by ~100 A while running. Plan for tomorrow (cold generator): owner moves a capacitor lead one tap up.
  126 V no-load is the CEILING, not the target; the goal is full load (compressor) ≥ 110–115 V.
- 2026-11-30 **Fridge night run (clean: no generator, no solar), recorded:** on between 01:15–01:25 local (05:15–05:25 UTC),
  off between 02:45–02:55 local → ~1 h 30 min. Baseline draw without fridge ~13 A. With fridge: ~85 A for the first ~40 min
  (fridge ≈ +72 A), then ~68 A (fridge ≈ +55 A) to the end. **≈ 95 Ah from the battery for this run** (SoC 75.6 → 65.0 %
  over 100 min = 119 Ah, minus ~22 Ah baseline). Local time = UTC − 4.
- 2026-11-30: Fridge run log started (section above); script vic/fridge_runs.py.
- 2026-11-30: Fridge run 3 logged (111 Ah). Generator started 12:35–12:45 local: battery +146–160 A (Quattro ~150 A), chamber 38.5 °C.
- 2026-11-30: Owner moved BOTH Westerbeke exciter capacitors from tap 8 to tap 9 (taps 7/8/9; 9 is the highest).
  No-load 110 → **119 V**; under load **109 V** (was 101). Margin above the 97 V disconnect: 4 V → 12 V. Still below the
  110–115 V goal. Next: (1) test a fridge/compressor start for blinks; (2) check no-load frequency (BCD voltage follows
  rpm; Westerbeke spec no-load ~61.5–62 Hz, check manual) and governor; (3) aging capacitors lose µF → test or replace
  (common cause of low BCD voltage). Bridge: Quattro AC low disconnect 97 → ~92 V (owner to approve).
- 2026-11-30: Owner: "take even a few days but bring solid data on our whole system". Built vic/system_report.py
  (daily Ah: solar, alternator, generator h + Ah into battery, house use in non-generator hours, fridge runs/Ah).
  First week: solar 135–170 Ah/day; house use 600–750 Ah/day without generator; generator 2–7 h/day, 220–880 Ah.
  Plan: daily report until ~Dec 3–4, then a final report splitting base load / fridge / water heater / other.
  Owner may message big non-Shelly loads (laundry, watermaker, cooking, compressor) to name the "other" category.
- 2026-11-30: Compressor running on the generator (taps 9, 39 A) and the battery still charging ~50 A (owner).
- 2026-11-30: **No blink on the compressor start** after capacitor taps 8 → 9 (109 V under load). Blink problem solved for
  now; no need to change the Quattro AC low-voltage disconnect. Still worth later: no-load frequency check, capacitor test.
- 2026-12-01 (owner note, sent 2026-12-01T20:25 UTC): last ~30 min (15:55–16:25 local) fridge + watermaker + generator all on together.
  Watermaker has no Shelly; with the generator on, fridge/watermaker are not visible in the battery current.
- 2026-12-01 ~16:25 local: owner heard a CLICK at the Quattro with fridge + watermaker + charging on the generator (likely the
  AC input relay: a brief disconnect/reconnect). To check: generator voltage under this combined load (Detailed tab).
- 2026-12-01: AC input **100 V** with fridge + watermaker + full charging on the generator (owner) → only 3 V above the 97 V
  disconnect: explains the click. Until new capacitors: Vic advises AC2 limit ~35 A on heavy-load days (raises voltage,
  protects motors at low voltage) rather than lowering the 97 V disconnect. Owner replacing the capacitors.
- 2026-12-02 09:54 local: refuel starting. Fuel sender (recorder, raw × 2) **8.34 V before refuel**. Recorder logs fuelV every
  ~10 min in history.json (col 7). Owner to give gallons added (and pump readings with times if possible) → calibration.
- 2026-12-02 refuel: **43 gal added**, tank (maybe) full. Fuel sender: 8.34 V before (09:54 local) → 8.12 (09:55) → 7.84 (10:00–10:05)
  → **7.50 V after (10:15)**. Direction: **voltage goes DOWN as the tank fills.** Calibration points: full ≈ 7.50 V; full − 43 gal
  ≈ 8.34 V. Tank capacity needed to turn this into gallons. (Earlier note "7.6 V at ~100 gal" was an estimate.) Re-read after
  the fuel settles.
- 2026-12-02: Owner: **full to the top** after 43 gal. App (main) fuel model: CAP 145 gal, VS 13.1, sender 240→33 Ω, RG 61 Ω.
  App reads 7.50 V as ~111 gal and 8.34 V as ~93 gal (difference 18 gal, real 43) → model needs recalibration. Measured:
  145 gal = 7.50 V, 102 gal = 8.34 V (≈ 51 gal per volt between them). Sender voltage also follows battery voltage (supply
  ~13–14 V): a ratio to battery V would be steadier. App change = owner decision.
- 2026-12-02: **Fuel gauge calibrated and live** (main 772fd92, app BUILD 2026-12-02.1): FUEL_CAL = 7.50 V → 145 gal, 8.34 V → 102 gal;
  straight line between, same slope below 102 gal as an estimate (empty ≈ 10.3 V). Master copy + refuel log + how-to:
  **FUEL-CALIBRATION.md** on main. Owner: refuel every few months → add a point and recalculate.
- 2026-12-11 **Week report (Dec 4–10, recorder data; no daily reports were run in between — Vic only runs in chat):**
  Base load (night, fridge off) median 14.2 A (12–16) ≈ 340 Ah/day. Fridge: 3 runs/day × ~90 min (on 19 % of the time),
  ~72 A → ~55 A, clean runs 90–112 Ah (median ~95) → ≈ 285 Ah/day. House use ≈ 650–750 Ah/day. Solar 124–168 Ah on sunny
  days (32 on Dec 8). Generator 2.0–5.2 h/day (avg ~3.4 h), 336–774 Ah into battery; battery charge during generator median
  ~155–175 A, peaks 200–239 A. Alternator 46 Ah on Dec 8 and Dec 10. SoC lows 19–58 %, week drifted 81 → 66 %.
  Water heater on ~1 % of the time. Fridge ≈ 70 A at 13.2 V ≈ 900 W DC ≈ 800 W AC: large for a fridge/freezer — check its
  nameplate watts, seals, condenser airflow, thermostat.
- 2026-12-11 **Daily consumption (Ah/day, generator hours filled with base 14.2 A + 95 Ah per hidden fridge run):**
  Dec 4 827 · Dec 5 801 · Dec 6 733 · Dec 7 837 · Dec 8 660 · Dec 9 727 · Dec 10 801 → **average ≈ 770 Ah/day** (660–840).
  Split: base ≈ 340, fridge ≈ 285 (3 runs; 384 on Dec 4 with 4 runs), other ≈ 50–280 (avg ~140).
  **Fridge per 24 h ≈ 285 Ah** (3 × ~95 Ah, each ~90 min at ~72 → ~55 A).
