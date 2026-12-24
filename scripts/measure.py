"""Measure local first-pass speed or the Docker process under synthetic replay load."""

import argparse
import asyncio
import json
import platform
import resource
import subprocess
import time
from pathlib import Path

import httpx

from scripts.evaluate import bootstrap
from scripts.probes import sse
from signalkept.adapters.local import load_classifier
from signalkept.engine.fixtures import DEMO_RECEIVER, make_flood
from signalkept.engine.mail import parse_message
from signalkept.engine.rank import local_read


def first_pass() -> dict[str, object]:
    classifier = load_classifier()
    trials = []
    for seed in range(1760, 1767):
        raw = [item.raw() for item in make_flood(seed, "demo", count=1000)]
        start = time.perf_counter()
        parsed = [parse_message(message, receiving_server=DEMO_RECEIVER) for message in raw]
        result = local_read(parsed, classifier)
        elapsed = time.perf_counter() - start
        assert len(result.items) == 1000
        trials.append(round(elapsed * 1000, 3))
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    cpu = platform.machine()
    if platform.system() == "Darwin":
        query = subprocess.run(
            ["sysctl", "-n", "machdep.cpu.brand_string"],
            text=True,
            capture_output=True,
            check=False,
            timeout=5,
        )
        if query.returncode == 0 and query.stdout.strip():
            cpu = query.stdout.strip()
    return {
        "system": platform.system(),
        "cpu": cpu,
        "messages_per_trial": 1000,
        "milliseconds": trials,
        "median_ms": bootstrap(trials, "median"),
        "worst_ms": max(trials),
        "process_peak_mib": round(rss / (1024 ** (2 if platform.system() == "Darwin" else 1)), 2),
    }


async def container_load(url: str, container: str) -> dict[str, object]:
    async with httpx.AsyncClient(base_url=url, timeout=12) as client:
        response = await client.get("/readyz")
        response.raise_for_status()
        commit = response.json()["commit"]
        assert "SignalKept" in (await client.get("/")).text
        sse_probe = await asyncio.to_thread(sse, url)
        start = time.perf_counter()
        results = await asyncio.gather(
            *(client.post("/demo/reset", json={"scenario": "one"}) for _ in range(14))
        )
        sessions = [item.json()["id"] for item in results if item.status_code == 202]
        overload = sum(item.status_code == 503 for item in results)
        assert len(sessions) + overload == len(results)
        names = list(sessions)
        terminal = {}
        samples = []
        for _ in range(30):
            stat = await asyncio.to_thread(
                subprocess.check_output,
                ["docker", "stats", "--no-stream", "--format", "{{.MemUsage}}", container],
                text=True,
            )
            samples.append(stat.strip())
            for name in names[:]:
                entry = (await client.get(f"/api/rescue/{name}")).json()
                if entry["phase"] in {"done", "error"}:
                    terminal[name] = entry
                    names.remove(name)
            if not names and len(samples) >= 2:
                break
            await asyncio.sleep(0.2)
        assert len(terminal) == len(sessions)
        assert all(value["phase"] == "done" and value["read"] == 600 for value in terminal.values())
        assert all(value["outcome"] == "found" for value in terminal.values())
        peak = await asyncio.to_thread(
            subprocess.check_output,
            ["docker", "exec", container, "cat", "/sys/fs/cgroup/memory.peak"],
            text=True,
        )
        memory_limit = await asyncio.to_thread(
            subprocess.check_output,
            ["docker", "inspect", "--format", "{{.HostConfig.Memory}}", container],
            text=True,
        )
        return {
            "commit": commit,
            "requests": len(results),
            "accepted": len(sessions),
            "overload_503": overload,
            "completed": len(terminal),
            "memory_observations": samples,
            "cgroup_peak_mib": round(int(peak) / 1024**2, 2),
            "memory_limit_mib": round(int(memory_limit) / 1024**2, 2),
            "sse": sse_probe,
            "elapsed_seconds": round(time.perf_counter() - start, 3),
        }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--container")
    parser.add_argument("--url", default="http://127.0.0.1:18084")
    args = parser.parse_args()
    result = (
        asyncio.run(container_load(args.url, args.container)) if args.container else first_pass()
    )
    path = Path("eval/container.json" if args.container else "eval/performance.json")
    path.write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
