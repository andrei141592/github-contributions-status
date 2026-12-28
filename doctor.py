"""Report local prerequisites without contacting GitHub or printing credentials."""
import json
import shutil
import subprocess
import sys

required = {tool: bool(shutil.which(tool)) for tool in ("omarchy", "quickshell", "gh", "timeout")}
required["python>=3.10"] = sys.version_info >= (3, 10)
try:
    required["github.com login"] = required["gh"] and subprocess.run(
        ["gh", "auth", "token", "--hostname", "github.com"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5
    ).returncode == 0
except (OSError, subprocess.TimeoutExpired):
    required["github.com login"] = False

print(json.dumps({"required": required, "optional": {"git for updates": bool(shutil.which("git"))}},
                 indent=2))
sys.exit(0 if all(required.values()) else 1)
