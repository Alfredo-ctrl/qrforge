"""qrforge command line. JSON in, JSON out."""

import argparse
import json
import os
import sys

from . import __version__, describe, make_qr, make_wifi_qr


def _exit_error(msg):
    print(json.dumps({"error": msg}), file=sys.stderr)
    raise SystemExit(1)


def _print_result(payload):
    print(json.dumps(payload))


def cmd_make(args):
    try:
        result = make_qr(args.text, args.output, args.level, args.box_size, args.border, args.fg, args.bg)
    except ValueError as e:
        _exit_error(str(e))
    _print_result(result)


def cmd_wifi(args):
    try:
        password = args.password or os.environ.get("QRFORGE_WIFI_PASSWORD", "")
        result = make_wifi_qr(args.ssid, password, args.output, args.security, args.hidden,
                              level=args.level, box_size=args.box_size, border=args.border)
    except ValueError as e:
        _exit_error(str(e))
    _print_result(result)


def cmd_describe(args):
    try:
        result = describe(args.input)
    except ValueError as e:
        _exit_error(str(e))
    _print_result(result)


def cmd_mcp(args):
    from .mcp_server import run

    run()


def main(argv=None):
    parser = argparse.ArgumentParser(prog="qrforge", description="Make QR codes from text, URLs or Wi-Fi logins.")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_make = sub.add_parser("make", help="Make a QR code from text or a URL.")
    p_make.add_argument("text", help="Text or URL to encode")
    p_make.add_argument("-o", "--output", required=True, help="Output .png or .svg path")
    p_make.add_argument("--level", default="M", help="Error correction: L, M, Q or H (default M)")
    p_make.add_argument("--box-size", type=int, default=10, help="Pixels per module (default 10)")
    p_make.add_argument("--border", type=int, default=4, help="Quiet zone in modules (default 4)")
    p_make.add_argument("--fg", default="black", help="Foreground color (PNG only, default black)")
    p_make.add_argument("--bg", default="white", help="Background color (PNG only, default white)")
    p_make.set_defaults(func=cmd_make)

    p_wifi = sub.add_parser("wifi", help="Make a QR code for a Wi-Fi network.")
    p_wifi.add_argument("--ssid", required=True, help="Network name")
    p_wifi.add_argument("--password", default="", help="Network password (or set QRFORGE_WIFI_PASSWORD; not needed for open networks)")
    p_wifi.add_argument("--security", default="WPA", help="WPA, WEP or nopass (default WPA)")
    p_wifi.add_argument("--hidden", action="store_true", help="Hidden network")
    p_wifi.add_argument("-o", "--output", required=True, help="Output .png or .svg path")
    p_wifi.add_argument("--level", default="M", help="Error correction: L, M, Q or H (default M)")
    p_wifi.add_argument("--box-size", type=int, default=10, help="Pixels per module (default 10)")
    p_wifi.add_argument("--border", type=int, default=4, help="Quiet zone in modules (default 4)")
    p_wifi.set_defaults(func=cmd_wifi)

    p_desc = sub.add_parser("describe", help="Print QR file info as JSON.")
    p_desc.add_argument("-i", "--input", required=True, help="Input .png or .svg path")
    p_desc.set_defaults(func=cmd_describe)

    p_mcp = sub.add_parser("mcp", help="Start the MCP server on stdio.")
    p_mcp.set_defaults(func=cmd_mcp)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
