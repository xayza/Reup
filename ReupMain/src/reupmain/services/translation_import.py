"""User-supplied translations that replace the AI translation step.

A plain text file carries one translated sentence per non-empty line, in the
same order as the recognized source sentences. An SRT file carries one
translated cue per source sentence; its timestamps are ignored because the
recognized timing stays authoritative.
"""

import re
from pathlib import Path

MAX_BYTES = 8 * 1024 * 1024
_NUMBERING = re.compile(r"^\s*\d+\s*[.)\]:-]\s*")


def parse_translation_file(path) -> list[str]:
    target = Path(path)
    suffix = target.suffix.lower()
    if suffix not in {".txt", ".srt"}:
        raise ValueError("Chỉ nhập được file bản dịch .txt hoặc .srt.")
    with open(target, "rb") as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("File bản dịch quá lớn.")
    if suffix == ".srt":
        from reupmain.services.subtitle_import import parse_srt

        return [" ".join(str(item.get("text") or "").split()) for item in parse_srt(data)]
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("File bản dịch phải dùng mã hóa UTF-8.") from exc
    lines = []
    for raw in text.splitlines():
        line = _NUMBERING.sub("", raw).strip()
        if line:
            lines.append(line)
    return lines


def apply_translation(source_segments, texts) -> list[dict]:
    """Return source segments with text replaced, or raise on a count mismatch."""
    if len(texts) != len(source_segments):
        raise ValueError(
            f"File bản dịch có {len(texts)} câu nhưng video có {len(source_segments)} câu nguồn. "
            "Mỗi dòng trong file phải ứng với một câu theo đúng thứ tự."
        )
    translated = []
    for segment, text in zip(source_segments, texts):
        if not str(text).strip():
            raise ValueError("File bản dịch có câu trống.")
        item = dict(segment)
        item["text"] = str(text).strip()
        translated.append(item)
    return translated
