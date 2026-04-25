import subprocess
from typing import TypedDict


AIRPORT_CMD = [
    "/System/Library/PrivateFrameworks/Apple80211.framework/Versions/Current/Resources/airport",
    "-s",
]
CURRENT_NETWORK_CMD = ["/usr/sbin/networksetup", "-getairportnetwork", "en0"]
SYSTEM_PROFILER_WIFI_CMD = ["system_profiler", "SPAirPortDataType"]


class WiFiNetwork(TypedDict):
    ssid: str
    bssid: str
    rssi: int


class WiFiScanner:
    """Scanner for nearby WiFi networks on macOS."""

    def scan(self) -> list[WiFiNetwork]:
        output = subprocess.run(  # nosec B603
            AIRPORT_CMD,
            capture_output=True,
            text=True,
            check=False,
        ).stdout
        networks = self._parse_airport_output(output)
        if networks:
            return networks
        current = self._get_current_network()
        if current:
            return current
        return self._get_current_network_from_system_profiler()

    @staticmethod
    def _parse_airport_output(output: str) -> list[WiFiNetwork]:
        lines = [line for line in output.splitlines() if line.strip()]
        if len(lines) <= 1:
            return []

        networks: list[WiFiNetwork] = []
        for line in lines[1:]:
            parsed = WiFiScanner._parse_airport_row(line)
            if parsed is None:
                continue
            networks.append(parsed)

        return networks

    @staticmethod
    def _parse_airport_row(line: str) -> WiFiNetwork | None:
        parts = line.split()
        if len(parts) < 3:
            return None

        bssid_index = next(
            (i for i, part in enumerate(parts) if part.count(":") == 5),
            None,
        )
        if bssid_index is None or bssid_index == 0 or bssid_index + 1 >= len(parts):
            return None

        ssid = " ".join(parts[:bssid_index]).strip()
        if not ssid:
            return None

        bssid = parts[bssid_index]
        try:
            rssi = int(parts[bssid_index + 1])
        except ValueError:
            return None

        return {"ssid": ssid, "bssid": bssid, "rssi": rssi}

    @staticmethod
    def _get_current_network() -> list[WiFiNetwork]:
        output = subprocess.run(  # nosec B603
            CURRENT_NETWORK_CMD,
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip()
        prefix = "Current Wi-Fi Network:"
        if not output.startswith(prefix):
            return []
        ssid = output.split(":", maxsplit=1)[1].strip()
        if not ssid:
            return []
        return [{"ssid": ssid, "bssid": "current-network", "rssi": -1}]

    @staticmethod
    def _get_current_network_from_system_profiler() -> list[WiFiNetwork]:
        output = subprocess.run(  # nosec B603
            SYSTEM_PROFILER_WIFI_CMD,
            capture_output=True,
            text=True,
            check=False,
        ).stdout
        ssid = WiFiScanner._parse_system_profiler_current_ssid(output)
        if not ssid:
            return []
        return [{"ssid": ssid, "bssid": "current-network", "rssi": -1}]

    @staticmethod
    def _parse_system_profiler_current_ssid(output: str) -> str | None:
        in_current_section = False
        for raw_line in output.splitlines():
            line = raw_line.rstrip()
            stripped = line.strip()
            if stripped == "Current Network Information:":
                in_current_section = True
                continue
            if in_current_section and stripped.endswith(":"):
                candidate = stripped[:-1].strip()
                if candidate and not candidate.startswith("PHY Mode"):
                    return candidate
        return None
