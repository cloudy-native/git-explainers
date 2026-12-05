"""Shared helpers for the demo repositories: fixed identity, fixed clock, no user config, captured output."""
import os
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE_ENV = dict(os.environ, GIT_AUTHOR_NAME="Ada", GIT_AUTHOR_EMAIL="ada@example.com", GIT_COMMITTER_NAME="Ada",
                GIT_COMMITTER_EMAIL="ada@example.com", GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_SYSTEM="/dev/null",
                GIT_CONFIG_NOSYSTEM="1", TZ="UTC", LC_ALL="C", GIT_PAGER="cat", PAGER="cat", NO_COLOR="1",
                GIT_ADVICE="0")


class Repo:
    def __init__(self, name, fresh=True, init=True, init_args=()):
        self.path = ROOT / "build" / name
        if fresh:
            shutil.rmtree(self.path, ignore_errors=True)
            self.path.mkdir(parents=True)
        self.clock = 1767603600  # 2026-01-05 09:00:00 UTC, one minute per commit
        if init:
            self.git("init", "-q", "-b", "main", *init_args)
            self.git("config", "advice.detachedHead", "false")

    def tick(self, minutes=1):
        self.clock += 60 * minutes
        return f"{self.clock} +0000"

    def git(self, *a, inp=None, ok=False, date=None, cwd=None):
        d = date or f"{self.clock} +0000"
        env = dict(BASE_ENV, GIT_AUTHOR_DATE=d, GIT_COMMITTER_DATE=d)
        r = subprocess.run(["git", *a], cwd=cwd or self.path, env=env, input=inp, capture_output=True, text=True)
        if r.returncode and not ok:
            raise SystemExit(f"git {' '.join(a)} failed: {r.stderr}")
        return (r.stdout + (r.stderr if ok else "")).rstrip("\n")

    def write(self, rel, text):
        p = self.path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def commit(self, msg, *paths):
        self.tick()
        self.git("add", *(paths or ["-A"]))
        return self.git("commit", "-q", "-m", msg)


def hexrow(b, n=None):
    return " ".join(f"{x:02x}" for x in (b if n is None else b[:n]))
