from unittest.mock import MagicMock, patch

from netspy.wifi import WiFiScanner


def test_scan_parses_airport_output():
    scanner = WiFiScanner()
    airport_output = (
        "SSID BSSID             RSSI CHANNEL HT CC SECURITY (auth/unicast/group)\n"
        "CafeWiFi aa:bb:cc:dd:ee:01 -62  11      Y  US WPA2(PSK/AES/AES)\n"
        "HomeNet aa:bb:cc:dd:ee:02 -45  6       Y  US WPA3(SAE/AES/AES)\n"
    )

    with patch("netspy.wifi.subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(stdout=airport_output)

        networks = scanner.scan()

    assert len(networks) == 2
    assert networks[0]["ssid"] == "CafeWiFi"
    assert networks[0]["bssid"] == "aa:bb:cc:dd:ee:01"
    assert networks[0]["rssi"] == -62
    assert networks[1]["ssid"] == "HomeNet"


def test_scan_parses_airport_output_with_spaced_ssid():
    scanner = WiFiScanner()
    airport_output = (
        "SSID BSSID             RSSI CHANNEL HT CC SECURITY (auth/unicast/group)\n"
        "My Home WiFi aa:bb:cc:dd:ee:03 -51  149     Y  US WPA2(PSK/AES/AES)\n"
    )

    with patch("netspy.wifi.subprocess.run") as mock_run:
        mock_run.return_value = MagicMock(stdout=airport_output)

        networks = scanner.scan()

    assert len(networks) == 1
    assert networks[0]["ssid"] == "My Home WiFi"
    assert networks[0]["bssid"] == "aa:bb:cc:dd:ee:03"
    assert networks[0]["rssi"] == -51


def test_scan_falls_back_to_current_network_when_airport_returns_warning():
    scanner = WiFiScanner()
    airport_warning = (
        "WARNING: The airport command line tool is deprecated and will be removed in a future release.\n"
        "For diagnosing Wi-Fi related issues, use the Wireless Diagnostics app or wdutil command line tool.\n"
    )
    current_network_output = "Current Wi-Fi Network: OfficeNet\n"

    with patch("netspy.wifi.subprocess.run") as mock_run:
        mock_run.side_effect = [
            MagicMock(stdout=airport_warning),
            MagicMock(stdout=current_network_output),
        ]

        networks = scanner.scan()

    assert len(networks) == 1
    assert networks[0]["ssid"] == "OfficeNet"
    assert networks[0]["bssid"] == "current-network"
    assert networks[0]["rssi"] == -1


def test_scan_uses_system_profiler_when_networksetup_fails():
    scanner = WiFiScanner()
    airport_warning = (
        "WARNING: The airport command line tool is deprecated and will be removed in a future release.\n"
    )
    networksetup_failure = "AuthorizationCreate() failed: -60008\n"
    profiler_output = (
        "Current Network Information:\n"
        "    OfficeNet:\n"
        "        PHY Mode: 802.11ac\n"
    )

    with patch("netspy.wifi.subprocess.run") as mock_run:
        mock_run.side_effect = [
            MagicMock(stdout=airport_warning),
            MagicMock(stdout=networksetup_failure),
            MagicMock(stdout=profiler_output),
        ]

        networks = scanner.scan()

    assert len(networks) == 1
    assert networks[0]["ssid"] == "OfficeNet"
    assert networks[0]["bssid"] == "current-network"
    assert networks[0]["rssi"] == -1
