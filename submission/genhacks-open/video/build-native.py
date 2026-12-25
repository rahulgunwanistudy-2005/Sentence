"""Build a native OpenMotion project from the captured product and approved scene script."""

import argparse
import html
import json
import shutil
import subprocess
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def duration(path: Path) -> float:
    return float(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                str(path),
            ],
            text=True,
        )
    )


def flatten(content: str) -> str:
    return html.escape(content.replace(" · ", " / "), quote=True)


def timed(
    tag: str,
    key: str,
    start: float,
    size: float,
    lane: int,
    variant: str,
    content: str = "",
    attributes: str = "",
) -> str:
    prefix = (
        f'<{tag} id="{key}" class="clip {variant}" data-start="{start:.3f}" '
        f'data-duration="{size:.3f}" data-track-index="{lane}" {attributes}'
    )
    return f"{prefix}>" + (f"{content}</{tag}>" if tag != "img" else "")


def visual(
    key: str,
    value: str,
    start: float,
    size: float,
    x: int,
    y: int,
    width: int,
    variant: str,
    lane: int,
) -> str:
    return timed(
        "div",
        key,
        start,
        size,
        lane,
        variant,
        flatten(value),
        f'data-track-kind="graphics" style="left:{x}px;top:{y}px;width:{width}px"',
    )


def save_frame(source: Path, output: Path, at: float) -> None:
    subprocess.run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-ss",
            str(at),
            "-i",
            str(source),
            "-frames:v",
            "1",
            "-update",
            "1",
            str(output),
        ],
        check=True,
    )


