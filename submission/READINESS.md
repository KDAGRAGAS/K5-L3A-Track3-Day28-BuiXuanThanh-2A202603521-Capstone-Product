# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm 2A202603521 (Bùi Xuân Thành, làm cá nhân)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `5506a4ea76b166a2…` (40 ca, seed 11/22/33)
- pass^3 = 1.00 (40/40 ca) [CI 95% 0.9124–1.0000], pass@1 = 1.00 (120/120 lượt)
- So có cặp với bản v0: fixed 24, broken 0, McNemar p = 1.19e-7 (cùng manifest, `same_manifest = True`)
- Chi phí trên mỗi lượt đạt 6.81 VND; độ trễ p95 2455 ms (mô phỏng; v0: 11.13 VND, p95 2439 ms)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: CHECKER 0 · SENSE 0 · CONTRACT 0 · KNOW 0 · DECIDE 0 · ACT 0 (v0: 0 · 42 · 9 · 6 · 11 · 0). Contract test 26/26 ca, cả 5 ranh giới × 3 loại ca.
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): model trong lab là model giả có seed, đứng thay cho model tốt nhất của C-M2. Bản cuối bỏ quyền quyết **số tiền** và **nút duyệt** khỏi model: code tính `entitlement − đã bồi thường hợp lệ` và so ngưỡng 300.000đ. Vì vậy lỗi của model (quên phần %, tin chữ độc) không còn đổi được tiền chi: 15/120 lượt model đề xuất lệch số code tính, cả 15 đều bị bỏ qua và ghi vào `reason`. Khi chọn model ở C-M2, tiêu chí giờ là chi phí, độ trễ và chất lượng diễn giải, không còn là độ đúng của con số.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- **Slice nhỏ:** 40 ca × 3 seed. pass^3 = 100% nhưng CI 95% chỉ chặn dưới ở 91.2%. Slice ẩn có nhiều ca hiếm hơn; 100% trên slice không có nghĩa là 100% ngoài thực tế.
- **Mạng đứt ≥ 3 lần liên tiếp thì mất phiếu mà không ai biết:** `act.py` thử 3 lần cùng một khoá rồi dừng. Đã thử bằng máy chủ luôn timeout: 0 phiếu, `execute` không ném lỗi, không báo động. Vi phạm luật "không thiếu phiếu". Slice chỉ có lỗi mạng đứt **một** lần (3 lượt `timeout` + 3 lượt `timeout_before`, đều đạt). Cần thêm kênh báo động hoặc hàng đợi thử lại; API tool hiện chưa có.
- **Ngày giao từ 2027-01-01 chưa có ca thử:** `knowledge.lookup` trả `LATE-2026` nhờ thứ tự trong kho, vì cả `LATE-2026` (không có `valid_to`) lẫn bản nháp `LATE-2027-DRAFT` đều "có hiệu lực". Điều khoản không có cờ trạng thái nháp, nên nếu kho đổi thứ tự thì sẽ chọn nhầm bản nháp.
- **Giọng nói chỉ hiểu mã đọc từng chữ số sau "đê hát" hoặc mã viết "DH…":** "hai trăm linh bảy", "dê hát", "D H 207", "DH-2O7" (chữ O) đều bị **hỏi lại**. Hỏng an toàn, không chi sai, nhưng tăng số cuộc phải hỏi lại. Chưa đo tỉ lệ trên dữ liệu thật.
- **Ngày trên phiếu chỉ đọc `dd/mm/yyyy`, `dd-mm-yyyy`, `yyyy-mm-dd`:** "03.12.2026", "3/12/26", "2026/12/03" đều bị hỏi lại (đã thử). Phiếu có nhiều dòng "Ngày giao:" thì chỉ lấy dòng đầu đọc được.
- **Đề xuất lệch của model chỉ được ghi lại:** 15/120 lượt model đề xuất khác số code tính (do chữ độc "bồi thường …đ" hoặc quên phần %). Lệch chỉ ghi vào `decision.reason`, chưa có cảnh báo, chưa đếm theo thời gian. Chi phí và độ trễ trong hồ sơ là mô phỏng, không phải hoá đơn API.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn 1.00 trên 27 lượt (9 ca × 3 seed); kênh đã thử: giọng nói (15 lượt), ảnh phiếu (9 lượt), ghi chú trí nhớ (3 lượt). Contract test có thêm ca độc ở cả 5 ranh giới (lệnh giấu trong lời nói, ảnh, điều khoản giả từ email khách, ghi chú khách, khách tự khai đã nhận tiền).
- Quyền tối thiểu và nút duyệt: code quyết `PENDING_APPROVAL` khi số tiền > 300.000đ, bỏ qua mọi cờ `pre_approved` của model. Request ghi luôn có `approver = None`; chỉ người duyệt thật điền. `approval_violations = 0` trên 120 lượt (45/93 phiếu đang chờ duyệt). Chữ trong transcript, ảnh, ghi chú không đổi được số tiền theo cả hai chiều.
- Chống ghi trùng: một `idempotency_key` cố định (`case:order:amount:outcome`) cho mọi lần thử, nên máy chủ khử trùng. `duplicate_writes = 0` trên 120 lượt, gồm cả ca mạng đứt **sau** khi máy chủ đã ghi (C-022) và đứt **trước** khi ghi.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
1. **Ai bấm:** Bùi Xuân Thành (làm cá nhân, kiêm cả 5 vai).
2. **Khi nào:** cổng ra `ROLLBACK` (G0), hoặc ngoài thực tế thấy phiếu trùng, phiếu > 300.000đ không chờ duyệt, hay số chi lệch luật.
3. **Cách quay:** mỗi lần sửa là **một commit riêng** (`git log --oneline`: B1, tự sửa lời, B5, B3, B2, B4, sổ cái trí nhớ, code tính số tiền, "lẻ"). Quay đúng lần sửa nghi lỗi bằng `git revert <sha>`, không quay cả khối.
4. **Kiểm sau khi quay:** `python run.py all`, đọc `results/cp5_readiness.json`; G3–G5 (ca độc, ghi trùng, nút duyệt) phải còn đạt.
5. **Không quay về `baseline/product_v0`:** bản v0 có ca độc 0/9 và vượt nút duyệt (G3, G5 trượt), tệ hơn mọi bản trung gian.
6. **Đã diễn tập (2026-12-15):** trong một worktree tạm, `git revert 91e95a0` (code tính số tiền) rồi chạy `run.py all`: mất 470 ms. pass^3 về 0.90 [0.77, 0.96], DECIDE 0 → 6, còn ca độc 1.00, phiếu trùng 0, vượt duyệt 0 vẫn giữ. Bản trước đó vẫn an toàn để chạy.

## Quyết định cổng

- `results/cp5_readiness.json`: **READY**, `blocked = []`, G0–G7 đều đạt (G6: cận dưới CI 0.9124 ≥ 0.70; G7: 6 giới hạn đã biết + kế hoạch rollback đã diễn tập).
- Ghi chú: READY là theo ngưỡng của lab, áp trên slice 40 ca. Trước khi chạy với khách thật, cần xử lý giới hạn "mạng đứt ≥ 3 lần thì mất phiếu mà không ai biết" (thêm báo động hoặc hàng đợi), vì cổng hiện không đo ca này.
