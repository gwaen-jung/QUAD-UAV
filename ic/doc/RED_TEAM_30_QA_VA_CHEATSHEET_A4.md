# 🛡️ RED-TEAM JURY DEFENSE — 30 CÂU HỎI PHẢN BIỆN & CHEAT-SHEET A4

**Đội:** FPOLY UAV — Chip điều khiển bay PID 3 trục `spi_pid_wrapper` / `pid_ctrl` (Sky130A, Cấu hình B)
**Nguồn số liệu:** `rtl/*.v`, `rtl/pid_params.vh`, `tb/*.v`, `03_.../*/metrics.json`, `summary.rpt`, `power.rpt`, `clock.rpt`, `BAO_CAO_THIET_KE_VAT_LY_SKY130.md`, `model_fixed_point_report.md`. Mọi con số dưới đây đều đối chiếu trực tiếp từ các file đó.

**Quy ước mỗi câu:** 🎯 *Ý đồ bẫy* → 🗣️ *Trả lời mẫu (30–45 giây)* → 🔁 *Dự phòng nếu bị truy tiếp*. Người trả lời: **TV1** (Hệ thống/Ứng dụng, Nguyễn Trung), **TV2** (RTL/Vi kiến trúc/Signoff), **TV3** (Kiểm định/Demo).

> ⚠️ **Nguyên tắc vàng khi bị hỏi:** Câu nào chưa có số đo thật (VCD power, coverage, pad ring), hãy **nói thẳng là chưa đo và nêu kế hoạch**. Đừng chống chế. Giám khảo Signoff bắt bịa số rất nhanh, nói thật thì được điểm cao hơn.

---

## NHÓM 1 — GIÁM KHẢO 1: KIẾN TRÚC SỐ & ĐIỀU KHIỂN HỌC (10 câu)

### Câu 1. Cấu hình B lệch tối đa 4 µs so với MCU, 14,14% chu kỳ có lệch. Sao các em dám nói vòng kín không mất ổn định? — **TV2**
🎯 Ép nhóm thừa nhận "chip không giống thuật toán đã bay thử".
🗣️ Thưa thầy/cô, đúng là Cấu hình B lệch tối đa **4 µs** lệnh motor, RMS **0,396 µs**, và **14,14%** chu kỳ có lệch. Nhưng tiêu chí đúng cho điều khiển là quỹ đạo bay, không phải từng µs. Nhóm mô phỏng vòng kín trên mô hình drone. Ở bước roll 0 → 20° → −10°, góc lệch tối đa chỉ **0,1104°**. Khi hover có gió, lệch RMS **0,0233°**. Cả hai đều nhỏ hơn nhiều nhiễu góc IMU khoảng **0,3°**. Sai số lượng tử ở đây là nhiễu cộng, bị chặn và không tích lũy, vì khâu I có anti-windup và ACC_LIM. Nó không làm thay đổi cực của hệ.
🔁 Nếu Hội đồng cần "khớp MCU" tuyệt đối thì có **Cấu hình A** (`fe=10 wk=13 fa=13 fd=4 fu=9`): lệch tối đa **1 µs**, **0,706%** chu kỳ, góc lệch tối đa **0,0131°**. Ngay cả cấu hình dư bit cũng lệch 0,619% chu kỳ vì phép cắt về 0 tại ranh giới số nguyên, nên không thể khớp float 100%.

### Câu 2. Hệ số `ALPHA = 51` nghĩa là gì? Vì sao không phải 0,2 chính xác? — **TV2**
🎯 Kiểm tra hiểu Q-format.
🗣️ `ALPHA = 51` là `0,2 × 2^FA` với `FA = 8`, tức `51/256 = 0,19922`. Số 0,2 = 1/5 là phân số nhị phân vô hạn tuần hoàn (`0,00110011…`), nên phải cắt. Báo cáo quét bit cho thấy chỉ riêng `fa` cần **≥ 12 bit** mới khớp MCU khi giữ alpha = 0,2.
🔁 Đề xuất của nhóm là đổi alpha thành **13/64 = 0,203125** trên cả MCU lẫn chip. Khi đó chỉ cần **fa = 6** là đạt (lệch max 1 µs, 0,562% chu kỳ). Đổi này cần bay thử lại trên firmware, nhóm chưa làm.