def assemble(gsap: Path) -> None:
    plan = json.loads((HERE / "scenes.json").read_text())
    score = json.loads((ROOT / "eval" / "final-test.json").read_text())["modes"]
    target = HERE / "native"
    assets = target / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(gsap, assets / "gsap.min.js")
    clips = []
    offset = 0.0
    timeline = []

    for scene in plan["scenes"]:
        key = scene["id"]
        slot = float(scene["minSeconds"])
        timeline.append({"id": key, "start": offset, "duration": slot})
        if scene["type"] == "footage":
            source = HERE / scene["footage"]
            held = f"{key}-hold.jpg"
            length = min(slot, duration(source))
            shutil.copyfile(source, assets / f"{key}.mp4")
            save_frame(source, assets / held, max(0, length - 0.12))
            clips.append(
                timed(
                    "video",
                    f"{key}-video",
                    offset,
                    length,
                    0,
                    "product",
                    attributes=f'src="assets/{key}.mp4" muted playsinline',
                )
            )
            if slot > length and key != "s07":
                clips.append(
                    timed(
                        "img",
                        f"{key}-hold",
                        offset + length,
                        slot - length,
                        0,
                        "product",
                        attributes=f'src="assets/{held}" alt=""',
                    )
                )
            if key == "s07" and slot > length:
                start = offset + length
                span = slot - length
                left, right = score["local"], score["swiss_keywords"]
                element = [
                    ("heading", "Frozen synthetic test", "headline", 145, 120, 1600),
                    (
                        "methods",
                        "SignalKept local / Swiss keyword search",
                        "section",
                        145,
                        280,
                        1580,
                    ),
                    (
                        "recall",
                        "Alerts surfaced   "
                        f"{left['alerts']['found']} of {left['alerts']['total']}  /  "
                        f"{right['alerts']['found']} of {right['alerts']['total']}",
                        "metric",
                        145,
                        380,
                        1600,
                    ),
                    (
                        "work",
                        "Harmless kept per flood   "
                        f"{left['harmless_kept_per_flood']['mean']:.1f}  /  "
                        f"{right['harmless_kept_per_flood']['mean']:.1f}",
                        "metric",
                        145,
                        490,
                        1600,
                    ),
                    (
                        "empty",
                        f"Empty floods correctly cleared   {left['nothing_hidden']['found']} of "
                        f"{left['nothing_hidden']['total']} for both",
                        "metric",
                        145,
                        600,
                        1600,
                    ),
                    ("source", "Source: eval/final-test.json", "section", 145, 745, 1580),
                ]
                for lane, (part, value, style, x, y, width) in enumerate(element, 1):
                    clips.append(
                        visual(f"{key}-{part}", value, start, span, x, y, width, style, lane)
                    )
        else:
            kind = scene["type"]
            if kind in {"title", "closing"}:
                clips.append(
                    visual(f"{key}-name", "SignalKept", offset, slot, 140, 165, 1620, "brand", 1)
                )
                line = scene.get("subtitle") or plan["meta"]["tagline"]
                clips.append(
                    visual(f"{key}-line", line, offset, slot, 145, 400, 1520, "headline", 2)
                )
                context = (
                    "For people caught in a flood of sign-up emails"
                    if kind == "title"
                    else "Try the fictional replay"
                )
                clips.append(
                    visual(f"{key}-context", context, offset, slot, 150, 705, 1540, "section", 3)
                )
            elif kind == "statement":
                clips.append(
                    visual(
                        f"{key}-label",
                        "Fictional scenario",
                        offset,
                        slot,
                        145,
                        165,
                        1400,
                        "section",
                        1,
                    )
                )
                clips.append(
                    visual(
                        f"{key}-problem", scene["text"], offset, slot, 140, 300, 1530, "headline", 2
                    )
                )
                clips.append(
                    visual(
                        f"{key}-source", scene["source"], offset, slot, 145, 715, 1560, "section", 3
                    )
                )
            elif kind == "diagram":
                clips.append(
                    visual(
                        f"{key}-heading",
                        scene["title"],
                        offset,
                        slot,
                        140,
                        136,
                        1560,
                        "headline",
                        1,
                    )
                )
                for number, step in enumerate(scene["steps"]):
                    x = 140 + number * 555
                    clips.append(
                        visual(
                            f"{key}-stage-{number}",
                            step["title"],
                            offset,
                            slot,
                            x,
                            405,
                            500,
                            "stage",
                            number + 2,
                        )
                    )
                    clips.append(
                        visual(
                            f"{key}-detail-{number}",
                            step["sub"],
                            offset,
                            slot,
                            x + 30,
                            525,
                            440,
                            "detail",
                            number + 5,
                        )
                    )
                clips.append(
                    visual(
                        f"{key}-note",
                        "Local workflow shown",
                        offset,
                        slot,
                        140,
                        742,
                        1560,
                        "section",
                        8,
                    )
                )

        # Keep captions as editable, timed text. Unrecorded narration has no audio track.
        weights = [len(line.split()) + 2 for line in scene["lines"]]
        caption_start = offset + 0.35
        caption_span = slot - 0.7
        for number, (line, weight) in enumerate(zip(scene["lines"], weights, strict=True)):
            span = caption_span * weight / sum(weights)
            clips.append(
                timed(
                    "div",
                    f"{key}-caption-{number}",
                    caption_start,
                    span,
                    12,
                    "caption",
                    flatten(line),
                    'data-track-kind="captions"',
                )
            )
            caption_start += span
        offset += slot

    if offset > plan["meta"]["maxSeconds"]:
        raise SystemExit("The planned timeline exceeds the event limit.")
    style = """
    *{box-sizing:border-box}
    body{margin:0;background:#f0f4fc;color:#17243e;font-family:Inter,Arial,sans-serif}
    #root{position:relative;width:1920px;height:1080px;overflow:hidden;background:#f0f4fc}
    .clip{position:absolute}
    .product{inset:0;width:1920px;height:1080px;object-fit:contain;z-index:0}
    .brand,.headline,.section,.metric,.stage,.detail{z-index:1}
    .brand{font-size:181px;font-weight:900;letter-spacing:-.07em;color:#264fcc}
    .headline{font-size:92px;line-height:1.02;font-weight:900;letter-spacing:-.055em}
    .section{font-size:34px;line-height:1.2;font-weight:700;color:#415573}
    .metric{font-size:48px;font-weight:900;letter-spacing:-.035em;color:#17243e}
    .stage{height:233px;background:white;border:2px solid #bccdeb;border-top:12px solid #264fcc;
      border-radius:13px;padding:28px;font-size:46px;font-weight:900;letter-spacing:-.045em}
    .detail{font-size:29px;line-height:1.3;font-weight:700;color:#415573}
    .caption{z-index:5;left:150px;top:923px;width:1620px;min-height:90px;padding:19px 32px;
      background:#17243e;color:white;font-size:38px;font-weight:700;line-height:1.24;
      text-align:center;border-radius:14px;white-space:normal}
    """
    index = (
        '<!doctype html><html lang="en"><head><meta charset="utf-8">'
        f"<title>SignalKept local demo</title><style>{style}</style></head><body>"
        f'<main id="root" data-composition-id="signalkept" data-start="0" '
        f'data-duration="{offset}" data-width="1920" data-height="1080" data-fps="30">'
        + "\n".join(clips)
        + '</main><script src="assets/gsap.min.js"></script><script>'
        "window.__timelines=window.__timelines||{};"
        f'window.__timelines["signalkept"]=gsap.timeline({{paused:true}}).to({{}},{{duration:{offset}}});'
        "</script></body></html>"
    )
    (target / "index.html").write_text(index)
    output = HERE / "out"
    output.mkdir(exist_ok=True)
    (output / "timeline.json").write_text(json.dumps(timeline, indent=2) + "\n")
    name = output / "signalkept-openmotion.zip"
    with zipfile.ZipFile(name, "w", zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(target.rglob("*")):
            if file.is_file():
                archive.write(file, file.relative_to(target))
    print(f"{name.name}: {offset:.0f} seconds, {len(timeline)} scenes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--gsap", type=Path, required=True, help="Bundled GSAP file from OpenMotion"
    )
    assemble(parser.parse_args().gsap)
