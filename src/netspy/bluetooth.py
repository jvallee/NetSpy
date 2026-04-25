import subprocess
from typing import TypedDict


BLUETOOTH_CMD = ["system_profiler", "SPBluetoothDataType"]


class BluetoothDevice(TypedDict):
    name: str
    address: str
    connected: bool


class BluetoothScanner:
    """Scanner for nearby or known Bluetooth devices on macOS."""

    def scan(self) -> list[BluetoothDevice]:
        output = subprocess.run(  # nosec B603
            BLUETOOTH_CMD,
            capture_output=True,
            text=True,
            check=False,
        ).stdout
        return self._parse_system_profiler_output(output)

    @staticmethod
    def _parse_system_profiler_output(output: str) -> list[BluetoothDevice]:
        devices: list[BluetoothDevice] = []
        current_name: str | None = None
        current_address = ""
        current_connected = False

        for raw_line in output.splitlines():
            line = raw_line.strip()
            if not line:
                continue

            if line.endswith(":") and "Devices" not in line and "Address" not in line and "Connected" not in line:
                if current_name and current_address:
                    devices.append(
                        {
                            "name": current_name,
                            "address": current_address,
                            "connected": current_connected,
                        }
                    )
                current_name = line[:-1]
                current_address = ""
                current_connected = False
                continue

            if line.startswith("Address:"):
                current_address = line.split(":", maxsplit=1)[1].strip()
                continue

            if line.startswith("Connected:"):
                value = line.split(":", maxsplit=1)[1].strip().lower()
                current_connected = value == "yes"

        if current_name and current_address:
            devices.append(
                {
                    "name": current_name,
                    "address": current_address,
                    "connected": current_connected,
                }
            )

        return devices
