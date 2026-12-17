# Bộ lọc cổ phiếu Việt Nam

Bộ lọc gồm 3 lớp, dùng dữ liệu của Vietcap (trading.vietcap.com.vn và iq.vietcap.com.vn).

Chạy bằng lệnh: `pip install requests numpy && python3 run.py`. Kết quả tóm tắt in ra màn hình, file chi tiết lưu tại `data/results.json`.

**A. Cơ bản an toàn**
- Không thuộc nhóm bảo hiểm, chứng khoán. Ngân hàng được giữ lại.
- Vốn hóa từ 1.000 tỷ trở lên, giá trị giao dịch trung bình 20 phiên từ 5 tỷ trở lên.
- Nợ vay/VCSH dưới 0,5 (bỏ qua tiêu chí này với ngân hàng).
- ROE trung bình 3 năm từ 15% trở lên, ROE hiện tại từ 10% trở lên.
- Có lãi liên tục 3–5 năm, dòng tiền kinh doanh dương ít nhất 2/3 năm gần nhất.

**B. Định giá**
- P/E thấp hơn trung vị ngành (phân ngành ICB cấp 2).
- P/B thấp hơn trung vị ngành, hoặc P/B÷ROE thấp hơn trung vị ngành.
- HOẶC: cả P/E và P/B đều thấp hơn trung vị 5 năm (20 quý) của chính mã đó.

**C. Mô hình giá**
- Giảm từ 25% trở lên so với đỉnh, MA50 dốc xuống.
- Tạo đáy cách hiện tại 15–150 phiên.
- Đảo chiều: vượt MA50 với khối lượng từ 1,5 lần trung bình 20 phiên trở lên, MA10 cắt lên MA50, hồi từ đáy 15% trở lên.
- Tích lũy: ít nhất 60% số phiên kể từ cú vượt đóng cửa trên MA50.
- Về vùng mua: giá cách MA50 trong khoảng −3% đến +5%, thấp hơn đỉnh hồi từ 5% trở lên.
- Giữ đáy: giá cao hơn đáy từ 8% trở lên, MA50 không còn dốc xuống.
- Cạn cung: khối lượng trung bình 10 phiên gần nhất dưới 0,9 lần khối lượng nhịp tăng.

Các ngưỡng chỉnh ở đầu file `screen.py`.

Đây là công cụ sàng lọc, không phải khuyến nghị đầu tư.

**Cột Wyckoff (chỉ là gợi ý)**
Bộ dò ghi giai đoạn A–E hiện tại và sự kiện gần nhất: SC, AR, ST, Spring, SOS, LPS, SOW, hấp thụ. Logic nằm trong file `wyckoff.py`.

Mã được đánh dấu ✅ khi thỏa một trong hai trường hợp:
- Giai đoạn D có điểm LPS: giá đang chỉnh về cạnh trên nền cũ hoặc về MA50, khối lượng thấp, trong vòng 60 phiên kể từ cú bứt lên (SOS) đầu tiên, và MA50 không dốc xuống mạnh.
- Giai đoạn C có Spring trong 10 phiên gần nhất và giá vẫn giữ trên nền.

Báo cáo cũng liệt kê riêng các mã đạt lớp cơ bản, chưa đạt định giá nhưng có ✅.

**Tin tức (30 ngày) và giao dịch nội bộ (60 ngày)**
Script `news.py` lấy tiêu đề tin cho các mã có trong báo cáo, rồi tự gắn nhãn theo từ khóa: ⚠️ pháp lý, 🔴 tiêu cực, 🟢 tích cực, 📌 sự kiện. Nhãn chỉ để biết cần đọc kỹ mã nào, không dùng để kết luận.

Script còn ghi file `data/highlights.json` gồm tối đa 3 mã nổi bật trong ngày. Lần chạy theo lịch sẽ:
1. Đọc file `highlights.json`.
2. Viết tóm tắt "câu chuyện" cho các mã đó vào `data/stories.json`.
3. Chạy `python3 run.py <thư_mục_dữ_liệu> --render-only` để đưa phần tóm tắt vào `report.html`.