### Câu 3. Chứng minh đúng 20 chu kỳ clock. Tính từ đâu đến đâu? — **TV2**
🎯 Bẫy "đếm sai số trạng thái".
🗣️ FSM có **8 trạng thái**: `S_IDLE, S_LOAD, S_FILT, S_P, S_I, S_D, S_SAT, S_MIX`. Ở chu kỳ 1, `S_IDLE` chốt đầu vào khi có `sample_valid`. Mỗi trục đi qua 6 trạng thái `LOAD→FILT→P→I→D→SAT`, 3 trục là **18 chu kỳ**. Chu kỳ cuối `S_MIX` tính 4 motor và bật `out_valid`. Tổng **20 chu kỳ = 2,0 µs @ 10 MHz**. Testbench `tb_pid_ctrl.v` đo độ trễ thực từng mẫu (`max_lat`) bằng vòng `while (out_valid !== 1)`.
🔁 Nếu `armed = 0` hoặc `throttle ≤ 1000` thì nhánh `gated_in` trả `m1..m4 = 1000` ngay trong `S_IDLE`, tức **1 chu kỳ**, và giữ nguyên trạng thái PID.

### Câu 4. Anti-windup của các em là clamping hay back-calculation? Có khớp code C không? — **TV3**
🎯 Bẫy về thứ tự cập nhật tích phân.
🗣️ Đây là **conditional integration (clamping)**, khớp từng bit với code C. Ở `S_LOAD`, mạch tính sẵn `accraw_w = A + e` và dùng nó cho khâu I. Đến `S_SAT`, chỉ khi `!u_hi && !u_lo` mạch mới ghi `acc_r <= clamp(accraw_w, ±ACC_LIM)`. Đây chính là hành vi "cộng trước, bão hòa thì hoàn tác" của firmware. `ACC_LIM = 2.560.000 = (100/dt)·2^FE`.
🔁 Kịch bản `ket_bao_hoa` (1.600 mẫu) chủ động ép `u'` vượt ±250 để đi vào nhánh này, và 16.000/16.000 mẫu vẫn khớp bit-exact.

### Câu 5. Chọn 3-FF synchronizer cho SCLK/CS nhưng MOSI chỉ 2-FF. Có phải sơ suất? — **TV2**
🎯 Bẫy CDC.
🗣️ Không phải sơ suất, đó là cân chỉnh độ trễ. Cạnh SCLK được phát hiện bằng `sclk_sync[2:1] == 2'b01`, nghĩa là tại thời điểm `sclk_sync[1]` vừa lên 1, tức 2 tầng sau chân. `mosi_sync[1]` cũng trễ đúng 2 tầng, nên bit MOSI được lấy mẫu đúng pha với cạnh lên SCLK đã đồng bộ. Tầng thứ 3 của SCLK/CS chỉ dùng để làm bộ phát hiện cạnh.
🔁 Testbench đã kiểm ở tỉ lệ `f_clk = 8 × f_SCLK` (4 chu kỳ clk mỗi nửa chu kỳ SCLK). Ở clk 10 MHz, tỉ lệ đó cho SCLK ≈ **1,25 MHz**. Tỉ lệ nhỏ hơn chưa được kiểm.

### Câu 6. Khung SPI ghi các trường 22 bit nhưng `W_IN = 18`. Bit nào được dùng? — **TV2**
🎯 Giám khảo đọc RTL và thấy chú thích lệch code.
🗣️ Chú thích 22 bit là cho Cấu hình A (`W_IN = 22`). Ở Cấu hình B, RTL cắt `rx_shift[178 -: W_IN]`, tức lấy **18 bit cao** của mỗi khe 22 bit. Testbench đóng gói đúng y như vậy, nên khớp bit-exact. Firmware ESP32 chỉ cần căn trái giá trị Q.6 vào khe 22 bit. Thiết kế giữ khung cố định 192 bit để dùng chung cho cả hai cấu hình.
🔁 Nhóm thừa nhận chú thích đầu file (và chú thích "7 chân" ở đầu `spi_pid_wrapper.v`) chưa được cập nhật, sẽ sửa trong bản chung kết.

### Câu 7. Điều kiện `frame_done` là `bit_cnt >= 145`. Khung ngắn 150 bit có bị nhận nhầm không? — **TV2**
🎯 Câu bẫy thật, có trong RTL.
🗣️ Thầy/cô nhận xét đúng. Với ngưỡng `>= 145`, một khung bị cắt ngắn vẫn kích `sample_valid`, và vì `rx_shift` dịch từ LSB nên các trường sẽ bị lệch vị trí. Ở chế độ hoạt động bình thường, ESP32 luôn gửi đủ **192 bit**, và testbench chỉ kiểm khung đủ 192 bit. Cách sửa là đổi điều kiện thành `bit_cnt == 8'd192`, đồng thời dùng 46 bit dự trữ `[45:0]` làm CRC để từ chối khung lỗi.
🔁 Việc sửa này tốn khoảng 1 bộ so sánh 8 bit và không ảnh hưởng timing (slack còn hơn 68 ns), nhóm đưa vào kế hoạch chung kết.

