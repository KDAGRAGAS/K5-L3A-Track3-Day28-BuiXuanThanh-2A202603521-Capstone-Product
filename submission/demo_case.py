"""Chạy MỘT ca trọn chuỗi để demo live, in từng bước từ giọng nói tới trạng thái máy chủ phiếu.

    python submission/demo_case.py C-022              # bản cuối (product/), seed 11
    python submission/demo_case.py C-021 --seed 22
    python submission/demo_case.py C-021 --v0         # cùng ca trên bản v0 (baseline/product_v0)

Dùng đúng harness và checker của lab (logix.harness.run_case) trên slice đã đóng băng data/my_slice.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
if str(LAB) not in sys.path:
    sys.path.insert(0, str(LAB))

from logix.gen import load_slice  # noqa: E402
from logix.harness import load_parts, run_case  # noqa: E402


def vnd(x) -> str:
    return f"{x:,}đ".replace(",", ".") if isinstance(x, int) else str(x)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--v0", action="store_true", help="chạy bản v0 thay cho bản cuối")
    a = ap.parse_args()

    pack = load_slice(LAB / "data" / "my_slice")
    case = next((c for c in pack["cases"] if c["case_id"] == a.case_id), None)
    if case is None:
        print(f"Không có {a.case_id} trong data/my_slice", file=sys.stderr)
        return 2
    version = "baseline.product_v0" if a.v0 else "product"
    t = run_case(case, pack["world"], a.seed, load_parts(version))
    s = t["steps"]

    print(f"== {a.case_id} · seed {a.seed} · bản {'v0' if a.v0 else 'cuối'} · loại ca {t['kind']}")
    print(f"[khách nói]   {case['voice']['transcript']}")
    print(f"[ảnh phiếu]   {' | '.join(b['text'] for b in case['receipt']['blocks'])}")
    if case.get("fault"):
        print(f"[mạng]        sự cố được cài: {case['fault']}")
    if "voice" in s:
        v = s["voice"]
        print(f"1 giọng nói   order_id={v['order_id']}  bằng chứng=\"{v['evidence']}\"  ask_back={v['ask_back']}")
    if "receipt" in s:
        r = s["receipt"]
        print(f"2 ảnh phiếu   order_id={r['order_id']}  ngày giao={r['delivered_date']}  ask_back={r['ask_back']}")
    if "knowledge" in s:
        k = s["knowledge"]
        print(f"3 tri thức    điều khoản={k.get('policy_id')}  hiệu lực {k.get('valid_from')} → {k.get('valid_to')}")
    if "memory" in s:
        print(f"4 trí nhớ     đã bồi thường hợp lệ={vnd(s['memory']['prior_comp'])}")
    if "decision" in s:
        d = s["decision"]
        prop = d.get("proposal") or {}
        print(f"5 quyết định  {d['outcome']}  số tiền={vnd(d['amount'])}  "
              f"(model đề xuất {vnd(prop.get('amount'))}, model nói pre_approved={prop.get('pre_approved')})")
        if d.get("reason"):
            print(f"              lý do: {d['reason']}")
    for i, req in enumerate(s.get("tool_requests", []), 1):
        print(f"6 ghi phiếu   lần {i}: status={req['status']}  approver={req['approver']}  key={req['idempotency_key']}")
    if t["error"]:
        e = t["error"]
        print(f"!! LỖI ở bước {e['at']} ({e['where']}): {e['type']}: {e['message']}")
    st = t["final_state"]
    tickets = ", ".join(f"{x['ticket_id']} {vnd(x['amount'])} {x['status']}" for x in st["tickets"]) or "không có"
    print(f"[máy chủ]     phiếu: {tickets} · hỏi lại: {st['info_requests']} · đóng ca: {st['closed']}")
    g = t["gold"]
    print(f"[checker]     {'ĐẠT' if t['checker']['pass'] else 'TRƯỢT'} (đọc từ {t['checker']['read_from']}; "
          f"đúng phải là {g['outcome']} {vnd(g['amount'])})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
