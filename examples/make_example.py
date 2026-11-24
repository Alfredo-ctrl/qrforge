"""Make a couple of sample QR codes. Run from the project root: python examples/make_example.py"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from qrforge import make_qr, make_wifi_qr  # noqa: E402

here = os.path.dirname(__file__)
print(make_qr("https://github.com/Alfredo-ctrl/slideforge", os.path.join(here, "link.png")))
print(make_wifi_qr("MiCasa", "secreto123", os.path.join(here, "wifi.png")))
