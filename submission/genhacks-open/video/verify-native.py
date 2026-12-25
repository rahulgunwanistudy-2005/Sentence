"""Check a native OpenMotion export and save actual frames for content review."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
FRAMES = (
    ("title", 1),
    ("replay", 18),
    ("payoff", 23),
    ("pile", 48),
    ("challenge", 76),
    ("empty", 90),
    ("benchmark", 111),
    ("diagram", 134),
    ("closing", 151),
)


def verify(source: Path) -> None:
    probe = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_streams",
                "-show_format",
                "-of",
                "json",
                str(source),
            ],
            text=True,
        )
    )
    plan = json.loads((HERE / "scenes.json").read_text())
    video = [stream for stream in probe["streams"] if stream["codec_type"] == "video"]
    audio = [stream for stream in probe["streams"] if stream["codec_type"] == "audio"]
    measured = float(probe["format"]["duration"])
    expected = sum(scene["minSeconds"] for scene in plan["scenes"])
    assert len(video) == 1
    assert video[0]["codec_name"] == "h264"
    assert video[0]["width"] == plan["meta"]["width"]
    assert video[0]["height"] == plan["meta"]["height"]
    assert video[0]["r_frame_rate"] == f"{plan['meta']['fps']}/1"
    assert abs(measured - expected) <= 0.1
    assert 0 < measured <= plan["meta"]["maxSeconds"]
    assert not audio, "The local draft should contain no audio."
    subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-v",
            "error",
            "-xerror",
            "-i",
            str(source),
            "-f",
            "null",
            "-",
        ],
        check=True,
    )
    target = HERE / "out" / "review-frames"
    target.mkdir(parents=True, exist_ok=True)
    for name, timestamp in FRAMES:
        subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-ss",
                str(timestamp),
                "-i",
                str(source),
                "-frames:v",
                "1",
                "-vf",
                "scale=960:-1",
                "-update",
                "1",
                str(target / f"{name}.png"),
            ],
            check=True,
        )
    report = {
        "renderer": "OpenMotion local",
        "duration_seconds": measured,
        "width": video[0]["width"],
        "height": video[0]["height"],
        "frame_rate": video[0]["r_frame_rate"],
        "audio_streams": len(audio),
        "full_decode": "passed",
        "frame_times_seconds": dict(FRAMES),
        "sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
    }
    (HERE / "out" / "technical-qa.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path)
    verify(parser.parse_args().export)
