"""Unit tests for the Fabric-to-Zeus exporter."""
import importlib.util
import json
import os
import tempfile
import unittest
import zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SPEC = importlib.util.spec_from_file_location("fabric_to_zeus", os.path.join(ROOT, "tools", "fabric-to-zeus.py"))
converter = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(converter)


class ConverterTests(unittest.TestCase):
    def make_jar(self, root, entries):
        path = os.path.join(root, "sample.jar")
        with zipfile.ZipFile(path, "w") as jar:
            jar.writestr("fabric.mod.json", json.dumps({
                "id": "sample_mod", "name": "Sample Mod", "version": "2.0",
                "authors": ["Tester"], "entrypoints": {"client": ["sample.Client"]},
                "mixins": ["sample.mixins.json"]
            }))
            for name, data in entries.items():
                jar.writestr(name, data)
        return path

    def test_package_and_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            jar = self.make_jar(tmp, {"assets/sample/lang/en_us.json": '{"hello":"world"}',
                                      "sample/Client.class": b"dummy"})
            package, report = converter.build_package(jar, os.path.join(tmp, "out"))
            with zipfile.ZipFile(package) as z:
                self.assertEqual(json.loads(z.read("metadata.json"))["main"], "main.lua")
                self.assertIn("assets/sample/lang/en_us.json", z.namelist())
                self.assertIn("conversion-report.json", z.namelist())
            self.assertTrue(report["manual_port_required"])
            self.assertEqual(report["assets_copied"], 1)

    def test_path_traversal_is_skipped(self):
        with tempfile.TemporaryDirectory() as tmp:
            jar = self.make_jar(tmp, {"assets/../../escape.txt": "no"})
            package, _ = converter.build_package(jar, os.path.join(tmp, "out"))
            with zipfile.ZipFile(package) as z:
                self.assertNotIn("assets/../../escape.txt", z.namelist())

    def test_missing_metadata_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            jar = os.path.join(tmp, "bad.jar")
            with zipfile.ZipFile(jar, "w") as z:
                z.writestr("readme.txt", "not a mod")
            with self.assertRaises(ValueError):
                converter.build_package(jar, os.path.join(tmp, "out"))

    def test_safe_id(self):
        self.assertEqual(converter.safe_id("My Mod!"), "my-mod")


if __name__ == "__main__":
    unittest.main()