### Câu 8. Độ trễ thật từ lúc IMU có mẫu đến lúc motor có lệnh là bao nhiêu? Chắc không phải 2 µs? — **TV2**
🎯 Bẫy "chỉ khoe lõi, giấu bus".
🗣️ Đúng vậy, **2,0 µs là thời gian tính của lõi**. Đường đi end-to-end còn có khung SPI 192 bit. Ở clk 10 MHz với SCLK ≈ 1,25 MHz, một khung mất khoảng **154 µs**, cộng vài chu kỳ đồng bộ. Kết quả của mẫu *n* được đọc ra MISO ở khung kế tiếp. Tổng vẫn chỉ chiếm khoảng **6%** chu kỳ 2.500 µs ở 400 Hz, nên không ảnh hưởng vòng điều khiển.
🔁 Muốn giảm thì tăng clk lõi: STA cho phép tới **65,93 MHz** ở góc TT, và SCLK tăng theo tỉ lệ. Cũng có thể rút khung chỉ còn ~146 bit hữu ích.

### Câu 9. Đường găng nằm ở đâu? Muốn chạy >200 MHz thì làm thế nào? — **TV2**
🎯 Kiểm tra đọc báo cáo STA.
🗣️ Đường dài nhất là **bộ nhân dùng chung `W_MA × W_MB = 11×23 → 34 bit`**, nối tiếp bộ làm tròn ½ LSB, dịch `>>>` rồi bộ cộng `P+I+D`. Ở góc xấu nhất `max_ss_100C_1v60`, slack reg-to-reg là **+68,74 ns** trên chu kỳ 100 ns, tức path khoảng 31,26 ns, nên **f_max ≈ 31,99 MHz**. Ở TT là **65,93 MHz**, ở FF −40°C là **107,69 MHz**.
🔁 Để vượt 200 MHz cần pipeline bộ nhân (2–3 tầng). Lịch FSM sẽ dài thêm vài chu kỳ mỗi trục, nhưng vẫn rất nhỏ so với 2.500 µs.

### Câu 10. Vì sao Yaw `KI = KD = 0` mà vẫn tốn chu kỳ `S_I`, `S_D`? — **TV1**
🎯 Hỏi về lãng phí chu kỳ.
🗣️ Trục Yaw chạy **Rate Mode**: phản hồi là `gz` (°/s) và firmware gốc đặt `Ki = Kd = 0` cho yaw. Chip giữ lịch cố định 6 chu kỳ mỗi trục để FSM đơn giản và độ trễ luôn **xác định (deterministic)**, đúng 20 chu kỳ. Bỏ 2 chu kỳ chỉ tiết kiệm 0,2 µs trong 2.500 µs, nhưng làm tăng logic điều khiển.
🔁 Vì hệ số là tham số `pid_params.vh`, nếu phi công muốn chế độ yaw khác thì chỉ cần sinh lại, không phải sửa RTL.

---

## NHÓM 2 — GIÁM KHẢO 2: KỸ SƯ FOUNDRY SIGNOFF (10 câu)

### Câu 11. 🔴 BẪY (b): `pid_ctrl` báo 13,51 mW mà `spi_pid_wrapper` (chứa chính lõi đó) chỉ 0,742 mW? — **TV2**
🎯 Bắt mâu thuẫn số liệu.
🗣️ Cả hai con số đều là **ước lượng vectorless** của OpenSTA, không phải đo bằng vector. Với `pid_ctrl` đứng riêng, công cụ gán hoạt động mặc định cho **119 chân đầu vào dữ liệu song song** (11 bit ga + 6 × 18 bit góc/setpoint). Các chân này đi thẳng vào bộ trừ và bộ nhân, nên phần tổ hợp lên tới **12,55 mW**, chiếm **94,5%** tổng (`power.rpt`). Trong `spi_pid_wrapper` thì các đầu vào lõi đến từ thanh ghi `rx_shift`, mà thanh ghi này chỉ đổi khi có cạnh SCLK. Hoạt động lan truyền thấp hơn nhiều, nên tổng là **0,7424 mW** (`metrics.json: power__total`).
🔁 Nhóm thừa nhận cả hai số chưa phải công suất thật. Bước đúng là **gate-level sim với netlist sau PnR, xuất VCD và nạp `read_vcd` vào OpenSTA**. Việc này có trong kế hoạch (Mission 2) và **chưa thực hiện**.

