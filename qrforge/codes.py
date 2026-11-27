"""Make QR codes: PNG or SVG, plain text, URL or Wi-Fi login."""

import os

import qrcode
from qrcode.constants import ERROR_CORRECT_H, ERROR_CORRECT_L, ERROR_CORRECT_M, ERROR_CORRECT_Q

_LEVELS = {"L": ERROR_CORRECT_L, "M": ERROR_CORRECT_M, "Q": ERROR_CORRECT_Q, "H": ERROR_CORRECT_H}


def _qr(text, level, box_size, border):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("text has to be a non-empty string")
    if level not in _LEVELS:
        raise ValueError("level has to be L, M, Q or H")
    if not isinstance(box_size, int) or isinstance(box_size, bool) or not 1 <= box_size <= 40:
        raise ValueError("box_size has to be a whole number between 1 and 40")
    if not isinstance(border, int) or isinstance(border, bool) or not 0 <= border <= 40:
        raise ValueError("border has to be a whole number between 0 and 40")
    qr = qrcode.QRCode(error_correction=_LEVELS[level], box_size=box_size, border=border)
    qr.add_data(text)
    qr.make(fit=True)
    return qr


def _escape_wifi(value):
    return (value.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
            .replace(":", "\\:").replace('"', '\\"'))


def wifi_string(ssid, password="", security="WPA", hidden=False):
    if not ssid:
        raise ValueError("wifi needs an 'ssid'")
    if security not in ("WPA", "WEP", "nopass"):
        raise ValueError("security has to be WPA, WEP or nopass")
    ssid = _escape_wifi(ssid)
    if security == "nopass":
        return f"WIFI:T:nopass;S:{ssid};H:{str(hidden).lower()};;"
    if not password:
        raise ValueError("wifi with WPA or WEP needs a password")
    return f"WIFI:T:{security};S:{ssid};P:{_escape_wifi(password)};H:{str(hidden).lower()};;"


def make_qr(text, output, level="M", box_size=10, border=4, fg="black", bg="white"):
    ext = os.path.splitext(output)[1].lower()
    if ext not in (".png", ".svg"):
        raise ValueError("output has to end in .png or .svg")
    qr = _qr(text, level, box_size, border)
    if ext == ".svg":
        from qrcode.image.svg import SvgImage

        img = qr.make_image(image_factory=SvgImage)
        img.save(output)
    else:
        img = qr.make_image(fill_color=fg, back_color=bg)
        img.save(output)
    info = describe(output)
    info["output"] = output
    return info


def make_wifi_qr(ssid, password, output, security="WPA", hidden=False, **kw):
    return make_qr(wifi_string(ssid, password, security, hidden), output, **kw)


def describe(path):
    if not os.path.isfile(path):
        raise ValueError(f"can't find '{path}'")
    ext = os.path.splitext(path)[1].lower()
    if ext == ".svg":
        with open(path, encoding="utf-8") as f:
            head = f.read(500)
        if "<svg" not in head or "<svg:rect" not in head:
            raise ValueError("that .svg doesn't look like a QR code (qrcode saves one rect per module)")
        return {"format": "svg", "size_bytes": os.path.getsize(path)}
    if ext == ".png":
        from PIL import Image

        with Image.open(path) as img:
            return {"format": "png", "width": img.width, "height": img.height,
                    "size_bytes": os.path.getsize(path)}
    raise ValueError("describe only reads .png and .svg files")
