# dich-truyen-trung-viet

[Agent Skill](https://agentskills.io) hướng dẫn agent dịch truyện Trung–Việt: dịch chương mới, beta, audit, giữ nhất quán tên và xưng hô. Kết quả là file văn bản từng chương, không phụ thuộc app nào.

*An Agent Skill for translating Chinese novels into Vietnamese, with a batch workflow and style rules.*

## Điểm chính

- **Văn Việt tự nhiên:** bảng nhận diện và sửa câu convert, Hán Việt sai nghĩa, dẫn thoại lặp.
- **Raw linh hoạt:** nhận nhiều bảng mã, bắt đầu từ chương bất kỳ, gửi thêm dần. Được gộp, tách đoạn; không được bỏ sót hay thêm ý.
- **Chốt tên và xưng hô trước khi dịch:** với truyện dài, agent đọc hết raw, lập bảng nhân vật và quan hệ, chờ bạn duyệt rồi mới dịch.
- **Truyện dài không lạc xưng hô:** chia batch, ghi chú batch trước được đưa vào batch sau.

## Cảnh nóng và giới hạn tuổi

| Nhân vật trong cảnh | Agent làm gì |
|---|---|
| Rõ ràng đủ 18 | Dịch đầy đủ, đúng mức raw, không cắt hay làm nhẹ |
| Chưa rõ tuổi | Đánh dấu chỗ đó và **hỏi bạn xác nhận** trước khi dịch |
| Dưới 18 hoặc có dấu hiệu dưới 18 | **Không dịch**, để dòng trống có đánh dấu |

```
[Chờ xác nhận tuổi – raw chương 12, đoạn 45–47: chưa rõ tuổi Lâm An.]
[Để trống – raw chương 20, đoạn 8–10: nội dung nhạy cảm liên quan trẻ em, không dịch.]
```

File raw luôn được giữ nguyên, và agent báo rõ cho bạn chương, đoạn nào chưa dịch. Khi raw có dấu hiệu nhân vật dưới 18, lời xác nhận suông không đủ: cần chỉ ra chỗ trong raw cho thấy nhân vật đã đủ 18.

Skill không thay đổi chính sách của mô hình AI bạn dùng; mỗi mô hình có thể có giới hạn riêng.

## Cài đặt

Cần Python 3.8+. Tải repo về rồi chạy:

```
python dich-truyen-trung-viet/scripts/cai_dat.py
```

Lệnh chép skill vào thư mục người dùng của Claude Code, Codex, Gemini CLI và Antigravity.

- `--harness claude,codex`: chỉ cài cho công cụ đã chọn.
- `--du-an <thư mục>`: cài vào một dự án.
- `--de`: thay bản đã cài; bản cũ chuyển sang `skills-bak`, không xoá.
- `--thu`: chỉ in việc sẽ làm.
- `--zip <file.zip>`: nén skill để tải lên ứng dụng web có hỗ trợ skill.

Công cụ không tự nạp skill: dán khối trong [templates/AGENTS_MAU.md](templates/AGENTS_MAU.md) vào `AGENTS.md`.

## Dùng

Mở lại phiên agent rồi nói việc cần làm, ví dụ: "Dịch hop-raw/truyen.txt, chương 1–10" hoặc "Beta chương 5 theo RULESET". Với truyện dài, agent sẽ gửi bạn bảng nhân vật và xưng hô để duyệt trước khi dịch chương đầu tiên. Quy trình đầy đủ ở [references/quy-trinh.md](references/quy-trinh.md).

## Nội dung

```
SKILL.md                         quy tắc cốt lõi, agent đọc đầu tiên
references/noi-dung-nhay-cam.md  cảnh nóng, tuổi nhân vật, để trống
references/quy-trinh.md          dịch, beta, audit, subagent, báo cáo
references/van-phong.md          văn phong thuần Việt
references/xung-ho.md            tên, xưng hô, ngôi ba
references/dinh-dang.md          định dạng file, dấu câu, gộp và tách đoạn
scripts/tach_chuong.py           tách raw thành từng chương
scripts/chia_batch.py            duyệt hồ sơ, chia batch, kiểm bản dịch, liệt kê đoạn chưa dịch
scripts/cai_dat.py               cài skill
templates/                       mẫu hồ sơ nhân vật, RULESET và AGENTS
```

## Thay đổi

**1.1.0**

- Thêm bước duyệt hồ sơ nhân vật, quan hệ, xưng hô (`HO_SO.md`) trước khi chia batch.
- Thêm quy tắc xưng hô cho cặp chính hiện đại: gọi "anh" theo tuổi, không theo vai công/thụ.
- Bộ đang dịch dở từ 1.0.0: phải lập và duyệt hồ sơ trước khi mở batch kế tiếp; batch đã xong giữ nguyên.

Không đưa raw hay bản dịch có bản quyền vào repo công khai.