### Câu 12. 0,7424 mW đo ở góc nào? Sao `power.rpt` lại ghi 0,7268 mW? — **TV2**
🎯 Soi độ nhất quán giữa các file báo cáo.
🗣️ `power.rpt` trong gói là báo cáo góc **`min_ff_n40C_1v95`**: Internal 0,5579 mW + Switching 0,1688 mW + Leakage 169,4 nW = **0,7268 mW**. Còn số **0,7424 mW** là trường `power__total` tổng hợp trong `metrics.json` (Switching 0,1844 mW). Hai số cùng thuộc nhóm góc FF 1,95 V, nhưng khác biến thể ký sinh (min/nom). Nhóm chọn số lớn hơn là **0,7424 mW** để tính FoM, tức là phương án bảo thủ.
🔁 Chênh lệch khoảng 2%, nên FoM vẫn ≈ 1,45–1,49 nJ/loop và kết luận không đổi.

### Câu 13. 🔴 BẪY: Công suất trung bình 0,76 µW ở 400 Hz đúng không, khi clock 10 MHz vẫn chạy liên tục? — **TV2**
🎯 Đòn hiểm nhất về công suất.
🗣️ Thầy/cô hỏi trúng điểm yếu. Con số **0,76 µW** giả định chip **ngừng clock** trong 99,92% thời gian nghỉ. Thiết kế hiện tại **chưa có clock gating**. Theo `power.rpt`, phần **Sequential (55,6%) + Clock tree (39,5%) ≈ 0,69 mW**, và phần này vẫn tiêu hao khi FSM nằm ở `S_IDLE` nếu clk vẫn chạy. Vì vậy công suất thực tế khi clk chạy liên tục sẽ gần mức ~0,7 mW, không phải µW. Chỉ số **1,485 nJ/loop** vẫn đúng với định nghĩa là năng lượng cho phần tính toán.
🔁 Có hai lộ trình. (1) Chèn **ICG (integrated clock gating)** cho lõi `pid_ctrl`, chỉ mở clock 20 chu kỳ sau mỗi `sample_valid`. Khối SPI front-end nhỏ vẫn chạy. (2) Hạ clk xuống mức tối thiểu cần cho SPI. Cả hai phải được xác nhận bằng VCD power.

### Câu 14. 🔴 BẪY (d): `max_slew` có 1.417–1.419 vi phạm ở góc SS mà WNS vẫn bằng 0? — **TV2**
🎯 Bắt nhóm nhầm giữa vi phạm DRV và vi phạm timing.
🗣️ Đây là vi phạm **DRV (design rule về điện)**, không phải vi phạm timing. Số đúng là **1.417** với `spi_pid_wrapper` và **1.419** với `pid_ctrl`, đều tập trung ở `max_ss_100C_1v60`. Ở góc FF thì là **0** (`min_ff`). Ở 1,60 V và 100°C, transistor yếu nên chuyển mạch chậm và vượt ngưỡng `max_transition` của thư viện. Nhưng chu kỳ 100 ns rất rộng nên setup slack vẫn **+68,74 ns**, WNS = TNS = 0. Ngoài ra còn `max_cap` (**6** / **4**) và `max_fanout` (**29** / **5**).
🔁 Rủi ro thật là sai số mô hình timing khi slew nằm ngoài bảng liberty, cùng với độ bền điện. Cách xử lý: đặt `MAX_TRANSITION_CONSTRAINT` / `MAX_FANOUT_CONSTRAINT` chặt hơn, bật resizer sửa DRV cho cả các góc SS, có thể hạ `FP_CORE_UTIL`. Nhóm chưa chạy lại, nên **không khẳng định 0 vi phạm**.

### Câu 15. 🔴 BẪY (c): "8 chân tín hiệu" đã gồm vòng pad I/O chưa, hay chỉ là core? — **TV2**
🎯 Bắt lỗi "chip hoàn chỉnh".
🗣️ Đây là **core-only (macro cứng)**: `metrics.json` ghi `design__instance__count__padcells = 0`. Die **408,51 × 419,23 µm** là của lõi logic cộng PDN, chưa có pad ring, ESD hay bond pad. "8 chân" là số cổng tín hiệu ở biên macro (`floorplan__design__io = 8`, cộng `VPWR/VGND` thành `design__io = 10`).
🔁 Để tape-out thật, macro này được đặt vào **khung harness MPW Sky130** (vùng user project có pad GPIO dựng sẵn), hoặc bọc bằng pad của thư viện `sky130_fd_io`. Vì chỉ có 8 tín hiệu nên chip không còn bị pad-limited như bản 200 chân, và đó chính là lý do làm wrapper.

