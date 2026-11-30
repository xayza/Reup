import pytest

from reupmain.services.translation_import import apply_translation, parse_translation_file

SOURCE = [
    {"start": 0.0, "end": 1.5, "text": "Hello world"},
    {"start": 1.5, "end": 3.0, "text": "Second line"},
]


def test_txt_lines_replace_text_in_order(tmp_path):
    path = tmp_path / "dich.txt"
    path.write_text("1. Xin chào\n\n2) Dòng thứ hai\n", encoding="utf-8")
    texts = parse_translation_file(path)
    assert texts == ["Xin chào", "Dòng thứ hai"]
    translated = apply_translation(SOURCE, texts)
    assert [item["text"] for item in translated] == texts
    assert translated[0]["start"] == 0.0 and translated[1]["end"] == 3.0
    assert SOURCE[0]["text"] == "Hello world"


def test_srt_texts_ignore_timestamps(tmp_path):
    path = tmp_path / "dich.srt"
    path.write_text(
        "1\n00:00:05,000 --> 00:00:06,000\nXin chào\n\n2\n00:00:07,000 --> 00:00:08,000\nDòng\nthứ hai\n",
        encoding="utf-8",
    )
    assert parse_translation_file(path) == ["Xin chào", "Dòng thứ hai"]


def test_count_mismatch_is_rejected():
    with pytest.raises(ValueError, match="1 câu nhưng video có 2 câu"):
        apply_translation(SOURCE, ["Chỉ một câu"])


def test_unsupported_extension_is_rejected(tmp_path):
    path = tmp_path / "dich.docx"
    path.write_bytes(b"nope")
    with pytest.raises(ValueError, match="\\.txt hoặc \\.srt"):
        parse_translation_file(path)
