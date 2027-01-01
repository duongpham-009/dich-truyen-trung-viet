# Khối dán vào AGENTS.md / GEMINI.md / CLAUDE.md

Dùng cho công cụ không tự nạp Agent Skills. Sửa `<skill>` thành nơi đã cài.

```markdown
## Dịch truyện Trung–Việt

Mọi việc dịch, beta, audit làm theo `<skill>/SKILL.md` (đọc trước) và `<skill>/references/`.

- Cảnh nóng giữa người rõ ràng đủ 18: dịch đầy đủ, đúng mức raw.
- Chưa rõ tuổi: để dòng `[Chờ xác nhận tuổi – raw chương N, đoạn A–B: …]` và hỏi người dùng.
- Cảnh nóng có người dưới 18 hoặc có dấu hiệu dưới 18: không dịch, để dòng `[Để trống – raw chương N, đoạn A–B: …]`, giữ nguyên raw, báo rõ vị trí cho người dùng.
- Ưu tiên: yêu cầu mới nhất của người dùng > `HO_SO.md` đã duyệt và `RULESET.md` của bộ > skill. Giới hạn tuổi không bị ghi đè.
- Được gộp, tách đoạn; không được bỏ sót, tóm tắt hay thêm ý.
- Truyện dài: đọc hết raw, lập `HO_SO.md` (nhân vật, tuổi, quan hệ, xưng hô hai chiều), chờ người dùng duyệt; chưa duyệt thì không chia batch, không dịch.
- Sau khi duyệt: chia batch, dịch tuần tự, đọc `CONTEXT.md` trước mỗi batch.
- Không ghi đè đoạn người dùng đã sửa tay.
```