### Câu 16. GE = 22.459 có tính cả buffer sửa timing và hold không? — **TV2**
🎯 Soi cách quy đổi diện tích.
🗣️ Có. GE = **diện tích stdcell 84.300,9 µm² / 3,7536 µm²** (NAND2_1). Con số này gồm cả **1.712** buffer sửa timing (16.384,5 µm²) và các buffer hold. Không tính filler (73.530,5 µm²) và tap cell. `pid_ctrl` tương ứng là 68.140,4 µm² → **18.153 GE**.
🔁 Muốn so sánh công bằng với bài báo, nhóm nên báo thêm GE sau tổng hợp (trước PnR). Số đó chưa có trong gói hiện tại.

### Câu 17. Vì sao có 1.029 hold buffer trong một thiết kế chạy 10 MHz? — **TV2**
🎯 Câu rất "foundry".
🗣️ `metrics.json` ghi `design__instance__count__setup_buffer = 0`, `hold_buffer = 1029` cho wrapper (**604** cho `pid_ctrl`). Hold không phụ thuộc chu kỳ clock mà phụ thuộc độ trễ min giữa các flop cạnh nhau và clock skew (skew worst hold −0,37 ns). Thanh ghi dịch 192 bit (`rx_shift`, `tx_shift`) là chuỗi flop-to-flop trực tiếp, nên rất dễ bị hold. Sau khi sửa, hold slack tệ nhất là **+0,1065 ns** ở `min_ff_n40C_1v95`.
🔁 Nhóm chưa phân tích chi tiết từng đường hold. Đó là việc cần làm để giảm diện tích buffer.

### Câu 18. LVS "match uniquely" là gì? Số device/net cụ thể? — **TV3**
🎯 Kiểm tra hiểu báo cáo.
🗣️ Netgen so netlist trích từ layout với netlist sau tổng hợp, và cả hai tương đương 1-1 về đồ thị. `spi_pid_wrapper`: **7.003 devices / 7.000 nets**. `pid_ctrl`: **5.845 devices / 5.962 nets**. `metrics.json` ghi mọi trường `design__lvs_*_count = 0`. Thêm vào đó Magic DRC = **0**, KLayout DRC = **0**, KLayout XOR = **0**, antenna = **0**.
🔁 Lưu ý cấu hình CI đặt `ERROR_ON_KLAYOUT_DRC: false`, nhưng kết quả thật vẫn là 0 lỗi. Có thể mở `drc.klayout.json` cho Hội đồng xem.

### Câu 19. Có 527 lint warning. Vậy RTL có "sạch" không? — **TV3**
🎯 Bẫy tuyên bố "0 warning".
🗣️ Lint error = **0** và latch suy luận = **0**. Còn `design__lint_warning__count = 527` (wrapper) và **490** (`pid_ctrl`) là cảnh báo của linter trong luồng LibreLane, chủ yếu về độ rộng bit trong biểu thức số học có dấu. Icarus `-Wall` trong demo là một bộ kiểm tra khác. Nhóm **không** tuyên bố 0 warning ở bước tổng hợp.
🔁 Kế hoạch là phân loại các warning và thêm cast độ rộng tường minh.

### Câu 20. Normalize so sánh 130 nm với 180 nm / FPGA 28 nm thế nào? — **TV2**
🎯 Bẫy so sánh táo với cam.
🗣️ Về diện tích, nhóm dùng **GE** vì đơn vị này độc lập công nghệ. Về năng lượng, nhóm dùng quy đổi Dennard: `E_norm = E / (S · U²)`, với `S = L₁/L₂` và `U = V_DD1/V_DD2`. Với FPGA thì không quy đổi trực tiếp được, vì LUT/DSP không phải cổng chuẩn. Nhóm chỉ so sánh định tính.
🔁 Thừa nhận: Dennard scaling không còn đúng hoàn toàn dưới 90 nm, vì rò rỉ không giảm theo tỉ lệ. Quy đổi chỉ mang tính tham khảo.

---

