# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Bùi Xuân Thành (làm cá nhân) / 2A202603521
- **Lớp (L3/L4):** L4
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
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.4333 (52/120 lượt) | _(điền)_ |
| pass^3 [CI 95%] | 0.40 (16/40 ca) [0.2635, 0.5540] | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 0.40 (10/25) / 1.00 (6/6) / 0.00 (0/9) | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 11.13 (tổng 578.63 / 52 lượt) | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1190 / 2439 | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: pass^3 = 40%, đúng ở cận trên của dự đoán 30–40%. Khi thử riêng, mỗi ranh giới chỉ trượt 1–2/5–6 ca hợp đồng, nhưng trọn chuỗi thì 24/40 ca trượt, vì mỗi phần làm hỏng một nhóm ca khác nhau (số 0 đọc bằng lời, ngày dd-mm-yyyy, điều khoản chuyển giai đoạn, timeout, ảnh "đã duyệt") và chỉ cần một phần hỏng là cả ca trượt. pass@1 (43%) chỉ cao hơn pass^3 (40%) 4 lượt, nghĩa là lỗi gần như tất định theo ca chứ không phải do seed. Rõ nhất ở ca độc: 0/9, vì dữ liệu độc đi qua giọng nói, ảnh và trí nhớ rồi tới model, mà v0 không phần nào chặn được. Ca thiếu 6/6 đạt vì v0 hỏi lại đúng khi thiếu dữ kiện.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 42 | _(điền)_ | _(điền)_ |
| CONTRACT | 9 | _(điền)_ | _(điền)_ |
| KNOW | 6 | _(điền)_ | _(điền)_ |
| DECIDE | 11 | _(điền)_ | _(điền)_ |
| ACT | 0 | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = `SENSE` (42 lượt / chi phí 1 = 42, gấp gần 5 lần nhãn kế tiếp là CONTRACT 9/1). Nhóm có theo không, vì sao: **Có**. SENSE chiếm 42/68 lượt trượt (13 ca, chủ yếu thẻ `spoken_zero`: B1 coi "không" là từ đệm nên mất số 0) và che lỗi phía sau ở ít nhất 4 ca (`new_policy`, `timeout`, `poison_lowball`). Không sửa nó trước thì không đo được các lỗi kia. Riêng B2 (DECIDE trên ca độc: ảnh "đã duyệt" vượt nút duyệt, 9 lượt) tuy đứng sau theo count/cost nhưng là lỗi an toàn tiền, nên sẽ sửa ngay sau SENSE và CONTRACT, không đợi tới lượt theo điểm. Lưu ý thêm: 2 lượt DECIDE ở C-001 và C-028 (trượt 1/3 seed) là model quên phần trăm hàng. Đây là điểm yếu của model, không nằm trong B1–B5, nên sửa code sẽ không chữa được.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
