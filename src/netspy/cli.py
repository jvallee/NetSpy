import argparse
import os
import sys

from netspy.bluetooth import BluetoothScanner
from netspy.identity import DeviceIdentityResolver
from netspy.wifi import WiFiScanner


ANSI = {
    "reset": "\033[0m",
    "cyan": "\033[36m",
    "green": "\033[32m",
    "yellow": "\033[33m",
}


def _use_color(color_mode: str) -> bool:
    if color_mode == "always":
        return True
    if color_mode == "never":
        return False
    return sys.stdout.isatty() and os.getenv("NO_COLOR") is None


def _style(text: str, color: str, enabled: bool) -> str:
    if not enabled:
        return text
    return f"{ANSI[color]}{text}{ANSI['reset']}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="netspy",
        description="Scan nearby WiFi and Bluetooth devices on macOS.",
    )
    parser.add_argument(
        "--mapping-file",
        default="device_identities.json",
        help="Path to device identity mapping JSON file.",
    )
    parser.add_argument(
        "--color",
        choices=["auto", "always", "never"],
        default="auto",
        help="Control ANSI color output.",
    )
    subparsers = parser.add_subparsers(dest="command")
    associate_parser = subparsers.add_parser(
        "associate",
        help="Associate a Bluetooth device name with a person.",
    )
    associate_parser.add_argument("--device", required=True, help="Bluetooth device name.")
    associate_parser.add_argument("--person", required=True, help="Person label.")
    subparsers.add_parser(
        "list",
        help="List discovered WiFi network names and Bluetooth device names.",
    )
    args = parser.parse_args(argv)
    color_enabled = _use_color(args.color)

    resolver = DeviceIdentityResolver(args.mapping_file)

    if args.command == "associate":
        resolver.associate_bluetooth(args.device, args.person)
        print(f"Associated Bluetooth device '{args.device}' with '{args.person}'")
        return 0

    wifi_networks = WiFiScanner().scan()
    bluetooth_devices = BluetoothScanner().scan()
    resolved_bluetooth = resolver.resolve_bluetooth(bluetooth_devices)

    if args.command == "list":
        print(_style("WiFi Network Names:", "cyan", color_enabled))
        for network in wifi_networks:
            print(f"- {network['ssid']}")
        print(_style("Bluetooth Device Names:", "cyan", color_enabled))
        for device in resolved_bluetooth:
            person = device["person"] if device["person"] else "(unknown)"
            person_color = "green" if device["person"] else "yellow"
            print(f"- {device['name']} -> {_style(person, person_color, color_enabled)}")
        return 0

    print(f"WiFi Networks: {len(wifi_networks)}")
    print(f"Bluetooth Devices: {len(resolved_bluetooth)}")
    for device in resolved_bluetooth:
        if device["person"]:
            print(f"- {device['name']} -> {device['person']}")

    return 0
