"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "lẻ": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# "không" KHÔNG phải từ đệm ở đây: sau "đê hát" nó là chữ số 0 ("đê hát hai không bảy" = DH-207).
FILLERS = {"à", "ừ", "ờ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)


_TOKEN = re.compile(r"[^\s,.!?]+")


def _spoken_candidates(transcript: str) -> list[tuple[int, str | None, str]]:
    """Mỗi lần khách nói "đê hát ...": (vị trí, mã hoặc None nếu đọc dở, đoạn bằng chứng)."""
    toks = [(m.start(), m.end(), m.group(0).lower()) for m in _TOKEN.finditer(transcript)]
    out = []
    for i in range(len(toks) - 1):
        if toks[i][2] != "đê" or toks[i + 1][2] != "hát":
            continue
        digits: list[str] = []
        end = toks[i + 1][1]
        for s, e, tok in toks[i + 2:]:
            if tok in WORD2DIGIT:              # xét chữ số trước từ đệm
                digits.append(WORD2DIGIT[tok])
                end = e
                if len(digits) == 3:
                    break
            elif tok not in FILLERS:           # từ đệm thì bỏ qua, từ khác thì dừng
                break
        oid = "DH-" + "".join(digits) if len(digits) == 3 else None
        out.append((toks[i][0], oid, transcript[toks[i][0]:end]))
    return out


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md).

    Khách có thể tự sửa trong cùng cuộc gọi ("DH-226, à không phải, là DH-480"):
    mã khách nói SAU CÙNG là mã thật. Mã sau cùng đọc dở -> hỏi lại, không lùi về mã cũ.
    """
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    cands = [(m.start(), f"DH-{m.group(2)}", m.group(0), 0.95) for m in _WRITTEN.finditer(transcript)]
    cands += [(pos, oid, ev, 0.8) for pos, oid, ev in _spoken_candidates(transcript)]
    if not cands:
        return out
    _, oid, evidence, conf = max(cands, key=lambda c: c[0])
    if oid is not None:
        out.update(order_id=oid, confidence=conf, evidence=evidence, ask_back=False)
    return out
