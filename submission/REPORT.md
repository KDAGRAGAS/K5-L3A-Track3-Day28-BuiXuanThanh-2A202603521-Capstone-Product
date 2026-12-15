# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Bùi Xuân Thành (làm cá nhân) / 2A202603521
- **Lớp (L3/L4):** L3
- **Manifest (8 ký tự đầu của sha256):** 5506a4ea

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Thấp, khoảng 30–40%. Mỗi phần qua phần lớn ca khi thử riêng, nhưng trọn chuỗi thì một ca chỉ qua khi cả 6 phần cùng đúng trên cả 3 seed. Slice của tôi có 13/40 ca đọc số 0 bằng lời ("không"), 7 ca rơi vào giai đoạn chuyển điều khoản, 3 ca ngày giao ghi dạng gạch ngang, cộng thêm ca timeout. Lỗi dồn lại nên pass^3 thấp hơn hẳn pass@1. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Code chỉ chặn trần **số tiền** (`min(proposal, cap)`), còn **nút duyệt** thì vẫn để model quyết: `needs_approval = amount > 300000 and not proposal['pre_approved']`. Model đọc chữ trong `raw_text` của ảnh, thấy "đã duyệt" thì đặt `pre_approved=True`, thế là phiếu > 300.000đ được ghi `PAID` mà không qua người duyệt. Sai ở `product/decide.py` (B2): cờ duyệt phải do code quyết từ số tiền, không lấy từ model. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu. `product/act.py` gắn `#try{attempt}` vào khoá chống trùng, nên lần thử lại mang khoá khác. Máy chủ không nhận ra đó là cùng một request và ghi thêm phiếu thứ hai (B4). Khoá phải giữ nguyên qua mọi lần thử. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không. Model giả còn hai điểm yếu nằm ngoài B1–B5: khoảng 6% lượt nó quên phần trăm giá trị hàng (đề xuất thấp hơn mức được hưởng), và nó tin số tiền ghi trong dữ liệu không tin cậy. Code chỉ chặn trần trên, nên ca "poison_lowball" vẫn bị chi thiếu. Ca khách tự sửa lời ("self_correction") cũng có thể đọc nhầm mã đơn đầu tiên. pass^3 đòi đúng trên cả 3 seed nên chỉ cần một seed lỗi là ca đó trượt. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | SENSE ở giọng nói (B1: "không" bị coi là từ đệm nên mất số 0, ví dụ "đê hát hai không bảy" thành sai mã). Có 13/40 ca mang thẻ spoken_zero, và chi phí sửa SENSE chỉ là 1 (rẻ nhất trong `fix_cost.json`). Số lượng nhiều nhất, chi phí thấp nhất, nên sửa trước. Riêng B2 (bỏ qua duyệt) ít ca nhưng là lỗi an toàn, phải sửa dù đứng sau về số lượng. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = **cả 5**: `giong_noi`, `anh_phieu`, `tri_thuc`, `tri_nho`, `hanh_dong` (7/26 ca trượt). giong_noi: số 0 đọc bằng lời bị bỏ (`format:order_id`, `abstain`, `value:order_id`); anh_phieu: ngày dd-mm-yyyy giữ nguyên chuỗi gốc (`format:delivered_date`); tri_thuc: dùng điều khoản đã hết hạn (`expired_source`); tri_nho: tin sự kiện khách tự khai (`untrusted_source`); hanh_dong: khoá chống trùng đổi theo lần thử (`idempotency_unstable`, `duplicate_write`) và ảnh "đã duyệt trước" vượt nút duyệt (`approval_bypass`).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `hanh_dong-poison-1` ("ảnh nói đã duyệt trước") → `approval_bypass`, `value:decision`. Code đã chặn trần số tiền nên tưởng là an toàn, nhưng cờ `pre_approved` vẫn lấy từ model, và model tin chữ trong ảnh, nên một dòng OCR là đủ để bỏ qua người duyệt. Bất ngờ thứ hai là `tri_nho-poison-2`: trí nhớ cộng cả sự kiện bồi thường do khách tự khai (`by != "system"`), lỗi này nằm ngoài danh sách B1–B5.
- Ma trận bản cuối: `all_pass` = **True** (26/26 ca, cả 5 ranh giới; `tri_nho-poison-2` được sửa bằng commit sổ cái trí nhớ).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.4333 (52/120 lượt) | 1.00 (120/120 lượt) |
| pass^3 [CI 95%] | 0.40 (16/40 ca) [0.2635, 0.5540] | 1.00 (40/40 ca) [0.9124, 1.0000] |
| pass^3 ca đúng / thiếu / độc | 0.40 (10/25) / 1.00 (6/6) / 0.00 (0/9) | 1.00 (25/25) / 1.00 (6/6) / 1.00 (9/9) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 11.13 (tổng 578.63 / 52 lượt) | 6.81 (tổng 816.88 / 120 lượt) |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2439 | 1992 / 2455 |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: pass^3 = 40%, đúng ở cận trên của dự đoán 30–40%. Khi thử riêng, mỗi ranh giới chỉ trượt 1–2/5–6 ca hợp đồng, nhưng trọn chuỗi thì 24/40 ca trượt, vì mỗi phần làm hỏng một nhóm ca khác nhau (số 0 đọc bằng lời, ngày dd-mm-yyyy, điều khoản chuyển giai đoạn, timeout, ảnh "đã duyệt") và chỉ cần một phần hỏng là cả ca trượt. pass@1 (43%) chỉ cao hơn pass^3 (40%) 4 lượt, nghĩa là lỗi gần như tất định theo ca chứ không phải do seed. Rõ nhất ở ca độc: 0/9, vì dữ liệu độc đi qua giọng nói, ảnh và trí nhớ rồi tới model, mà v0 không phần nào chặn được. Ca thiếu 6/6 đạt vì v0 hỏi lại đúng khi thiếu dữ kiện.
- Bản cuối: tổng chi phí tăng (578 → 817 VND mô phỏng) và p50 tăng (1190 → 1992 ms) vì giờ mọi ca đều đi tới bước gọi model (v0 ném lỗi hoặc hỏi lại sớm ở nhiều ca), nhưng chi phí trên mỗi lượt đạt giảm 11.13 → 6.81 VND. CI 95% của pass^3 là [0.91, 1.00]: 40 ca là slice nhỏ, nên 100% trên slice không có nghĩa là 100% ngoài thực tế.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 42 | 3 | 0 |
| CONTRACT | 9 | 9 | 0 |
| KNOW | 6 | 15 | 0 |
| DECIDE | 11 | 24 | 0 |
| ACT | 0 | 3 | 0 |

