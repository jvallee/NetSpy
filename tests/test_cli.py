from unittest.mock import patch

from netspy.cli import main


def test_cli_scans_and_prints_results(capsys):
    with (
        patch("netspy.cli.WiFiScanner.scan", return_value=[{"ssid": "CafeWiFi"}]),
        patch(
            "netspy.cli.BluetoothScanner.scan",
            return_value=[{"name": "Keyboard Pro", "address": "AA", "connected": True}],
        ),
        patch(
            "netspy.cli.DeviceIdentityResolver.resolve_bluetooth",
            return_value=[
                {
                    "name": "Keyboard Pro",
                    "address": "AA",
                    "connected": True,
                    "person": "Jason",
                }
            ],
        ),
    ):
        exit_code = main([])

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "WiFi Networks: 1" in captured.out
    assert "Bluetooth Devices: 1" in captured.out
    assert "- Keyboard Pro -> Jason" in captured.out


def test_cli_associate_creates_mapping_file(tmp_path, capsys):
    mapping_file = tmp_path / "device_identities.json"

    exit_code = main(
        [
            "--mapping-file",
            str(mapping_file),
            "associate",
            "--device",
            "iPhone4",
            "--person",
            "Alice",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "Associated Bluetooth device 'iPhone4' with 'Alice'" in captured.out
    assert mapping_file.exists()
    assert '"iPhone4": "Alice"' in mapping_file.read_text(encoding="utf-8")


def test_cli_associate_updates_existing_mapping(tmp_path):
    mapping_file = tmp_path / "device_identities.json"
    mapping_file.write_text(
        '{\n  "bluetooth": {\n    "Keyboard Pro": "Jason"\n  }\n}\n',
        encoding="utf-8",
    )

    exit_code = main(
        [
            "--mapping-file",
            str(mapping_file),
            "associate",
            "--device",
            "iPhone4",
            "--person",
            "Alice",
        ]
    )

    text = mapping_file.read_text(encoding="utf-8")
    assert exit_code == 0
    assert '"Keyboard Pro": "Jason"' in text
    assert '"iPhone4": "Alice"' in text


def test_cli_list_shows_wifi_and_bluetooth_names_with_unknown_aliases(capsys):
    with (
        patch(
            "netspy.cli.WiFiScanner.scan",
            return_value=[
                {"ssid": "CafeWiFi", "bssid": "aa:bb", "rssi": -55},
                {"ssid": "OfficeNet", "bssid": "cc:dd", "rssi": -61},
            ],
        ),
        patch(
            "netspy.cli.BluetoothScanner.scan",
            return_value=[
                {"name": "iPhone4", "address": "AA", "connected": True},
                {"name": "Unknown Device", "address": "BB", "connected": False},
            ],
        ),
        patch(
            "netspy.cli.DeviceIdentityResolver.resolve_bluetooth",
            return_value=[
                {"name": "iPhone4", "address": "AA", "connected": True, "person": "Alice"},
                {"name": "Unknown Device", "address": "BB", "connected": False, "person": None},
            ],
        ),
    ):
        exit_code = main(["list"])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "WiFi Network Names:" in captured.out
    assert "- CafeWiFi" in captured.out
    assert "- OfficeNet" in captured.out
    assert "Bluetooth Device Names:" in captured.out
    assert "- iPhone4 -> Alice" in captured.out
    assert "- Unknown Device -> (unknown)" in captured.out


def test_cli_list_supports_color_output(capsys):
    with (
        patch("netspy.cli.WiFiScanner.scan", return_value=[{"ssid": "CafeWiFi", "bssid": "aa:bb", "rssi": -55}]),
        patch(
            "netspy.cli.BluetoothScanner.scan",
            return_value=[{"name": "iPhone4", "address": "AA", "connected": True}],
        ),
        patch(
            "netspy.cli.DeviceIdentityResolver.resolve_bluetooth",
            return_value=[{"name": "iPhone4", "address": "AA", "connected": True, "person": "Alice"}],
        ),
    ):
        exit_code = main(["--color", "always", "list"])

    captured = capsys.readouterr()
    assert exit_code == 0
    assert "\x1b[" in captured.out
