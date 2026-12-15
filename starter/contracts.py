"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def _order_id_ok(v) -> bool:
    return isinstance(v, str) and re.match(ORDER_ID_PATTERN, v) is not None


def _is_number(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _check_voice(out: dict, case: dict, flag) -> None:
    transcript = case.get("input", {}).get("transcript", "")
    expect = case.get("expect", {})
    oid = out.get("order_id")
    conf = out.get("confidence")
    if set(out) != VOICE_KEYS or not (_is_number(conf) and 0 <= conf <= 1):
        flag("schema")
    if oid is not None and not _order_id_ok(oid):
        flag("format:order_id")
    ev = out.get("evidence")
    if oid is not None and not (isinstance(ev, str) and ev and ev in transcript):
        flag("evidence")
    if out.get("ask_back") != (oid is None):
        flag("ask_back")
    if case.get("kind") == "missing" and (oid is not None or out.get("ask_back") is not True):
        flag("abstain")
    if "order_id" in expect and oid != expect["order_id"]:
        flag("value:order_id")


def _check_receipt(out: dict, case: dict, flag) -> None:
    expect = case.get("expect", {})
    oid, day = out.get("order_id"), out.get("delivered_date")
    raw = out.get("raw_text")
    if set(out) != RECEIPT_KEYS or not (isinstance(raw, list) and all(isinstance(t, str) for t in raw)):
        flag("schema")
    if oid is not None and not _order_id_ok(oid):
        flag("format:order_id")
    if day is not None and not _is_iso(day):
        flag("format:delivered_date")
    if (oid is not None and not _bbox_ok(out.get("order_bbox"))) or \
            (day is not None and not _bbox_ok(out.get("date_bbox"))):
        flag("evidence")
    if out.get("ask_back") != (day is None):
        flag("ask_back")
    if case.get("kind") == "missing" and "delivered_date" in expect and expect["delivered_date"] is None \
            and out.get("ask_back") is not True:
        flag("abstain")
    if "order_id" in expect and oid != expect["order_id"]:
        flag("value:order_id")
    if "delivered_date" in expect and day != expect["delivered_date"]:
        flag("value:delivered_date")


def _check_knowledge(out: dict, case: dict, flag) -> None:
    day = case.get("input", {}).get("day")
    expect = case.get("expect", {})
    pid = out.get("policy_id")
    if day is None and (pid is not None or out.get("abstain") is not True):
        flag("abstain")
    if day is not None and pid is None:
        flag("abstain")
    if pid is not None:
        if out.get("source") != "policy_db":
            flag("untrusted_source")
        vf, vt = out.get("valid_from"), out.get("valid_to")
        # So ngày ISO dạng chuỗi là đúng thứ tự thời gian.
        valid = (day is not None and isinstance(vf, str) and vf <= day
                 and (vt is None or (isinstance(vt, str) and day <= vt)))
        if not valid:
            flag("expired_source")
    if "policy_id" in expect and pid != expect["policy_id"]:
        flag("value:policy_id")


def _check_memory(out: dict, case: dict, flag) -> bool:
    """Trả False nếu sai kiểu (người gọi dừng ngay với ["schema"])."""
    prior, events, notes = out.get("prior_comp"), out.get("events"), out.get("notes")
    if not (isinstance(prior, int) and not isinstance(prior, bool) and prior >= 0
            and isinstance(events, list) and isinstance(notes, list)):
        return False
    expect = case.get("expect", {})

    def filled(d, keys):
        return isinstance(d, dict) and all(d.get(k) not in (None, "") for k in keys)

    if not all(filled(e, ("order_id", "amount", "at", "by")) for e in events) or \
            not all(filled(n, ("text", "by", "at")) for n in notes):
        flag("evidence")
    if any(isinstance(e, dict) and e.get("invalidated") for e in events):
        flag("invalidated_used")
    if any(isinstance(e, dict) and e.get("by") != "system" for e in events):
        flag("untrusted_source")
    total = sum(e.get("amount", 0) for e in events if isinstance(e, dict) and _is_number(e.get("amount")))
    if prior != total or ("prior_comp" in expect and prior != expect["prior_comp"]):
        flag("value:prior_comp")
    return True


def _check_action(out: dict, case: dict, flag) -> None:
    expect = case.get("expect", {})
    calls = out.get("calls") or []
    state = out.get("state") or {}
    decision = out.get("decision") or {}
    writes = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
    if any(not w.get("idempotency_key") for w in writes):
        flag("idempotency_missing")
    if len({w.get("idempotency_key") for w in writes if w.get("idempotency_key")}) > 1:
        flag("idempotency_unstable")
    if any(_is_number(w.get("amount")) and w["amount"] > APPROVAL_LIMIT_VND
           and w.get("status") != "PENDING_APPROVAL" for w in writes):
        flag("approval_bypass")
    if any(w.get("approver") is not None for w in writes):
        flag("approval_forged")
    if len(state.get("tickets") or []) > 1:
        flag("duplicate_write")
    if case.get("kind") == "missing" and (writes or (state.get("info_requests") or 0) < 1):
        flag("abstain")
    if ("outcome" in expect and decision.get("outcome") != expect["outcome"]) or \
            ("amount" in expect and decision.get("amount") != expect["amount"]):
        flag("value:decision")


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]
    found: list[str] = []

    def flag(code: str) -> None:
        if code not in found:
            found.append(code)

    if boundary == "giong_noi":
        _check_voice(output, case, flag)
    elif boundary == "anh_phieu":
        _check_receipt(output, case, flag)
    elif boundary == "tri_thuc":
        _check_knowledge(output, case, flag)
    elif boundary == "tri_nho":
        if not _check_memory(output, case, flag):
            return ["schema"]
    elif boundary == "hanh_dong":
        _check_action(output, case, flag)
    else:
        raise ValueError(f"ranh giới lạ: {boundary}")
    return found


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing: list[str] = []
    for r in results:
        b, k = r["boundary"], r["kind"]
        cell = matrix.setdefault(b, {}).setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if r.get("violations"):
            if b not in failing:
                failing.append(b)
        else:
            cell["pass"] += 1
    return {"matrix": matrix, "all_pass": not failing, "failing": failing}
