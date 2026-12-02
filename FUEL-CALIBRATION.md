# Zorba fuel gauge calibration

Master copy of the fuel-sender calibration. The ZORBA app uses the same points in `index.html` (`FUEL_CAL`).
**Keep both the same.** Refuel every few months → add a point here and in `FUEL_CAL`.

## The setup
- Tank: **145 gal**.
- Sender: WEMA, 240 Ω empty … 33 Ω full (black wire = sensor), read by the Shelly Add-on on the fuel Shelly
  (192.168.1.162) through a 10k/10k divider: **sender volts = Add-on reading × 2**.
- **The voltage goes DOWN as the tank fills.**
- The recorder saves the sender volts every ~10 min: `history.json` on the `data` branch, last column (fuel V).
- The sender is fed from the boat's DC supply, so its reading moves a little with the battery voltage. Note the house
  battery voltage with every calibration point.

## Measured points (gallons in the tank ↔ sender volts)

| Date | Gallons | Sender V | House battery V | How |
|---|---|---|---|---|
| 2026-12-02 | **145** (full to the very top) | **7.50** | 13.34 | after +43 gal at the fuel dock |
| 2026-12-02 | **102** (145 − 43) | **8.34** | 13.33 | just before that refuel |

Between the points the app draws a straight line: about **51 gal per volt** (102–145 gal).
**Below 102 gal it is an estimate:** the same slope extended down puts empty at about 10.3 V (a 240 Ω sender should read
around 10.4 V empty, so the estimate is plausible, but it is not measured).

## Refuel log

| Date | Before (V) | Gallons added | After (V) | Full to top? | Notes |
|---|---|---|---|---|---|
| 2026-12-02 | 8.34 (09:54 local) | 43 | 7.50 (10:15 local) | yes | during: 8.12 V (09:55), 7.84 V (10:00–10:05) |

## How to calibrate at the next refuel
1. Before pumping: note the time (the recorder has the sender volts every ~10 min).
2. During the fill, if possible: note the pump's gallons with the time every ~10 gal → points in between.
3. Fill **to the very top** (then the end point is 145 gal), note total gallons added.
4. Wait ~15 min for the fuel to settle, then read the sender volts.
5. New points: full = 145 gal at the final volts; before = 145 − gallons added at the starting volts.
6. Add them to the table above and to `FUEL_CAL` in `index.html`; change `BUILD` in `index.html` so the phones update.
7. A fill from low in the tank gives the most valuable point (the low range is still an estimate).
