# qrforge

QR codes for AI agents. No GUI, no account, no vendor lock-in: a CLI, a Python API and an MCP server that any agent can drive — Muse, Antigravity, Codex, Claude Code, or a local model.

It makes QR codes from text, URLs or Wi-Fi logins, with qrcode and Pillow, so install the package and you are set.

## Install

```sh
pip install git+https://github.com/Alfredo-ctrl/qrforge.git
```

## Use it from the terminal

```sh
# a QR code for a link, PNG or SVG
qrforge make "https://github.com/Alfredo-ctrl/slideforge" -o link.png
qrforge make "https://example.com" -o link.svg --level H

# a QR code for a Wi-Fi network (scan it and you join)
qrforge wifi --ssid "MiCasa" --password "secreto123" -o wifi.png
qrforge wifi --ssid "Cafe" --security nopass -o cafe.png

# file info
qrforge describe -i link.png
```

Error correction: `L` (7%), `M` (15%), `Q` (25%), `H` (30%). Higher levels survive more damage but make denser codes. `--box-size` is pixels per module, `--border` is the quiet zone in modules.

## Use it from Python

```python
from qrforge import make_qr, make_wifi_qr, describe, wifi_string

make_qr("https://example.com", "link.png", level="H")
make_wifi_qr("MiCasa", "secreto123", "wifi.png")
wifi_string("MiCasa", "secreto123")  # 'WIFI:T:WPA;S:MiCasa;P:secreto123;H:false;;'
describe("link.png")  # format, width, height, size
```

## MCP server

```sh
qrforge mcp
```

Tools: `make_qr`, `make_wifi_qr`, `describe_qr`.
