"""Make a couple of sample QR codes. Run from the project root: python examples/make_example.py"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from qrforge import make_qr, make_wifi_qr  # noqa: E402

OUT = tempfile.mkdtemp(prefix="qrforge-example-")
print(make_qr("https://example.com", os.path.join(OUT, "link.png")))
print(make_wifi_qr("MiCasa", "<tu-contraseña>", os.path.join(OUT, "wifi.png")))
print("codes in", OUT)
