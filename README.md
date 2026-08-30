# dé Wallbox (GD portable EV charger) → Home Assistant

Local **Home Assistant** integration guide for the **dé GD portable EV charger** (Tuya-based, 3.7 kW, product_id `gxrtu5vljdthtd3g`) — including live metrics (voltage/current/power/energy/temperature) that even the official Tuya integration doesn't expose.

## Why

The dé charger works with the Tuya/Smart Life app, but:

- the **official Tuya integration** detects it without creating **any entity** (category `dj`, no EV charger mapping)
- live data (V, A, kW, session kWh, internal temperature) exists on the device but stays unreachable

The solution is **local** control with [**tuya-local**](https://github.com/make-all/tuya-local), which natively supports this model (`dewall_evcharger` config), plus a few template sensors to decode the metrics.

## Quickstart

```bash
pip install tinytuya
python3 -m tinytuya wizard   # enter your Tuya cloud project credentials → devices.json
```

Then in Home Assistant:

1. Install **Tuya Local** from HACS → restart
2. Settings → Devices & services → add **Tuya Local** → enter Device ID, IP and Local Key from `devices.json`, protocol `3.5` → pick **dé EV Charger**
3. Copy [`wallbox_helpers.yaml`](wallbox_helpers.yaml) into `configuration.yaml` for live metrics (V / A / kW / kWh / °C)
4. Optional: paste [`dashboard_example.yaml`](dashboard_example.yaml) into a dashboard view

Details and troubleshooting below 👇

## What you get

| Entity | Type | Notes |
|---|---|---|
| Charger status | sensor | sleep / idle / plugged_in / charging / waiting / paused / fault / charged |
| Start / Stop charging | button | |
| Charge current | number | slider 6–16 A (steps 6/8/10/13/16) |
| Maximum current | number | |
| Plug-in action | select | Prompt / Charge / Idle |
| NFC, "unearthed" | switch | |
| Reset / Restart / Refresh | button | |
| **Voltage, Current, Power** | sensor (template) | live, from DP 102 |
| **Session energy, Temperature** | sensor (template) | live, from DP 102 |

## Installation

### 1. Get the local key with tinytuya

You need a developer account on [platform.tuya.com](https://platform.tuya.com):

1. **Cloud** → open (or create) a project with a European datacenter
2. In the project: **Devices → Link App Account** → scan the QR code with the Tuya/Smart Life app used to register the charger
3. Check under **Service API** that **IoT Core** is active (if expired, request the free trial extension)
4. On your PC:

```bash
pip install tinytuya
python3 -m tinytuya wizard
```

Enter the Access ID (Client ID) as "API Key", the Access Secret as "API Secret", region `eu` and the charger's device id. The wizard creates `devices.json` with the **local key**, IP and protocol version (3.5 for this model).

⚠️ `devices.json` contains the local key: **never commit it**.

### 2. Install tuya-local

HACS → search **Tuya Local** (make-all) → Download → restart HA.

### 3. Add the device

Settings → Devices & services → **+ Add integration** → **Tuya Local**:

- Device ID, IP and Local Key from `devices.json`
- Protocol: the one detected by the wizard (3.5)
- Device type: **dé EV Charger**

💡 Pin the charger's IP with a DHCP reservation on your router (the MAC address is in `devices.json`).

### 4. Live metrics sensors

Copy the contents of [`wallbox_helpers.yaml`](wallbox_helpers.yaml) into `configuration.yaml` (or include it with `template: !include`), then *Developer tools → YAML → Reload template entities*.

They decode DP 102 (JSON), exposed as the `metrics` attribute of `sensor.ev_charger_status`:

```json
{"L1":[2170,78,17],"t":490,"p":17,"d":43970,"e":18}
```

- `L1` = `[voltage ×10 V, current ×10 A, power ×10 kW]`
- `t` = internal temperature ×10 °C
- `e` = session energy ×10 kWh

### 5. Dashboard (optional)

[`dashboard_example.yaml`](dashboard_example.yaml) contains a ready-made section with metrics, current slider and buttons. Adjust entity names to yours.

## Data Point (DP) map

Full reverse engineering documentation: [`docs/dp_map.md`](docs/dp_map.md) — including unmapped DPs (e.g. 189) if you want to contribute.

## Troubleshooting

Errors we actually hit while setting this up:

| Error / symptom | Cause | Fix |
|---|---|---|
| tinytuya wizard: `Code 28841002: IoT Core service subscription has expired` | The free IoT Core trial in your cloud project expired | Cloud → project → **Service API** → IoT Core → request the free trial extension (approval can take a few hours) |
| tinytuya wizard finds no devices | App account not linked to the project | Project → **Devices → Link App Account** → scan QR with the Tuya/Smart Life app |
| Official Tuya integration shows the charger with **no entities** | Expected: category `dj` has no EV charger mapping | Use tuya-local (this guide) — both integrations can coexist |
| tuya-local can't connect | Wrong local key (watch out for special chars like `> ' }`) or charger offline | Re-copy the key exactly; make sure the charger is powered and on Wi-Fi |
| tuya-local stops working after a while | The charger got a new IP | Set a DHCP reservation on your router |
| Template sensors "unavailable" | The `metrics` attribute name differs | Check *Developer tools → States → sensor.ev_charger_status* and adjust the templates |

## Notes

- Tested on firmware **1.9.7** (Tuya protocol 3.5), single-phase 3.7 kW portable model with Type B RCD
- Local control coexists with the Tuya app and the official cloud integration
- The wall-mount sibling (product_id `witok7vhhjohtr02`) is supported by the same tuya-local config

## Credits

- [make-all/tuya-local](https://github.com/make-all/tuya-local) for the integration and the `dewall_evcharger` config (issues [#4314](https://github.com/make-all/tuya-local/issues/4314), [#3710](https://github.com/make-all/tuya-local/issues/3710))
- [tinytuya](https://github.com/jasonacox/tinytuya) for local key retrieval and DP debugging

## License

[MIT](LICENSE.md)
