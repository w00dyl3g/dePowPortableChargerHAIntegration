# Data Point (DP) map — dé GD portable charger

Reverse engineering of the Tuya protocol of the dé 3.7 kW portable charger
(product_id `gxrtu5vljdthtd3g`, firmware 1.9.7, protocol 3.5).

Example dump (during an 8 A charging session):

```json
{
  "dps": {
    "101": 300,
    "102": "{\"L1\":[2170,78,17],\"L2\":[0,0,0],\"L3\":[0,0,0],\"t\":490,\"p\":17,\"d\":43970,\"e\":18}",
    "106": "{\"r\":\"Type B, AC 30mA + DC 6mA\",\"fv\":\"1.9.7\",\"cp\":\"6.0\",\"t\":\"30\",\"e\":\"211\"}",
    "107": "[6, 8, 10, 13, 16]",
    "109": "WORKING",
    "150": 8,
    "151": "{\"m\":0,\"dt\":0,\"ss\":\"00:00\",\"se\":\"08:00\"}",
    "152": 16,
    "155": false,
    "156": false,
    "157": 1,
    "188": false,
    "189": 98
  }
}
```

## Documented DPs

| DP | Type | Function | Notes |
|---|---|---|---|
| 101 | int | Operating state (raw) | e.g. 300 while charging |
| 102 | json | **Live metrics** | see below |
| 103 | string | Self-test | diagnostic report |
| 104 | string | Alarms | |
| 105 | string | History | |
| 106 | json | Charger info | `r` = RCD type, `fv` = firmware, `cp` = CP version |
| 107 | string | Current steps | `"[6, 8, 10, 13, 16]"` (A) |
| 109 | string | **Status** | `SLEEP` `IDLE` `IDLEINS` (plugged) `WORKING` (charging) `WAIT` `ERRORPAUSE` `PAUSE` `STOP` (charged) |
| 140 | bool | Charge/Stop | `true` = start |
| 141 | bool | Reset alarm | |
| 142 | bool | Restart device | |
| 150 | int | **Set current** | A (e.g. 8) |
| 151 | json | Schedule | `{"m":0,"dt":0,"ss":"00:00","se":"08:00"}` — mode, start/end times |
| 152 | int | Maximum current | A (e.g. 16) |
| 153 | string | Language config | |
| 154 | int | Plug-in action | 0 = Prompt, 1 = Charge, 2 = Idle |
| 155 | bool | NFC switch | |
| 156 | bool | Unearthed mode | |
| 157 | int | Product variant | 1 = NFC not available |
| 188 | bool | Refresh | forces status update |

## DP 102 — metrics (JSON)

```json
{"L1":[2170,78,17], "L2":[0,0,0], "L3":[0,0,0], "t":490, "p":17, "d":43970, "e":18}
```

| Key | Meaning | Scale |
|---|---|---|
| `L1[0]` | Phase 1 voltage | ×10 V (2170 = 217.0 V) |
| `L1[1]` | Phase 1 current | ×10 A (78 = 7.8 A) |
| `L1[2]` | Power | ×10 kW (17 = 1.7 kW) |
| `L2`, `L3` | Phases 2 and 3 | always 0 on single-phase |
| `t` | Internal temperature | ×10 °C (490 = 49.0 °C) |
| `e` | Session energy | ×10 kWh (18 = 1.8 kWh) |
| `p` | power (duplicate?) | to be verified |
| `d` | session duration (?) | to be verified — observed value (43970) doesn't add up as seconds |

## DPs to investigate (contributions welcome)

- **189** — int, observed 98 while charging. Hypothesis: % or internal counter
- **p** and **d** in the 102 JSON — exact meaning to be confirmed
- **151** — schedule modes (`m`, `dt`) not yet decoded

## How to contribute

With [tinytuya](https://github.com/jasonacox/tinytuya):

```python
import tinytuya, json
d = tinytuya.Device('DEVICE_ID', 'IP', 'LOCAL_KEY', version=3.5)
print(json.dumps(d.status(), indent=2))
```

or use `scripts/dump_dps.py` from this repo. If you figure out what a DP means,
open an issue or a PR.
