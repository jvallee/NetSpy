# NetSpy

`NetSpy` is a modular macOS CLI that scans nearby WiFi and Bluetooth devices.

## Associate Devices With People

Create a `device_identities.json` file in the project root:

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

You can also add/update mappings directly from the CLI:

```bash
netspy associate --device "iPhone4" --person "Alice"
```

List currently discovered network and device names:

```bash
netspy list
```

Enable colorful terminal output:

```bash
netspy --color always list
```

## Development

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e . pytest
pytest
```
