# Tuya NAS-RT01W6 Smart AC Controller — Home Assistant integration

A Home Assistant custom integration that exposes the **NEO NAS-RT01W6 "Smart AC
Controller"** (Tuya category `hwktwkq`) as a native **climate** entity with
**two-way state sync**.

Unlike integrations built on Tuya's *IR Control Hub* command API (which only
fire one-way IR and read a detached "AC remote status" shadow), this integration
talks directly to the controller's **device data points** (`infared_switch`,
`mode`, `target_temp`, `fan_level`) through the Tuya cloud thing-shadow API.
Writing those DPs is what the Tuya app itself does, so:

- The controller's **LCD updates** to match what you set in Home Assistant.
- Changes made from the **physical remote / Tuya app** flow back into HA.
- You get the real **current temperature and humidity** from the built-in sensors.

> Validated on a NEO **NAS-RT01W6** (main module `V1.3.1`, MCU `V1.0.15`)
> driving a York ducted AC. Other `hwktwkq` controllers that expose the same
> data points should work too.

## Features

- `climate` entity: power, **cool / heat / auto / dry / fan_only**, fan speeds
  (`auto / low / middle / high`), target temperature `16–30 °C`.
- Current temperature and current humidity.
- Cloud polling (interval configurable in the integration options, default 30 s).
- Credentials entered in the UI and stored by Home Assistant — **never in YAML**.

## Requirements

You need a (free) **Tuya IoT Platform** cloud project linked to the same account
your controller is paired with. This is the same setup other Tuya cloud
integrations require.

### 1. Create a Tuya IoT cloud project

1. Sign up / log in at <https://iot.tuya.com/>.
2. **Cloud → Development → Create Cloud Project.**
   - Pick the **Data Center** that matches your region (see the table below).
   - Industry/Development method can be left at defaults.
3. After creation, on the **Authorization** tab make sure these API products are
   subscribed/authorized (free):
   - **IoT Core**
   - **Authorization Token Management**
   - **Device Status Notification** (recommended)

### 2. Link your app account

1. Open the project → **Devices → Link App Account → Add App Account**.
2. Scan the QR code with the **Tuya Smart** / **Smart Life** app you use for the
   controller. Your devices should now appear under **Devices → All Devices**.

### 3. Collect the values you'll enter in Home Assistant

| Field | Where to find it |
|---|---|
| **Access ID / Client ID** | Cloud project → **Overview** |
| **Access Secret / Client Secret** | Cloud project → **Overview** |
| **Region** | The data center you chose (see table) |
| **Device ID** | **Devices → All Devices** → your "Smart AC Controller" → the **Device ID** (the `hwktwkq` controller, *not* the child "Air Conditioning" remote) |

#### Data center → region code

| Data center | Region code |
|---|---|
| Western America | `us` |
| Eastern America | `us-e` |
| Central Europe | `eu` |
| Western Europe | `eu-w` |
| China | `cn` |
| India | `in` |

## Installation

### Via HACS (recommended)

1. HACS → **⋮ → Custom repositories**.
2. Add `https://github.com/maaw/ha-tuya-nas-rt01w6-smart-ac-controller` with
   category **Integration**.
3. Install **Tuya NAS-RT01W6 Smart AC Controller**, then **restart Home Assistant**.

### Manual

Copy `custom_components/tuya_nas_rt01w6_ac/` into your Home Assistant
`config/custom_components/` directory and restart.

## Configuration

1. **Settings → Devices & Services → Add Integration**.
2. Search for **Tuya NAS-RT01W6 Smart AC Controller**.
3. Enter your **Access ID**, **Access Secret**, **Region**, and **Device ID**.
4. The integration validates the credentials by reading the device, then creates
   a `climate` entity.

To change the poll interval later: the integration's **Configure** button →
**Poll interval (seconds)**.

## How it works

```
Home Assistant climate entity
        │  write DPs (infared_switch / mode / target_temp / fan_level)
        ▼
POST /v2.0/cloud/thing/{device_id}/shadow/properties/issue
        │
        ▼
Controller MCU → updates LCD + emits IR to the AC
        ▲
        │  poll DPs (incl. temp_current, humidity_current)
GET  /v2.0/cloud/thing/{device_id}/shadow/properties
```

Mappings: `cold→cool`, `warm→heat`, `air→fan_only`, `dehumidify→dry`;
`infared_switch=false → off`; `temp_current` is reported ×10.

## Troubleshooting

- **"Could not authenticate or read the device"** — re-check the Access
  ID/Secret, the selected region (must match your data center), and that the
  Device ID is the `hwktwkq` controller. Also confirm IoT Core is authorized and
  the app account is linked.
- **Entity shows `unavailable` briefly after restart** — the first poll hasn't
  completed yet; it clears within the poll interval.
- **Commands don't reach the AC** — the controller still needs a working IR
  profile for your AC learned/configured in the Tuya app; this integration drives
  the controller, not the IR codes themselves.

## Disclaimer

Not affiliated with Tuya or NEO. Provided as-is under the MIT license.
