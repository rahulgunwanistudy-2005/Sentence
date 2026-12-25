# Demo video

The draft uses five recordings of the actual local application and captioned title, proof and architecture cards. All mail in the recording is fictional. The draft has no audio. The owner's narration and the embeddable upload are pending.

## Local delivery

- [Captioned OpenMotion draft](out/signalkept-captioned-draft.mp4)
- [Editable OpenMotion project](out/signalkept-openmotion.zip)
- [Technical QA](out/technical-qa.json) and [video kit review](out/qa/report.md)

The checked export runs 2:35 at 1920×1080 and 30 fps. It decoded in full. No watermark was visible in the sampled frames. During the pile hold, the caption covers some expanded rows. Lift the pile in the voiced cut. A second full render with the higher pile position timed out, so this delivery pairs the successful export with its matching editable timeline.

## Sources

- `scenes.json` holds the authored timeline and the exact narration lines.
- `capture.config.mjs` runs reproducible browser interactions against the local or approved hosted build.
- `build-native.py` assembles an editable OpenMotion archive from those recordings and reads benchmark figures from the frozen JSON.
- The archive can be imported as a native project in OpenMotion. The MP4 is a separate export.

## Record narration

With the final script approved, run the owner's video kit teleprompter in a quiet room. Each line maps to the caption with the same scene ID.

```sh
env -u VIRTUAL_ENV ~/SignalKept/.venv/bin/python ~/.claude/skills/hackathon-submission/video-kit/scripts/teleprompter.py ~/SignalKept/submission/genhacks-open/video
```

The recordings in `voice/` stay local. Check the rendered voiced cut for synchronization and embedding before submitting.
