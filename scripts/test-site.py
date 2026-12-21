#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
# MacGacha — https://github.com/deruta74/MacGacha — see LICENSE and NOTICE (additional term under GPL section 7(b)).
"""Offline tests for the site build, snapshot staging and workflow policy."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"


def run(script, *args, cwd):
    return subprocess.run([sys.executable, "-I", str(SCRIPTS / script), *map(str, args)],
                          cwd=cwd, capture_output=True, text=True)


class Repo:
    def __init__(self, path):
        self.path = Path(path)

    def snapshot(self, n, revision=None, signed=True, extra=""):
        d = self.path / "snapshots" / f"r{n}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "runtime-catalog.json").write_text(json.dumps({"revision": revision or n, "x": extra}))
        if signed:
            (d / "runtime-catalog.json.sig").write_bytes(b"sig%d" % n)


class SiteTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = Repo(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_channel_is_highest_signed_snapshot(self):
        self.repo.snapshot(1, signed=False)
        self.repo.snapshot(3)
        self.repo.snapshot(7)
        out = self.tmp / "_site"
        result = run("build-site.py", out, cwd=self.tmp)
        self.assertEqual(result.returncode, 0, result.stderr)
        v1 = out / "runtime-catalog" / "v1"
        self.assertEqual((v1 / "runtime-catalog.json").read_bytes(), (self.tmp / "snapshots/r7/runtime-catalog.json").read_bytes())
        self.assertEqual((v1 / "runtime-catalog.json.sig").read_bytes(), b"sig7")
        for n in (1, 3, 7):
            self.assertTrue((v1 / f"r{n}" / "runtime-catalog.json").is_file())
        self.assertFalse((v1 / "r1" / "runtime-catalog.json.sig").exists())
        self.assertEqual((out / "CNAME").read_text(), "macgacha.lo7ted.com\n")
        self.assertTrue((out / ".nojekyll").is_file())
        self.assertIn("https://github.com/MacGacha/runtime-catalog", (out / "index.html").read_text())

    def contract(self, n, value):
        path = self.tmp / "snapshots" / f"r{n}" / "runtime-catalog.json"
        path.write_text(json.dumps({"revision": n, "clientContract": value}))

    def test_v1_stays_at_its_last_revision_beside_v2(self):
        for n in (7, 8, 9, 10):
            self.repo.snapshot(n)
        for n in (9, 10):
            self.contract(n, "macgacha-runtime-v2")
        out = self.tmp / "_site"
        result = run("build-site.py", out, cwd=self.tmp)
        self.assertEqual(result.returncode, 0, result.stderr)
        base = out / "runtime-catalog"
        for channel, latest, has, lacks in [("v1", 8, 7, 9), ("v2", 10, 9, 8)]:
            self.assertEqual((base / channel / "runtime-catalog.json").read_bytes(),
                             (self.tmp / f"snapshots/r{latest}/runtime-catalog.json").read_bytes())
            self.assertEqual((base / channel / "runtime-catalog.json.sig").read_bytes(), b"sig%d" % latest)
            self.assertTrue((base / channel / f"r{has}").is_dir())
            self.assertFalse((base / channel / f"r{lacks}").exists())
        self.assertEqual(run("channel.py", self.tmp / "snapshots/r8/runtime-catalog.json", cwd=self.tmp).stdout, "v1\n")
        self.assertEqual(run("channel.py", self.tmp / "snapshots/r9/runtime-catalog.json", cwd=self.tmp).stdout, "v2\n")

    def test_v1_cannot_return_and_unknown_contracts_fail(self):
        for value in ("macgacha-runtime-v2", "macgacha-runtime-v3"):
            self.repo.snapshot(8)
            self.repo.snapshot(9)
            self.contract(8, value)
            self.assertNotEqual(run("build-site.py", self.tmp / "_site", cwd=self.tmp).returncode, 0, value)

    def test_highest_without_signature_fails(self):
        self.repo.snapshot(3)
        self.repo.snapshot(7, signed=False)
        self.assertNotEqual(run("build-site.py", self.tmp / "_site", cwd=self.tmp).returncode, 0)

    def test_snapshot_dir_must_match_revision(self):
        self.repo.snapshot(5, revision=4)
        self.assertNotEqual(run("build-site.py", self.tmp / "_site", cwd=self.tmp).returncode, 0)
        self.assertNotEqual(run("latest-snapshot.py", cwd=self.tmp).returncode, 0)

    def test_latest_snapshot_is_numeric_maximum(self):
        self.repo.snapshot(9)
        self.repo.snapshot(10)
        result = run("latest-snapshot.py", cwd=self.tmp)
        self.assertEqual((result.returncode, result.stdout), (0, "10\n"), result.stderr)

    def test_resume_identical_snapshot_is_noop(self):
        source = self.tmp / "runtime-catalog.json"
        source.write_text(json.dumps({"revision": 8, "x": "a"}))
        first = run("stage-snapshot.py", source, cwd=self.tmp)
        self.assertEqual((first.returncode, first.stdout), (0, "new\n"), first.stderr)
        self.assertEqual((self.tmp / "snapshots/r8/runtime-catalog.json").read_bytes(), source.read_bytes())
        second = run("stage-snapshot.py", source, cwd=self.tmp)
        self.assertEqual((second.returncode, second.stdout), (0, "existing\n"), second.stderr)

    def test_same_revision_different_bytes_rejected(self):
        self.repo.snapshot(8, extra="old")
        source = self.tmp / "runtime-catalog.json"
        source.write_text(json.dumps({"revision": 8, "x": "new"}))
        self.assertNotEqual(run("stage-snapshot.py", source, cwd=self.tmp).returncode, 0)
        self.assertIn("old", (self.tmp / "snapshots/r8/runtime-catalog.json").read_text())


class WorkflowPolicyTests(unittest.TestCase):
    def workflows(self):
        files = sorted((ROOT / ".github" / "workflows").glob("*.yml"))
        self.assertTrue(files)
        return files

    def test_workflow_actions_are_immutable(self):
        for path in self.workflows():
            for line in path.read_text().splitlines():
                if re.match(r"\s*(-\s+)?uses:", line):
                    self.assertRegex(line, r"uses: [\w.-]+/[\w./-]+@[0-9a-f]{40} # v\d", f"{path.name}: {line}")

    def test_publish_works_from_current_main(self):
        # Reruns and queued runs start from an older event commit. Publishing must use the current main,
        # so committed snapshots are seen before validation and signing.
        text = (ROOT / ".github" / "workflows" / "publish.yml").read_text()
        sync = text.find("git checkout -B main origin/main")
        self.assertGreater(sync, 0)
        self.assertLess(sync, text.find("latest-snapshot.py"))
        self.assertLess(text.find("git fetch"), sync)

    def test_secrets_are_step_scoped(self):
        lines = (ROOT / ".github" / "workflows" / "publish.yml").read_text().splitlines()
        for name in ("RUNTIME_CATALOG_ED_PRIVATE_KEY", "LEGACY_CHANNEL_TOKEN"):
            uses = [i for i, line in enumerate(lines) if f"secrets.{name}" in line]
            self.assertEqual(len(uses), 1, name)
            index = uses[0]
            indent = len(lines[index]) - len(lines[index].lstrip())
            parent = next(line for line in reversed(lines[:index]) if line.strip() and len(line) - len(line.lstrip()) < indent)
            self.assertEqual(parent.strip(), "env:", name)
            # Step keys sit at eight spaces in this workflow; job-level env would be at four.
            self.assertGreaterEqual(len(parent) - len(parent.lstrip()), 8, name)
        for path in self.workflows():
            if path.name != "publish.yml":
                self.assertNotIn("secrets.", path.read_text(), path.name)


if __name__ == "__main__":
    unittest.main()
