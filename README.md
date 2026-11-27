# qrforge

Make QR codes from text, URLs or Wi-Fi logins — PNG or SVG.

It makes QR codes with qrcode and Pillow.

## Install

```sh
pip install git+https://github.com/Alfredo-ctrl/qrforge.git
```

## Use it from the terminal

```sh
# a QR code for a link, PNG or SVG
qrforge make "https://example.com" -o link.png
qrforge make "https://example.com" -o link.svg --level H

# a QR code for a Wi-Fi network (scan it and you join)
qrforge wifi --ssid "MiCasa" --password "<tu-contraseña>" -o wifi.png
qrforge wifi --ssid "Cafe" --security nopass -o cafe.png

The password can also come from `QRFORGE_WIFI_PASSWORD` instead of `--password`, so it stays out of shell history.

# file info
qrforge describe -i link.png
```

Error correction: `L` (7%), `M` (15%), `Q` (25%), `H` (30%). Higher levels survive more damage but make denser codes. `--box-size` is pixels per module, `--border` is the quiet zone in modules.

## Use it from Python

```python
from qrforge import make_qr, make_wifi_qr, describe, wifi_string

make_qr("https://example.com", "link.png", level="H")
make_wifi_qr("MiCasa", "<tu-contraseña>", "wifi.png")
wifi_string("MiCasa", "<tu-contraseña>")  # 'WIFI:T:WPA;S:MiCasa;P:<tu-contraseña>;H:false;;'
describe("link.png")  # format, width, height, size
```

## MCP server

Any MCP client can use qrforge as tools:

```sh
qrforge mcp
```

It speaks MCP over stdio and exposes `make_qr`, `make_wifi_qr`, `describe_qr`. Example client config:

```json
{
  "mcpServers": {
    "qrforge": {"command": "qrforge", "args": ["mcp"]}
  }
}
```

## License

See [LICENSE](LICENSE).
