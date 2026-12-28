import datetime as dt
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import contributions


class CalendarTests(unittest.TestCase):
    def setUp(self):
        self.today = dt.date(2028, 3, 1)
        self.days = [
            {"date": (self.today - dt.timedelta(days=30-i)).isoformat(),
             "contributionCount": i} for i in range(31)
        ]
        self.weeks = [{"contributionDays": self.days[i:i+7]} for i in range(0, 31, 7)]
        self.data = {"data": {"viewer": {"contributionsCollection": {
            "contributionCalendar": {"weeks": self.weeks}}}}}

    def test_leap_month(self):
        days = contributions.calendar(self.data, self.today)
        self.assertEqual(len(days), 30)
        self.assertEqual(days[0]["date"], "2028-02-01")
        self.assertEqual(days[-2]["date"], "2028-02-29")
        self.assertEqual([x["count"] for x in days[-3:]], [28, 29, 30])
        self.assertEqual(sum(x["count"] for x in days), 465)

    def test_missing_is_not_zero(self):
        self.weeks.pop()
        with self.assertRaises(KeyError):
            contributions.calendar(self.data, self.today)

    def test_bad_values(self):
        for value in ["<img src='x'>", -1, True, 2**31, None]:
            self.days[-1]["contributionCount"] = value
            with self.assertRaises(ValueError):
                contributions.calendar(self.data, self.today)

    def test_partial_response(self):
        self.data["errors"] = [{}]
        with self.assertRaises(ValueError):
            contributions.calendar(self.data, self.today)


class LinkTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        home = Path(temp.name)
        self.env = dict(os.environ, HOME=temp.name, XDG_STATE_HOME="", XDG_CONFIG_HOME="")
        name = json.loads(Path("manifest.json").read_text())["id"]
        self.link = home / ".config/omarchy/plugins" / name
        self.record = home / ".local/state" / (name + ".link.json")

    def command(self, action, success=True):
        result = subprocess.run([sys.executable, "link.py", action], env=self.env,
                                capture_output=True)
        self.assertEqual(result.returncode == 0, success, result.stderr)

    def test_install_remove(self):
        self.command("install")
        self.command("check")
        self.command("install", False)
        self.command("remove")
        self.assertFalse(os.path.lexists(self.link))
        self.assertFalse(self.record.exists())

    def test_replaced_link(self):
        self.command("install")
        dest = self.link.readlink()
        self.link.unlink()
        self.link.symlink_to(dest)
        self.command("remove", False)
        self.assertEqual(self.link.readlink(), dest)

    def test_missing_record(self):
        self.command("install")
        self.record.unlink()
        self.command("remove", False)
        self.assertTrue(self.link.is_symlink())

    def test_existing_file(self):
        self.link.parent.mkdir(parents=True)
        self.link.write_text("foreign")
        self.command("install", False)
        self.assertEqual(self.link.read_text(), "foreign")
        self.assertFalse(self.record.exists())


class PackageTests(unittest.TestCase):
    def test_manifest(self):
        manifest = json.loads(Path("manifest.json").read_text())
        widget = Path(manifest["entryPoints"]["barWidget"]).read_text()
        self.assertIn('moduleName: "' + manifest["id"] + '"', widget)
        self.assertTrue(manifest["barWidget"]["defaults"]["autoRefresh"])

    def test_translations(self):
        english = json.loads(Path("i18n/en.json").read_text())
        for path in Path("i18n").glob("*.json"):
            catalog = json.loads(path.read_text())
            self.assertEqual(catalog.keys(), english.keys())
            self.assertTrue(all(isinstance(text, str) and text.strip() for text in catalog.values()))

    def test_missing_login(self):
        with tempfile.TemporaryDirectory() as temp:
            fake = Path(temp) / "gh"
            fake.write_text("#!/bin/sh\necho 'private diagnostic' >&2\nexit 1\n")
            fake.chmod(0o700)
            result = subprocess.run([sys.executable, "-I", "contributions.py"],
                                    env={"PATH": temp, "HOME": temp},
                                    capture_output=True, check=True)
            self.assertEqual(json.loads(result.stdout), "auth")
            self.assertEqual(result.stderr, b"")
