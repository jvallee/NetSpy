import json

from netspy.identity import DeviceIdentityResolver


def test_resolve_bluetooth_maps_device_name_to_person(tmp_path):
    mapping_file = tmp_path / "device_people.json"
    mapping_file.write_text(
        json.dumps({"bluetooth": {"iPhone4": "Alice"}}),
        encoding="utf-8",
    )
    resolver = DeviceIdentityResolver(mapping_file)

    devices = [
        {"name": "iPhone4", "address": "AA-BB", "connected": True},
        {"name": "Unknown Device", "address": "CC-DD", "connected": False},
    ]

    resolved = resolver.resolve_bluetooth(devices)

    assert resolved[0]["person"] == "Alice"
    assert resolved[1]["person"] is None