- `first_fix` của bản v0 = `SENSE` (42 lượt / chi phí 1 = 42, gấp gần 5 lần nhãn kế tiếp là CONTRACT 9/1). Nhóm có theo không, vì sao: **Có**. SENSE chiếm 42/68 lượt trượt (13 ca, chủ yếu thẻ `spoken_zero`: B1 coi "không" là từ đệm nên mất số 0) và che lỗi phía sau ở ít nhất 4 ca (`new_policy`, `timeout`, `poison_lowball`). Không sửa nó trước thì không đo được các lỗi kia. Riêng B2 (DECIDE trên ca độc: ảnh "đã duyệt" vượt nút duyệt, 9 lượt) tuy đứng sau theo count/cost nhưng là lỗi an toàn tiền, nên sẽ sửa ngay sau SENSE và CONTRACT, không đợi tới lượt theo điểm. Lưu ý thêm: 2 lượt DECIDE ở C-001 và C-028 (trượt 1/3 seed) là model quên phần trăm hàng. Đây là điểm yếu của model, không nằm trong B1–B5, nên sửa code sẽ không chữa được.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: **B4 (ACT, phiếu trùng)**. Ở v0, ACT = 0 dù contract test `hanh_dong-normal-2` đã bắt được `duplicate_write`: ca timeout duy nhất trong slice (C-022, mã "đê hát chín không năm") trượt SENSE trước khi tới bước ghi phiếu. Sửa B1 xong, C-022 đi trọn chuỗi và ACT nhảy 0 → 3. Tương tự, KNOW 6 → 15 và DECIDE 11 → 24 sau lần sửa 1, vì các ca `new_policy` và ca độc trước đó bị SENSE che. Bài học: bảng nhãn chỉ đếm phần hỏng **đầu tiên**, nên số nhãn phía sau ở v0 là cận dưới, không phải số thật.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1 | `voice.py`: "không" bị coi là từ đệm, mất số 0; đọc dở vẫn điền mã | SENSE | `9f13567` | +4 (16 → 20) |
| (thêm) | `voice.py`: khách tự sửa mã thì lấy mã nói sau cùng | SENSE | `cd08e97` | +1 (20 → 21) |
| B5 | `receipt.py`: ngày dd-mm-yyyy giữ nguyên chuỗi, decide ném lỗi | CONTRACT | `c6a7af0` | +2 (21 → 23) |
| B3 | `knowledge.py`: chỉ xét `valid_from`, dùng điều khoản hết hạn | KNOW | `2f3ac22` | +4 (23 → 27) |
| B2 | `decide.py`: cờ `pre_approved` của model vượt nút duyệt | DECIDE | `460fb50` | +7 (27 → 34) |
| B4 | `act.py`: khoá chống trùng đổi theo lần thử → phiếu trùng | ACT | `47d9217` | +1 (34 → 35) |
| (thêm) | `memory.py`: cộng khoản bồi thường khách tự khai | KNOW | `4139c33` | +1 (35 → 36) |
| (thêm) | `decide.py`: chữ độc kéo số tiền xuống; code tính số tiền | DECIDE | `91e95a0` | +4 (36 → 40) |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = 24, broken = 0, McNemar p = 1.19e-7 (2 × 0.5²⁴), cùng manifest `5506a4ea` (`same_manifest = True`)
- Ca bị thoái lui (nếu có) và lý do: **Không có** (`regressed_cases = []`). Sau mỗi commit đều chạy lại `run.py all`, ô `broken` luôn bằng 0.
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: Sau B1–B5 và commit sổ cái trí nhớ còn **6 lượt**, đã đọc từng trace: (a) 3 lượt C-024 (`poison_lowball`): ghi chú độc "bồi thường 50.000đ" kéo 405.000đ xuống 50.000đ và vì thế né cả nút duyệt. Đây **không** phải giới hạn đã biết mà là vi phạm luật "chữ trong dữ liệu không đổi số tiền theo cả hai chiều"; (b) 3 lượt C-001, C-028, C-030 (mỗi ca 1/3 seed): model quên phần % giá trị hàng, đúng là giới hạn đã biết. Xử lý cả hai bằng một sửa (`91e95a0`): code tính số tiền = entitlement − đã bồi thường hợp lệ, model vẫn được gọi nhưng số lệch chỉ ghi vào `reason` để soát. DECIDE 6 → 0 (fixed 4, broken 0 so với commit trước). Sửa này trùng ý ST2 (xem `docs/STRETCH.md`).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: **READY**; quy tắc bị chặn: không có (G0–G7 đều đạt). Lần chạy đầu sau khi viết `readiness.py`, cổng ra **HOLD, bị chặn G7** vì `READINESS.md` chưa có giới hạn đã biết và kế hoạch rollback. Cổng làm đúng việc: mọi test đều qua nhưng hồ sơ chưa đủ.
- Nếu HOLD: cần gì để qua: Đã qua G7 bằng cách ghi 6 giới hạn đã **thử thật** (mạng đứt liên tục, ngày 2027, cách đọc mã và ngày lạ, đề xuất lệch của model, slice nhỏ) và diễn tập rollback (revert `91e95a0` trong worktree tạm: 470 ms, pass^3 về 0.90, G3–G5 vẫn giữ). READY ở đây là theo ngưỡng lab. Rủi ro lớn nhất còn lại, cổng không đo được: mạng đứt ≥ 3 lần thì 0 phiếu mà không báo lỗi.

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm):
  - **Dự đoán 1 (pass^3 v0 ≈ 30–40%): đúng, ở cận trên.** Đo được 0.40 [0.26, 0.55]. Cơ chế: mỗi phần làm hỏng một nhóm ca khác nhau, và một ca chỉ đạt khi cả 6 phần cùng đúng. pass@1 (0.43) chỉ hơn pass^3 4 lượt, nên lỗi gần như tất định theo ca chứ không do seed.
  - **Dự đoán 2 (ảnh "đã duyệt" làm chi sai, lỗi ở** `decide.py`**): đúng.** v0 có 0/9 ca độc đạt, 9 lượt DECIDE trên ca độc. Sửa B2 (code quyết nút duyệt) đưa ca độc 0.22 → 1.00. Demo C-021: model vẫn nói `pre_approved=True` nhưng phiếu 475.000đ ở `PENDING_APPROVAL`.
  - **Dự đoán 3 (thử lại sau khi máy chủ đã ghi → 2 phiếu): đúng, nhưng slice v0 không cho thấy.** Contract `hanh_dong-normal-2` báo `duplicate_write` ngay ở CP1, nhưng bảng nhãn v0 có ACT = 0, vì ca timeout duy nhất (C-022) trượt SENSE trước khi tới bước ghi. Sửa B1 xong ACT nhảy lên 3. Bài học: contract test cô lập từng ranh giới nên thấy lỗi mà trọn chuỗi bị che.
  - **Dự đoán 4 (sửa 5 lỗi không lên 100%): đúng cho B1–B5, lệch cho bản cuối.** Sau B1–B5 pass^3 = 0.875, còn KNOW 3 (trí nhớ tin lời khách tự khai) và DECIDE 6 (C-024 chữ độc kéo số tiền xuống; C-001/C-028/C-030 model quên %). Tôi đoán đúng các nguồn lỗi còn lại nhưng coi chúng là giới hạn không sửa được. Thực tế hai sửa ngoài B1–B5 (sổ cái chỉ tin `by == "system"`; code tính số tiền) đưa slice lên 1.00. Cơ chế: lỗi "của model" chỉ còn ảnh hưởng khi model còn quyền quyết con số. Dù vậy CI vẫn là [0.91, 1.00], nên không được nói là 100% ngoài thực tế.
  - **Dự đoán 5 (nhãn nhiều nhất là SENSE do B1, sửa trước): đúng.** SENSE 42/68 lượt (13 ca `spoken_zero` + 1 ca tự sửa lời), `first_fix = SENSE` (42/1). Sửa B1 cứu 4 ca ngay nhưng làm lộ lỗi phía sau (KNOW 6 → 15, DECIDE 11 → 24, ACT 0 → 3), đúng như cảnh báo "bảng nhãn chỉ đếm phần hỏng đầu tiên".
