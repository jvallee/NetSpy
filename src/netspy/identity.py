import json
from pathlib import Path
from typing import TypedDict

from netspy.bluetooth import BluetoothDevice


class ResolvedBluetoothDevice(BluetoothDevice):
    person: str | None


class DeviceIdentityResolver:
    """Resolve scanned devices to known people via a JSON mapping file."""

    def __init__(self, mapping_path: str | Path = "device_identities.json") -> None:
        self.mapping_path = Path(mapping_path)

    def resolve_bluetooth(self, devices: list[BluetoothDevice]) -> list[ResolvedBluetoothDevice]:
        mapping = self._load_mapping().get("bluetooth", {})
        resolved: list[ResolvedBluetoothDevice] = []
        for device in devices:
            person = mapping.get(device["name"])
            resolved.append(
                {
                    "name": device["name"],
                    "address": device["address"],
                    "connected": device["connected"],
                    "person": person,
                }
            )
        return resolved

    def associate_bluetooth(self, device_name: str, person_name: str) -> None:
        mapping = self._load_mapping()
        bluetooth_mapping = mapping.get("bluetooth", {})
        if not isinstance(bluetooth_mapping, dict):
            bluetooth_mapping = {}
        bluetooth_mapping[device_name] = person_name
        mapping["bluetooth"] = bluetooth_mapping
        self.mapping_path.write_text(
            json.dumps(mapping, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )

    def _load_mapping(self) -> dict:
        if not self.mapping_path.exists():
            return {}
        try:
            return json.loads(self.mapping_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
