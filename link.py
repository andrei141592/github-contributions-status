"""Manage a development symlink only. Never delete sources or bar settings."""
import hashlib
import json
import os
from pathlib import Path
import sys
import uuid

source = Path(__file__).resolve().parent
name = json.loads((source / "manifest.json").read_text())["id"]
config = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
state = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
link = config / "omarchy/plugins" / name
record = state / (name + ".link.json")


def identity():
    info = link.lstat()
    return dict(path=str(link), dev=info.st_dev, inode=info.st_ino,
                ctime=info.st_ctime_ns, sha256=hashlib.sha256(os.readlink(bytes(link))).hexdigest())


def check():
    if record.is_symlink() or not record.is_file() or not link.is_symlink():
        sys.exit("Missing receipt or unexpected file. Inspect manually.")
    saved = json.loads(record.read_text())
    if not saved.get("installation") or saved.get("link") != identity() or link.readlink() != source:
        sys.exit("Link changed. Inspect manually.")


if sys.argv[1:] == ["install"]:
    if os.path.lexists(link) or os.path.lexists(record):
        sys.exit(f"Inspect existing {link} and {record} before installing.")
    link.parent.mkdir(parents=True, exist_ok=True)
    state.mkdir(parents=True, exist_ok=True)
    with record.open("x") as receipt:
        link.symlink_to(source)
        json.dump(dict(installation=str(uuid.uuid4()), link=identity()), receipt)
elif sys.argv[1:] == ["remove"]:
    check()
    link.unlink()
    record.unlink()
elif sys.argv[1:] == ["check"]:
    check()
else:
    sys.exit("Usage: python3 link.py install|check|remove")