## NHÓM 3 — GIÁM KHẢO 3: ĐÔ THỊ THÔNG MINH & THÀNH PHỐ XANH (10 câu)

### Câu 21. 🔴 BẪY (a): Sao không dùng luôn STM32F4 hay ESP32-S3 có FPU mà phải làm ASIC? — **TV1**
🎯 Đòn "giá trị thực tế".
🗣️ Thưa thầy/cô, với một drone đơn lẻ thì MCU có FPU **hoàn toàn đủ**, nhóm không phủ nhận. Giá trị của chip nằm ở 3 điểm. (1) **Tính xác định**: vòng 400 Hz chạy trên silicon riêng, đúng 20 chu kỳ, không bị ngắt Wi-Fi/RF hay luồng AI làm trễ nhịp. (2) **Tách tầng**: ESP32 lo AI, định vị và truyền thông, còn chip lo "phản xạ cứng". (3) Là **IP tích hợp vào SoC điều khiển bay**, chỉ khoảng 18.153 GE, chứ không bán thành chip rời.
🔁 Nhóm **chưa đo** STM32F4/ESP32-S3 nên không đưa con số so sánh. Mốc đã đo là STM32F103C8 trên drone thật: 118,8 mW × 18,5 µs = **2.197,8 nJ/loop**.

### Câu 22. So 1,485 nJ của lõi 1,8 V với 2.197,8 nJ của cả con MCU 3,3 V (có flash, ngoại vi) có công bằng không? — **TV1/TV2**
🎯 Bẫy so sánh lệch phạm vi.
🗣️ Không công bằng tuyệt đối, và nhóm nói rõ điều đó. Mức **~1.480×** là so **năng lượng cho đúng tác vụ PID 3 trục** giữa một lõi chuyên dụng (đã tính cả SPI wrapper) và một CPU đa năng chạy phần mềm float. Phần chênh lớn đến từ việc phần cứng chuyên dụng không phải nạp lệnh, không cần FPU giả lập và không có overhead của flash.
🔁 Con số này **chưa gồm** pad I/O, ESD hay điện áp I/O 3,3 V, và công suất vẫn là vectorless (xem Câu 11, 13). Vì vậy nhóm trình bày nó như một **giới hạn trên của lợi ích**.

### Câu 23. Thành phố Xanh ở đâu trong con chip này? Định lượng được không? — **TV1**
🎯 Ép nhóm định lượng, không nói khẩu hiệu.
🗣️ Có hai lớp lợi ích. (1) **Năng lượng tính toán vòng điều khiển** giảm từ 2.197,8 nJ xuống 1,485 nJ mỗi vòng. (2) **Gián tiếp**: giải phóng MCU nên có thể dùng MCU nhỏ hơn, giảm nhiệt, kéo dài pin LiPo và bớt rác pin. Các ứng dụng gồm giám sát không khí và đảo nhiệt đô thị, bản đồ cây xanh, kiểm tra pin mặt trời, tuần tra giao thông.
🔁 Thừa nhận: năng lượng điện tử điều khiển chỉ là phần rất nhỏ so với 4 motor brushless. Lợi ích về thời gian bay vì thế nhỏ. Giá trị chính là **độ tin cậy và tính xác định**, giúp drone dịch vụ đô thị an toàn hơn khi bay trên khu dân cư.

### Câu 24. Chi phí làm ASIC so với MCU vài USD, thương mại hóa thế nào? — **TV1**
🎯 Bài toán kinh tế.
🗣️ Đúng là ở số lượng nhỏ, chip rời không thể cạnh tranh về giá với MCU. Lộ trình của nhóm có 3 bước. (1) **IP soft-core** (RTL tham số hóa + golden model + testbench) cấp phép cho nhà làm SoC điều khiển bay. (2) Thử silicon qua **chương trình MPW Sky130** chi phí thấp, dạng shuttle dùng chung. (3) Trước đó, chạy **HIL trên FPGA** để chứng minh bay thật.
🔁 Nhóm chưa có báo giá cụ thể nên không đưa con số chi phí.

### Câu 25. Chưa có silicon, làm sao chứng minh chip điều khiển bay được? — **TV1/TV3**
🎯 Hỏi về bằng chứng bay.
🗣️ Có ba lớp bằng chứng. (1) **Golden model Python** bit-exact với RTL trên **16.000 mẫu, 7 kịch bản**. (2) **Mô phỏng vòng kín** cho thấy lệch góc ≤ 0,11°. (3) Kế hoạch chung kết là nạp RTL lên **FPGA**, nối SPI 4 dây vào mạch bay QUAD-UAV để chạy **Hardware-in-the-Loop**.
🔁 Netlist sau PnR **chưa** được mô phỏng gate-level (đây là Mission 2, chưa làm). Hiện bằng chứng chức năng dừng ở mức RTL.

