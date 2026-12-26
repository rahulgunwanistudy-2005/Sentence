"""Deploy a checked-out commit from an allowlisted export and smoke-test it."""

import argparse
import io
import json
import os
import re
import subprocess
import tarfile
import tempfile
import time
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from scripts.probes import USER_AGENT, sse

RELEASE_FILES = (
    "Dockerfile",
    ".dockerignore",
    "pyproject.toml",
    "uv.lock",
    "signalkept",
    "eval/results.json",
    "eval/MISSES.md",
    "frontend/index.html",
    "frontend/package.json",
    "frontend/package-lock.json",
    "frontend/tsconfig.json",
    "frontend/vite.config.ts",
    "frontend/src",
)

SMOKE_ATTEMPTS = 60
SMOKE_INTERVAL = 10


def export(destination: Path) -> str:
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    archive = subprocess.check_output(["git", "archive", commit, "--", *RELEASE_FILES])
    with tarfile.open(fileobj=io.BytesIO(archive)) as files:
        for entry in files.getmembers():
            if not entry.isfile() and not entry.isdir():
                raise SystemExit("Unexpected entry in release archive.")
            if any(part.startswith(".env") for part in Path(entry.name).parts):
                raise SystemExit("Environment files cannot be in a release archive.")
        files.extractall(destination, filter="data")
    (destination / "signalkept" / "_release_commit.txt").write_text(commit + "\n")
    return commit


def fetch(url: str) -> Request:
    return Request(url, headers={"User-Agent": USER_AGENT})


def ready(url: str) -> dict[str, str]:
    with urlopen(fetch(f"{url}/readyz"), timeout=8) as response:
        return json.load(response)


def smoke(url: str, commit: str) -> dict[str, object]:
    last_error: Exception | None = None
    # The CLI upload returns before the build finishes, so poll for up to ten minutes.
    for _ in range(SMOKE_ATTEMPTS):
        try:
            result = ready(url)
            if result.get("status") != "ready" or result.get("commit") != commit:
                raise ValueError("Live commit does not match the release.")
            with urlopen(fetch(url), timeout=8) as response:
                if b"<title>SignalKept" not in response.read(128_000):
                    raise ValueError("Frontend did not load.")
            return {**sse(url), "commit": commit, "frontend": "ready"}
        except (OSError, ValueError, SystemExit) as error:
            last_error = RuntimeError(type(error).__name__)
            time.sleep(SMOKE_INTERVAL)
    raise RuntimeError("Release smoke check failed.") from last_error


def deploy(destination: Path, commit: str) -> None:
    token = os.getenv("DEPLOYXA_TOKEN")
    project = os.getenv("DEPLOYXA_PROJECT_ID")
    url = os.getenv("DEPLOYXA_URL", "").rstrip("/")
    parsed = urlsplit(url)
    if (
        not token
        or not project
        or parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username
    ):
        raise SystemExit("Deployxa token, project id, and HTTPS project URL are required.")
    previous: str | None = None
    try:
        old = ready(url)
        revision = old.get("commit", "")
        if old.get("status") == "ready" and re.fullmatch(r"[0-9a-f]{40}", revision):
            previous = revision
    except (OSError, ValueError):
        pass
    # CLI 1.0.8 sends DEPLOYXA_TOKEN from the environment without its Bearer prefix.
    cli_env = {**os.environ, "DEPLOYXA_TOKEN": f"Bearer {token.removeprefix('Bearer ')}"}
    # Rollback aliases resolve through a linked folder, so link the export.
    link = destination / ".deployxa"
    link.mkdir(exist_ok=True)
    (link / "config.json").write_text(json.dumps({"projectId": project}))
    login = subprocess.run(
        ["deployxa", "login", "--token", token],
        cwd=destination,
        env=cli_env,
        capture_output=True,
        check=False,
        timeout=30,
    )
    if login.returncode != 0:
        raise SystemExit("Deployxa CLI authentication failed.")
    try:
        # CLI 1.0.8 treats --watch as a file watcher that never deploys, so upload once.
        rollout = subprocess.run(
            ["deployxa", "deploy", project, "."],
            cwd=destination,
            env=cli_env,
            check=False,
            timeout=300,
        )
        if rollout.returncode != 0:
            print("Deployxa upload exited unsuccessfully. Checking the live release.")
    except subprocess.TimeoutExpired:
        print("Deployxa upload timed out. Checking the live release.")
    try:
        print(json.dumps(smoke(url, commit)))
    except RuntimeError:
        if previous and previous != commit:
            try:
                unchanged = ready(url).get("commit") == previous
            except (OSError, ValueError):
                unchanged = False
            if not unchanged:
                rollback = subprocess.run(
                    ["deployxa", "rollback", "previous"],
                    cwd=destination,
                    env=cli_env,
                    check=False,
                    timeout=120,
                )
                if rollback.returncode != 0:
                    raise SystemExit("Deployxa could not activate the previous release.") from None
            print(json.dumps({"previous_release": smoke(url, previous)}))
        raise SystemExit("The new release failed its smoke test.") from None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export-only", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="signalkept-release-") as folder:
        destination = Path(folder)
        commit = export(destination)
        if args.export_only:
            print(json.dumps({"commit": commit, "files": len(list(destination.rglob("*")))}))
        else:
            deploy(destination, commit)


if __name__ == "__main__":
    main()
