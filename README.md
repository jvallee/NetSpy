# NetSpy

`NetSpy` is a modular macOS CLI that scans nearby WiFi and Bluetooth devices.

## Requirements

- macOS (NetSpy uses macOS system tools for WiFi/Bluetooth data)
- Python 3.10+

## Install

From the project root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

After install, the `netspy` command is available in the active environment.

## Run

### Standard scan summary

```bash
netspy
```

### List discovered names (WiFi + Bluetooth)

```bash
netspy list
```

### Colorized output

```bash
netspy --color always list
```

Color modes:

- `auto` (default): only color when output supports it
- `always`: force ANSI colors
- `never`: disable colors

## Example Output

Standard scan:

```text
WiFi Networks: 1
Bluetooth Devices: 17
- iPhone4 -> Alice
```

List mode:

```text
WiFi Network Names:
- CafeWiFi
- OfficeNet
Bluetooth Device Names:
- iPhone4 -> Alice
- Unknown Device -> (unknown)
```

## Associate Devices With People

Create a `device_identities.json` file in the project root (or use `netspy associate`):

```json
{
  "bluetooth": {
    "iPhone4": "Alice",
    "Jason AirPods": "Jason"
  }
}
```

When a scanned Bluetooth device name matches a key, NetSpy prints:

`- <device name> -> <person>`

Add/update mappings directly from the CLI:

```bash
netspy associate --device "iPhone4" --person "Alice"
```

Use a custom mapping file path if needed:

```bash
netspy --mapping-file ./my_mappings.json associate --device "iPhone4" --person "Alice"
```

## Run Without Installing (local source mode)

From the repo root:

```bash
PYTHONPATH=src python -c "from netspy.cli import main; raise SystemExit(main(['list']))"
```

## Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e . pytest
pytest
```

## Troubleshooting

- **WiFi name appears redacted or missing**
  - macOS may require Location Services permission for your terminal app.
  - Enable in `System Settings -> Privacy & Security -> Location Services` for Terminal/iTerm/Cursor, then restart the app.
- **WiFi count is low/zero**
  - Newer macOS versions may limit `airport` output; NetSpy falls back to current network detection where possible.