### Câu 26. Testbench SPI chạy bao nhiêu mẫu? Có đủ 16.000 không? — **TV3**
🎯 Bẫy đọc kỹ testbench.
🗣️ `tb_pid_ctrl.v` chạy đủ **16.000/16.000 mẫu** trực tiếp vào lõi. `tb_spi_pid_wrapper.v` mặc định chạy **100 mẫu đầu** (`+N=100`), mỗi mẫu gồm khung ghi, khung `read_only` và khung `clear` khi đổi kịch bản. Có thể chạy toàn bộ bằng `+N=16000`, nhưng mỗi mẫu cần ~3 khung 192 bit nên thời gian mô phỏng dài hơn.
🔁 Testbench SPI hiện **chưa** kiểm: đổi tốc độ SCLK, khung ngắn (Câu 7), `read_only` không kích PID. Đó là phần bổ sung trong kế hoạch DV (Mission 3).

### Câu 27. Có số đo Code/FSM/Toggle Coverage không, hay chỉ nói "phủ hết"? — **TV3**
🎯 Bẫy "tuyên bố coverage không có báo cáo".
🗣️ Nhóm nói thật: hiện **chưa có báo cáo coverage từ công cụ** (ModelSim/Questa `vcover`). Lập luận phủ hiện tại là **theo thiết kế kịch bản**: 3 trục, bão hòa ±250, anti-windup, disarm, `clear`, kẹp ESC 1000–2000 µs, nhiễu ngẫu nhiên toàn dải.
🔁 Bằng chứng testbench không báo PASS giả là **fault injection**: sửa lệch 1 LSB một mẫu thì testbench báo `FAIL: 1/16000`. Coverage chính thức là việc kế tiếp, khi có ModelSim.

### Câu 28. Nếu SPI bus dùng chung với cảm biến khác thì sao? `spi_miso` khi `cs_n = 1`? — **TV1/TV2**
🎯 Bẫy tích hợp hệ thống.
🗣️ RTL hiện kéo `spi_miso = 0` khi không được chọn, **không tri-state**. Nếu dùng chung bus MISO với thiết bị khác sẽ xảy ra tranh chấp. Trên mạch QUAD-UAV, nhóm dành **một bus SPI riêng** cho chip.
🔁 Ở bản có pad ring, dùng pad hai chiều với `OE = ~cs_n` để MISO thả nổi khi không chọn, chỉ tốn 1 tín hiệu điều khiển.

### Câu 29. Mất kết nối SPI giữa chừng hoặc ESP32 treo, động cơ sẽ ra sao? — **TV1**
🎯 An toàn bay trong đô thị.
🗣️ Chip chỉ cập nhật đầu ra khi nhận đủ khung. Nếu không có khung mới, `m1..m4` **giữ giá trị cuối**, nên **chip không tự failsafe**. Failsafe hiện do firmware lo: ESP32/MCU gửi `armed = 0` thì mọi motor về **1000 µs** ngay trong 1 chu kỳ.
🔁 Đề xuất bổ sung bộ đếm **watchdog phần cứng**: không có `sample_valid` quá N ms thì tự ép motor về 1000 µs. Đây là cải tiến cho chung kết.

### Câu 30. `clear` để làm gì? Có lỗi nào phát hiện trong firmware gốc? — **TV1**
🎯 Kiểm tra nhóm có hiểu hệ thống thật.
🗣️ Khi viết golden model, nhóm phát hiện firmware STM32 lúc disarm chỉ xuất 1000 µs mà **không xóa tích phân và đạo hàm**. Lần arm sau, drone có thể giật vì tích phân cũ còn tồn. Chip có chân `clear` đồng bộ (bit [191] của khung SPI) để xóa sạch `acc_r`, `prev_r`, `dfilt_r`, `mix_r` của 3 trục. Khi `clear = 0` thì chip vẫn giữ tương thích bit-exact với hành vi cũ.
🔁 `clear` chỉ có tác dụng ở `S_IDLE`. Vì khung SPI dài hơn nhiều so với 20 chu kỳ tính, không có trường hợp `clear` rơi vào lúc `busy` trong vận hành bình thường.

---

## 📄 CHEAT-SHEET 1 TRANG A4 (in khổ dọc, cỡ chữ 9–10 pt)

