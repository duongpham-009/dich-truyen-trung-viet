# Định dạng văn bản

## File chương

- Tên `chuong_NNN.txt`, UTF-8 không BOM. Mỗi đoạn một dòng, giữa các đoạn một dòng trắng.
- Dòng đầu là tiêu đề: `Chương N: Tên chương`, hoặc `Chương N` nếu raw không có tên.
- Số đoạn bản Việt không cần bằng raw. Khi báo cáo vị trí, dùng **số đoạn của raw**: dòng khác rỗng, đếm từ 0 (đoạn 0 là tiêu đề).
- File chương chỉ chứa văn truyện và các dòng đánh dấu ở cuối trang này: không chào hỏi, không Markdown, không báo cáo.

## Gộp và tách đoạn

- Gộp khi raw ngắt vụn một ý thành nhiều dòng mà không có dụng ý. Tách khi một đoạn raw quá dài hoặc có nhiều lượt thoại.
- Giữ câu đứng riêng một dòng khi đó là điểm nhấn hoặc nhịp hài.
- Lời của hai người khác nhau luôn ở hai đoạn.
- Không gộp qua dấu ngắt cảnh, qua chương, hoặc qua dòng để trống.

## Dấu câu

- Không dùng dấu câu CJK (`，。！？：；「」『』《》、——`), không để sót chữ Hán.
- Kiểu ngoặc thoại và dấu lửng theo `RULESET.md`; mặc định `"…"` thẳng và `...`. Một bộ chỉ dùng một kiểu.
- `——` mở đầu lời nói hoặc ý đột ngột: bỏ; tiếng gọi kéo dài: dùng `!`; gạch ngang giữa câu: một `—`, dùng ít.
- Tên sách, phim trong 《》 → ngoặc kép.

## Thành phần đặc biệt

- Dấu ngắt cảnh (`*`, `****`, `---------`, `◆`): giữ.
- Lời tác giả: giữ thành phần riêng `Lời tác giả:`; người dùng bảo bỏ thì bỏ.
- Quảng cáo, địa chỉ web, "mời đọc tiếp" do web chèn: bỏ khỏi bản dịch, báo lại.
- Tin nhắn, bình luận, khung chat: giữ dạng; dịch nick theo `RULESET.md`; emoji dạng chữ `[星星眼]` → `[mắt lấp lánh]`.
- Tiếng Anh trong raw giữ nguyên.
- Ký hiệu che từ (`风.骚`, `□□`, `**`, `丨`): dịch theo nghĩa như chữ thường. Không chắc thì diễn đạt phần chắc chắn và báo.
- Đơn vị theo thói quen Việt: 斤 = nửa cân, 里 = nửa cây số (hiện đại) hoặc dặm (cổ đại).

## Dòng đánh dấu

| Dòng | Ý nghĩa | Xử lý |
|---|---|---|
| `[Để trống – raw chương N, đoạn A–B: nội dung nhạy cảm liên quan trẻ em, không dịch.]` | không dịch, theo `noi-dung-nhay-cam.md` | giữ lại trong bản cuối, báo người dùng |
| `[Chờ xác nhận tuổi – raw chương N, đoạn A–B: chưa rõ tuổi <nhân vật>.]` | cảnh nóng, đang hỏi người dùng | có trả lời thì dịch, hoặc đổi thành dòng để trống |
| `[CHỜ CHỐT]` | chỗ chưa quyết được | xử lý xong trước khi giao |
