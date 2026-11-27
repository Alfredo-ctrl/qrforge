"""Tests run against QR codes made on the fly, no fixtures needed."""

import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from qrforge import describe, make_qr, make_wifi_qr, wifi_string  # noqa: E402


class TestQrforge(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()

    def out(self, name):
        return os.path.join(self.tmp, name)

    def test_make_png(self):
        info = make_qr("https://example.com", self.out("link.png"))
        self.assertEqual(info["format"], "png")
        self.assertEqual(info["width"], info["height"])
        self.assertGreater(info["size_bytes"], 500)
        self.assertNotIn("text", info)

    def test_make_svg(self):
        info = make_qr("https://example.com", self.out("link.svg"))
        self.assertEqual(info["format"], "svg")
        self.assertGreater(info["size_bytes"], 500)
        with open(self.out("link.svg"), encoding="utf-8") as f:
            self.assertIn("<svg", f.read(500))

    def test_levels(self):
        for level in ("L", "M", "Q", "H"):
            info = make_qr("hello", self.out(f"lvl-{level}.png"), level=level)
            self.assertEqual(info["format"], "png")

    def test_colors(self):
        info = make_qr("hello", self.out("red.png"), fg="red", bg="white")
        self.assertEqual(info["format"], "png")

    def test_empty_text_fails(self):
        with self.assertRaises(ValueError):
            make_qr("   ", self.out("bad.png"))

    def test_bad_level_fails(self):
        with self.assertRaises(ValueError):
            make_qr("hello", self.out("bad.png"), level="X")

    def test_bad_box_size_fails(self):
        with self.assertRaises(ValueError):
            make_qr("hello", self.out("bad.png"), box_size=0)

    def test_bad_extension_fails(self):
        with self.assertRaises(ValueError):
            make_qr("hello", self.out("bad.jpg"))

    def test_wifi_string(self):
        self.assertEqual(wifi_string("MiCasa", "<tu-contraseña>"),
                         "WIFI:T:WPA;S:MiCasa;P:<tu-contraseña>;H:false;;")
        self.assertEqual(wifi_string("Cafe", security="nopass"),
                         "WIFI:T:nopass;S:Cafe;H:false;;")
        self.assertEqual(wifi_string("Casa", "clave", hidden=True),
                         "WIFI:T:WPA;S:Casa;P:clave;H:true;;")

    def test_wifi_string_escapes(self):
        self.assertEqual(wifi_string("Mi;Casa", "a:b,c\\d"),
                         "WIFI:T:WPA;S:Mi\\;Casa;P:a\\:b\\,c\\\\d;H:false;;")

    def test_wifi_string_errors(self):
        with self.assertRaises(ValueError):
            wifi_string("")
        with self.assertRaises(ValueError):
            wifi_string("Casa")
        with self.assertRaises(ValueError):
            wifi_string("Casa", "clave", security="WPA2")

    def test_make_wifi_qr(self):
        info = make_wifi_qr("MiCasa", "<tu-contraseña>", self.out("wifi.png"))
        self.assertEqual(info["format"], "png")
        self.assertNotIn("text", info)

    def test_describe(self):
        make_qr("hello", self.out("d.png"))
        info = describe(self.out("d.png"))
        self.assertEqual(info["format"], "png")
        self.assertGreater(info["width"], 100)

    def test_describe_rejects_plain_svg(self):
        path = self.out("plain.svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write('<svg xmlns="http://www.w3.org/2000/svg"><circle cx="5" cy="5" r="5"/></svg>')
        with self.assertRaises(ValueError):
            describe(path)

    def test_describe_missing(self):
        with self.assertRaises(ValueError):
            describe(os.path.join(self.tmp, "nope.png"))

    def test_cli_make(self):
        env = dict(os.environ, PYTHONPATH=os.path.join(os.path.dirname(__file__), ".."))
        r = subprocess.run(
            [sys.executable, "-m", "qrforge.cli", "make", "https://example.com",
             "-o", self.out("cli.png")],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["format"], "png")

    def test_cli_wifi(self):
        env = dict(os.environ, PYTHONPATH=os.path.join(os.path.dirname(__file__), ".."))
        r = subprocess.run(
            [sys.executable, "-m", "qrforge.cli", "wifi", "--ssid", "MiCasa",
             "--password", "<tu-contraseña>", "-o", self.out("cli-wifi.png")],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["format"], "png")

    def test_cli_wifi_password_from_env(self):
        env = dict(os.environ, PYTHONPATH=os.path.join(os.path.dirname(__file__), ".."),
                   QRFORGE_WIFI_PASSWORD="<tu-contraseña>")
        r = subprocess.run(
            [sys.executable, "-m", "qrforge.cli", "wifi", "--ssid", "MiCasa",
             "-o", self.out("env-wifi.png")],
            capture_output=True, text=True, env=env,
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["format"], "png")

    def test_cli_describe(self):
        make_qr("hello", self.out("cd.png"))
        env = dict(os.environ, PYTHONPATH=os.path.join(os.path.dirname(__file__), ".."))
        r = subprocess.run([sys.executable, "-m", "qrforge.cli", "describe", "-i", self.out("cd.png")],
                           capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(json.loads(r.stdout)["format"], "png")

    def test_mcp_smoke(self):
        env = dict(os.environ, PYTHONPATH=os.path.join(os.path.dirname(__file__), ".."))
        proc = subprocess.Popen(
            [sys.executable, "-m", "qrforge.cli", "mcp"],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env,
        )
        try:
            reqs = [
                {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05"}},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
                {"jsonrpc": "2.0", "id": 3, "method": "tools/call",
                 "params": {"name": "make_qr", "arguments": {"text": "hi", "output": self.out("mcp.png")}}},
            ]
            for req in reqs:
                proc.stdin.write(json.dumps(req) + "\n")
            proc.stdin.flush()
            lines = [proc.stdout.readline() for _ in range(3)]
            init = json.loads(lines[0])
            self.assertEqual(init["result"]["serverInfo"]["name"], "qrforge")
            tools = json.loads(lines[1])["result"]["tools"]
            self.assertIn("make_wifi_qr", [t["name"] for t in tools])
            payload = json.loads(json.loads(lines[2])["result"]["content"][0]["text"])
            self.assertEqual(payload["format"], "png")
        finally:
            proc.stdin.close()
            proc.wait(timeout=10)


if __name__ == "__main__":
    unittest.main()