**FPOLY UAV · `spi_pid_wrapper` / `pid_ctrl` · Sky130A `sky130_fd_sc_hd` · LibreLane 3.0.17 · CI Run 46908163394 · Cấu hình B · 10 MHz**

| Hạng mục | `spi_pid_wrapper` (8 tín hiệu + 2 nguồn) | `pid_ctrl` (200 tín hiệu) |
|---|---|---|
| Die / Core | 408,51 × 419,23 µm · **0,171 mm²** / 157.831 µm² (53,41%) | 393,90 × 404,62 µm · **0,159 mm²** / 145.740 µm² (46,75%) |
| Cell / GE / FF | 9.219 · **22.459 GE** · 847 FF | 7.900 · **18.153 GE** · 563 FF |
| Wire / Via | 190.409 µm / 47.706 | 168.042 µm / 39.783 |
| Setup WS (SS) · Hold WS (FF) | **+68,74 ns** · +0,1065 ns · WNS = TNS = 0 (9/9 góc) | +71,84 ns · +0,1066 ns · WNS = 0 |
| f_max SS / TT / FF | **31,99 / 65,93 / 107,69 MHz** | 37,06 / 73,45 / 116,12 MHz |
| Power (vectorless) | **0,7424 mW** (Int 0,5578 · Sw 0,1844 · Leak 169,45 nW) | 13,51 mW (tổ hợp 94,5% do 119 input) |
| DRC / LVS / XOR / Antenna | Magic 0 · KLayout 0 (257 rule) · LVS match 7.003 dev / 7.000 net · XOR 0 · Ant 0 | Magic 0 · KLayout 0 · LVS match 5.845 / 5.962 · XOR 0 · Ant 0 |
| IR drop worst | 0,0514 mV | 1,35 mV |
| DRV còn tồn (max_ss) | slew **1.417** · cap 6 · fanout 29 | slew **1.419** · cap 4 · fanout 5 |
| Pad cell | **0 (core-only)** | 0 |

**Thuật toán & RTL:** FSM 8 trạng thái `IDLE, LOAD, FILT, P, I, D, SAT, MIX` · 1 bộ nhân **11×23 → 34 bit** · **20 chu kỳ = 2,0 µs** · `|u'| ≤ 250` (`U_LIM = 16000`) · `ACC_LIM = 2.560.000` · `ALPHA = 51/256` · MIX_LIM roll/pitch 250, yaw 80 · Q.6 (`W_IN = 18`).
**Cấu hình:** A `fe10 wk13 fa13 fd4 fu9` (14×29b): lệch 1 µs, 0,706%, góc 0,0131° · **B** `fe6 wk10 fa8 fd2 fu6` (11×23b): lệch **4 µs**, 14,14%, góc **0,110° < nhiễu IMU 0,3°** · thanh ghi trạng thái 234 → 192 bit.
**FoM:** 0,7424 mW × 2,0 µs = **1,485 nJ/loop** · STM32F103C8 118,8 mW × 18,5 µs = **2.197,8 nJ** → **~1.480×** · 0,76 µW @ 400 Hz **chỉ khi gate clock** (chưa có).
**SPI:** Mode 0, khung 192 bit, sync 3-FF (SCLK/CS) + 2-FF (MOSI) · clk 10 MHz → SCLK ≈ 1,25 MHz → ~154 µs/khung · MISO trả kết quả mẫu trước.
**Kiểm định:** 16.000/16.000 bit-exact, 7 kịch bản · TB SPI mặc định 100 mẫu · fault injection 1 LSB → FAIL 1/16000 · **chưa có** coverage, gate-level sim, VCD power.

**🚫 KHÔNG NÓI:** 0,9 pJ · 2 triệu lần · ±400 · 7 chân · S_FILT1/2 · "Cấu hình B lệch 0 µs" · "11×21-bit" · "100% coverage đã đo" · "0,76 µW là đo thật".

| Mảng hỏi | Người trả lời chính | Đỡ lời |
|---|---|---|
| UAV, hệ thống, Thành phố Xanh, chi phí, thương mại (Câu 10, 21–25, 28–30) | **TV1** | TV2 |
| Fixed-point, FSM, CDC, SPI, STA, power, signoff (Câu 1–3, 5–9, 11–17, 20) | **TV2** | TV3 |
| Testbench, anti-windup, LVS, lint, coverage, fault injection (Câu 4, 18, 19, 26, 27) | **TV3** | TV2 |
