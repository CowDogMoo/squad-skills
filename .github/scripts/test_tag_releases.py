#!/usr/bin/env python3
"""Tests for tag_releases.py against throwaway repositories, never a real remote.

Run with:  python3 .github/scripts/test_tag_releases.py
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import tag_releases  # noqa: E402


def git(cwd: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", str(cwd), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        check=True, capture_output=True, text=True,
    ).stdout


def write_manifests(root: Path, version: str) -> None:
    for rel, name in zip(tag_releases.PLUGINS, ("squad-skills", "cowdogmoo-music")):
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"name": name, "version": version}))


class TagReleasesTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        tmp = Path(self._tmp.name)
        self.remote = tmp / "remote.git"
        subprocess.run(["git", "init", "-q", "--bare", str(self.remote)], check=True)
        self.work = tmp / "work"
        subprocess.run(["git", "init", "-q", str(self.work)], check=True)
        git(self.work, "remote", "add", "origin", str(self.remote))
        write_manifests(self.work, "1.2.3")
        self.commit("release 1.2.3")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def commit(self, msg: str) -> str:
        git(self.work, "add", "-A")
        git(self.work, "commit", "-q", "-m", msg)
        return git(self.work, "rev-parse", "HEAD").strip()

    def remote_tags(self) -> dict[str, str]:
        out = git(self.remote, "for-each-ref", "--format=%(refname:short) %(objectname)", "refs/tags")
        return dict(line.split() for line in out.splitlines())

    def run_tagger(self, dry_run: bool = False) -> list[str]:
        return tag_releases.tag_releases(self.work, "origin", "HEAD", dry_run)

    def test_creates_one_tag_per_plugin_once(self) -> None:
        sha = git(self.work, "rev-parse", "HEAD").strip()
        want = {"squad-skills--v1.2.3": sha, "cowdogmoo-music--v1.2.3": sha}
        self.assertEqual(sorted(self.run_tagger()), sorted(want))
        self.assertEqual(self.remote_tags(), want)
        self.assertEqual(self.run_tagger(), [])
        self.assertEqual(self.remote_tags(), want)

    def test_existing_tag_is_never_moved(self) -> None:
        old = git(self.work, "rev-parse", "HEAD").strip()
        self.run_tagger()
        (self.work / "note.txt").write_text("later commit")
        self.commit("later")
        self.assertEqual(self.run_tagger(), [])
        self.assertEqual(self.remote_tags()["squad-skills--v1.2.3"], old)

    def test_new_version_adds_tags_and_keeps_old_ones(self) -> None:
        old = git(self.work, "rev-parse", "HEAD").strip()
        self.run_tagger()
        write_manifests(self.work, "1.3.0")
        new = self.commit("release 1.3.0")
        self.assertEqual(len(self.run_tagger()), 2)
        tags = self.remote_tags()
        self.assertEqual(tags["squad-skills--v1.2.3"], old)
        self.assertEqual(tags["cowdogmoo-music--v1.3.0"], new)

    def test_only_missing_tag_is_created(self) -> None:
        git(self.work, "tag", "squad-skills--v1.2.3")
        git(self.work, "push", "origin", "refs/tags/squad-skills--v1.2.3")
        self.assertEqual(self.run_tagger(), ["cowdogmoo-music--v1.2.3"])

    def test_dry_run_changes_nothing(self) -> None:
        self.assertEqual(len(self.run_tagger(dry_run=True)), 2)
        self.assertEqual(self.remote_tags(), {})
        self.assertEqual(git(self.work, "tag").strip(), "")

    def test_bad_version_is_an_error(self) -> None:
        write_manifests(self.work, "not-a-version")
        self.commit("bad")
        with self.assertRaises(ValueError):
            self.run_tagger()
        self.assertEqual(self.remote_tags(), {})

    def test_real_manifests_name_the_two_plugins(self) -> None:
        repo = HERE.parents[1]
        tags = tag_releases.release_tags(repo, "HEAD")
        self.assertEqual([t.split("--v")[0] for t in tags], ["squad-skills", "cowdogmoo-music"])


if __name__ == "__main__":
    unittest.main()
