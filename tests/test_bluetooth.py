from unittest.mock import MagicMock, patch

from netspy.bluetooth import BluetoothScanner


def test_scan_parses_system_profiler_output():
    scanner = BluetoothScanner()
    profiler_output = (
        "Devices (Paired, Configured, etc.):\n"
        "    Keyboard Pro:\n"
        "        Address: AA-BB-CC-DD-EE-FF\n"
        "        Connected: Yes\n"
        "    Headphones Lite:\n"
        "        Address: 11-22-33-44-55-66\n"
        "        Connected: No\n"
    )

    with patch("netspy.bluetooth.subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(stdout=profiler_output)

        devices = scanner.scan()

    assert len(devices) == 2
    assert devices[0]["name"] == "Keyboard Pro"
    assert devices[0]["address"] == "AA-BB-CC-DD-EE-FF"
    assert devices[0]["connected"] is True
    assert devices[1]["connected"] is False
