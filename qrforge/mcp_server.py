"""MCP server over stdio. Hand-rolled JSON-RPC, no MCP SDK.

Tools: make_qr, make_wifi_qr, describe_qr.
"""

import json
import sys

from . import __version__, describe, make_qr, make_wifi_qr

TOOLS = [
    {
        "name": "make_qr",
        "description": "Make a QR code from text or a URL, saved as .png or .svg.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Text or URL to encode"},
                "output": {"type": "string", "description": "Output .png or .svg path"},
                "level": {"type": "string", "description": "Error correction: L, M, Q or H (default M)"},
                "box_size": {"type": "integer", "description": "Pixels per module (default 10)"},
                "border": {"type": "integer", "description": "Quiet zone in modules (default 4)"},
                "fg": {"type": "string", "description": "Foreground color, PNG only (default black)"},
                "bg": {"type": "string", "description": "Background color, PNG only (default white)"},
            },
            "required": ["text", "output"],
        },
    },
    {
        "name": "make_wifi_qr",
        "description": "Make a QR code that joins a Wi-Fi network when scanned.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "ssid": {"type": "string", "description": "Network name"},
                "password": {"type": "string", "description": "Network password, empty for open networks"},
                "security": {"type": "string", "description": "WPA, WEP or nopass (default WPA)"},
                "hidden": {"type": "boolean", "description": "Hidden network (default false)"},
                "output": {"type": "string", "description": "Output .png or .svg path"},
            },
            "required": ["ssid", "output"],
        },
    },
    {
        "name": "describe_qr",
        "description": "Get format and size of a QR code file.",
        "inputSchema": {
            "type": "object",
            "properties": {"input": {"type": "string", "description": "QR file path"}},
            "required": ["input"],
        },
    },
]


def _text_result(payload):
    return {"content": [{"type": "text", "text": json.dumps(payload)}]}


def _dispatch_tool(name, args):
    if name == "describe_qr":
        return _text_result(describe(args["input"]))
    if name == "make_qr":
        return _text_result(make_qr(args["text"], args["output"], args.get("level", "M"),
                             args.get("box_size", 10), args.get("border", 4),
                             args.get("fg", "black"), args.get("bg", "white")))
    if name == "make_wifi_qr":
        return _text_result(make_wifi_qr(args["ssid"], args.get("password", ""), args["output"],
                                  args.get("security", "WPA"), args.get("hidden", False)))
    raise ValueError(f"unknown tool '{name}'")


def run():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        method = req.get("method", "")
        req_id = req.get("id")
        if method in ("notifications/initialized", "notifications/cancelled"):
            continue
        if method == "initialize":
            result = {
                "protocolVersion": req.get("params", {}).get("protocolVersion", "2024-11-05"),
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "qrforge", "version": __version__},
            }
            resp = {"result": result}
        elif method == "ping":
            resp = {"result": {}}
        elif method == "tools/list":
            resp = {"result": {"tools": TOOLS}}
        elif method == "tools/call":
            try:
                resp = {"result": _dispatch_tool(req["params"]["name"], req["params"].get("arguments", {}))}
            except Exception as e:
                resp = {"result": {"content": [{"type": "text", "text": json.dumps({"error": str(e)})}], "isError": True}}
        else:
            resp = {"error": {"code": -32601, "message": f"method not found: {method}"}}
        if req_id is not None:
            print(json.dumps({"jsonrpc": "2.0", "id": req_id, **resp}), flush=True)
