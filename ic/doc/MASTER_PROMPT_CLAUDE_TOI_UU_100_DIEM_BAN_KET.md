# 🚀 BỘ NHIỆM VỤ TỐI ƯU & MASTER PROMPTS CHO CLAUDE (MỤC TIÊU 95–100/100 ĐIỂM VÒNG BÁN KẾT)

**Dự án:** Chip điều khiển bay PID 3 trục (`spi_pid_wrapper` / `pid_ctrl`) cho UAV Đô thị Thông minh — Nhóm **FPOLY UAV** (ReShape Lab, FPT Polytechnic Đà Nẵng)  
**Công cụ mục tiêu:** **Claude Code (CLI)** chạy ngay tại thư mục `D:\TRIAD_PROJECT\Projects\QUAD-UAV` hoặc **Claude Opus (Extended Thinking)**  
**Nguyên tắc vàng:** **Không giới hạn token — yêu cầu chất lượng kỹ thuật & thẩm mỹ đạt chuẩn xuất sắc (Championship Tier)**, mọi con số bắt buộc bám sát **Bảng Số liệu Gốc Độc bản (Ground-Truth Lockbox)** bên dưới, tuyệt đối **không bịa số**.

---

## 📌 PHẦN 0: GROUND-TRUTH FACTS LOCKBOX (CLAUDE PHẢI ĐỌC TRƯỚC MỌI MISSION)

Mọi nội dung Claude sinh ra (Word, PDF, RTL, PnR, Coverage, Video, Q&A) **bắt buộc phải khớp 100%** với dữ liệu thực đã kiểm chứng trong repo `D:\TRIAD_PROJECT\Projects\QUAD-UAV`:

1. **Vị trí các file lõi trong repo:**
   - RTL: `ic/rtl/pid_ctrl.v`, `ic/rtl/spi_pid_wrapper.v`, `ic/rtl/pid_params.vh` (Cấu hình B đang active: `FE=6, WK=10, FA=8, FD=2, FU=6`, `W_IN=18`, `W_MA=11`, `W_MB=23`, `W_P=34`, `U_LIM=16000` tương ứng `|u'| ≤ 250`).
   - Mô hình Golden: `ic/model/pid_model.py`, `ic/model/analyze.py`, `ic/model/export_rtl.py`, `ic/model/out/report.md`.
   - Testbench & Sim: `ic/tb/tb_pid_ctrl.v`, `ic/tb/tb_spi_pid_wrapper.v`, `ic/tb/vectors.txt` (`16.000` mẫu, `7` kịch bản bay), ModelSim sẵn có tại `C:\modeltech64_10.6d\win64\vsim.exe`.
   - Physical Design SkyWater 130 nm (`sky130A` / `sky130_fd_sc_hd`, LibreLane `3.0.17`, GitHub Actions Run `46908163394`):
     - `ic/pnr/spi_pid_wrapper/config.json` & `ic/pnr/pid_ctrl/config.json`
     - `ic/pnr/results/sky130A/sky130-spi_pid_wrapper-signoff/` (GDSII `11,76 MB`)
     - `ic/pnr/results/sky130A/sky130-pid_ctrl-signoff/` (GDSII `10,34 MB`)
     - `ic/pnr/BAO_CAO_THIET_KE_VAT_LY_SKY130.md`
   - Tài liệu & Trình chiếu:
     - `ic/doc/build_doc.py` → `FPOLY_UAV_chip_PID_giai_thich.docx` & `.pdf`
     - `ic/doc/build_semifinal_slides.py` → `FPOLY_UAV_Bao_Cao_Ban_Ket_Slides.html` & `.pdf` (14 trang)
     - `ic/doc/build_demo_video.py` → `FPOLY_UAV_Demo_Ban_Ket_1080p.mp4` (`8,96 MB`, `1m45s`)
     - `ic/doc/export_pptx_with_video.ps1` → `FPOLY_UAV_Bao_Cao_Ban_Ket_Slides.pptx` (`15,75 MB`, nhúng video trực tiếp trên Slide 10)
     - `ic/doc/KICH_BAN_THUYET_TRINH_VA_QA_BAN_KET.md`
2. **Số liệu Post-Layout Sky130A chuẩn xác (Cấu hình B, `CLOCK_PERIOD = 100.0 ns` @ `10 MHz`):**
   - **`spi_pid_wrapper` (Chip 8 chân tín hiệu: `clk, rst_n, spi_sclk, spi_cs_n, spi_mosi, spi_miso, irq_out_valid, busy` + `VPWR/VGND`):**
     - Die `408,51 × 419,23 µm` (`171.260 µm²` = `0,171 mm²`), Core `157.831 µm²` (`53,41%` util), `9.219` stdcells (`84.300,9 µm²` ≈ `22.459 GE` với `1 NAND2_1 = 3,7536 µm²`), `847` Flip-Flops, Wire `190.409 µm`, Vias `47.706`.
     - Signoff: Magic DRC = `0`, KLayout DRC = `0` (257 rules), Netgen LVS = `Circuits match uniquely` (`7.003` devices / `7.000` nets), KLayout XOR = `0`, Antenna = `0` (chèn `6` diodes), Worst IR Drop = `0,0514 mV` trên rail `1,80 V`.
     - Timing (9 PVT corners): Setup/Hold WNS = `0`, TNS = `0`; Worst Setup Slack = `+68,74 ns` (`max_ss_100C_1v60`); $f_{\max} = \mathbf{31,99\,\text{MHz}}$ (`SS 100°C 1,60V`) / $\mathbf{65,93\,\text{MHz}}$ (`TT 25°C 1,80V`) / $\mathbf{107,69\,\text{MHz}}$ (`FF -40°C 1,95V`).
     - Power @ `10 MHz` (`FF 1,95V`): Internal `0,5578 mW`, Switching `0,1844 mW`, Leakage `169,45 nW`, **Total `0,7424 mW`**.
     - **FoM:** $E_{\text{loop}} = 0,7424\,\text{mW} \times 2,0\,\mu\text{s} = \mathbf{1,485\,\text{nJ/loop}}$ (**~1.480× tiết kiệm hơn** `STM32F103C8` `2.197,8 nJ/loop`). Ở `400 Hz` (`0,08%` duty cycle), công suất trung bình `≈ 0,76 µW`.
   - **`pid_ctrl` (Lõi IP thuần, 200 chân tín hiệu):**
     - Die `393,90 × 404,62 µm` (`159.376 µm²` = `0,159 mm²`), Core `145.740 µm²` (`46,75%` util), `7.900` stdcells (`68.140,4 µm²` ≈ `18.153 GE`), `563` Flip-Flops, Wire `168.042 µm`, Vias `39.783`.
     - Signoff: Magic DRC = `0`, KLayout DRC = `0`, Netgen LVS = `Circuits match uniquely` (`5.845` devices / `5.962` nets), Antenna = `0` (`5` diodes), Worst IR Drop = `1,35 mV`.
     - Timing (9 PVT corners): Setup/Hold WNS = `0`, Worst Setup Slack = `+71,84 ns`; $f_{\max} = \mathbf{37,06\,\text{MHz}}$ (`SS 100°C`) / $\mathbf{73,45\,\text{MHz}}$ (`TT 25°C`) / $\mathbf{116,12\,\text{MHz}}$ (`FF -40°C`).
     - *Lưu ý minh bạch:* Báo cáo vectorless `pid_ctrl` ra `13,51 mW` do OpenSTA giả định toàn bộ 119 chân đầu vào song song đảo bit đồng loạt ở `10 MHz`; khi bọc qua SPI trong `spi_pid_wrapper`, công suất phản ánh sát hoạt động thực tế là `0,7424 mW`.
3. **Các lỗi cũ tuyệt đối KHÔNG lặp lại:**
   - KHÔNG viết `0,9 pJ` hay `2 triệu lần` (đúng là `1,485 nJ/loop` và `~1.480×`).
   - KHÔNG viết `|u'| ≤ 400` hay `S_FILT1/S_FILT2` (đúng là `|u'| ≤ 250` và 8 trạng thái `S_IDLE, S_LOAD, S_FILT, S_P, S_I, S_D, S_SAT, S_MIX`).
   - KHÔNG viết `7 chân` cho `spi_pid_wrapper` (đúng là `8 chân tín hiệu` + `2 nguồn`).
   - KHÔNG viết Cấu hình B sai số `0 µs` (đúng là Cấu hình B lệch max `4 µs` / góc bay max `0,110° < nhiễu IMU 0,3°`).

---

## 🎯 BẢNG ĐIỀU PHỐI 5 MISSION TỐI ƯU (THEO THỨ TỰ ROI ĐIỂM SỐ)

| Mission | Đánh vào tiêu chí BTC | Mục tiêu nâng cấp | Độ ưu tiên |
|---|---|---|---|
| **Mission 1** | Mục `1.1`, `1.2`, `3.1`, `3.2` (**40 điểm**) | Nâng cấp Báo cáo Word/PDF (`build_doc.py`) thêm Chương Thành phố Xanh định lượng + Chương Thiết kế Vật lý Sky130A + ảnh 2K GDSII + trích dẫn IEEE | ⭐⭐⭐⭐⭐ **LÀM NGAY** |
| **Mission 2** | Mục `2.1`, `2.2.3` (**40 điểm**) | Tinh chỉnh LibreLane Sky130A để **Max Slew/Cap/Fanout = 0**, chạy **Cấu hình A (`14×29b`)** trên Sky130A (DSE Post-Layout thật), chạy **Gate-Level Sim + VCD Power** | ⭐⭐⭐⭐⭐ **CỰC ĐỈNH** |
| **Mission 3** | Mục `2.2.2` (**10 điểm**) | Chạy ModelSim (`vsim.exe`) xuất **DV Report chính thức + Code/FSM/Branch/Toggle Coverage** cho cả `pid_ctrl` & `spi_pid_wrapper` + Waveform thật | ⭐⭐⭐⭐⭐ **LÀM NGAY** |
| **Mission 4** | Mục `3.3` (**10 điểm**) | Nâng cấp Video Demo lên ~2p35s có **Voice-Over tiếng Việt (`edge-tts`)**, nhạc nền, phụ đề, fix chạm chữ dòng 5 Cảnh 4, đóng gói lại `.pptx` | ⭐⭐⭐⭐ **TRƯỚC CHUNG KẾT / NỘP SỚM** |
| **Mission 5** | Bảo vệ trước Hội đồng | Sinh bộ **30 câu hỏi phản biện Red-Team** + **Cheat-Sheet 1 trang A4** cầm tay cho 3 thành viên | ⭐⭐⭐⭐ **TRƯỚC NGÀY THI** |

---

## 📋 MISSION 1: NÂNG CẤP BÁO CÁO WORD/PDF ĐẠT CHUẨN 30/30 ĐIỂM (BÁM SÁT THÀNH PHỐ XANH & SKY130A)

> **Copy toàn bộ khối prompt dưới đây đưa cho Claude:**

```text
Bạn là Kỹ sư Trưởng Thiết kế Vi mạch (Principal ASIC Architect) và Cố vấn Hồ sơ Thi Vi mạch Quốc gia.
Hãy làm việc trực tiếp trong repo `D:\TRIAD_PROJECT\Projects\QUAD-UAV` (dùng Python tại `C:\Users\trung\.platformio\penv\Scripts\python.exe`).

NHIỆM VỤ: Nâng cấp toàn diện script `ic/doc/build_doc.py` để tái xuất bộ Báo cáo Thuyết minh Chính thức (`ic/doc/FPOLY_UAV_chip_PID_giai_thich.docx` và `.pdf`), nhằm đạt tối đa 10/10 ở Mục 1 (Ý tưởng Thành phố Xanh), 10/10 ở Mục 3.1 (Thiết kế & Mô phỏng) và 10/10 ở Mục 3.2 (Kết quả Thiết kế Vật lý).

BƯỚC 1 — ĐỌC KỸ HIỆN TRẠNG:
- Đọc toàn bộ `ic/doc/build_doc.py`, `ic/pnr/BAO_CAO_THIET_KE_VAT_LY_SKY130.md`, `ic/model/out/report.md`, `ic/rtl/pid_ctrl.v`, `ic/rtl/spi_pid_wrapper.v`, và `ic/doc/KICH_BAN_THUYET_TRINH_VA_QA_BAN_KET.md`.
- Kiểm tra xem trong `build_doc.py` còn sót bất kỳ thông số cũ/sai nào không (ví dụ: `0.9 pJ`, `2 triệu lần`, `±400`, `7 chân`, `S_FILT1/2`, hoặc nói rằng chưa chạy P&R/GDSII).

BƯỚC 2 — NÂNG CẤP NỘI DUNG CHUYÊN SÂU TRONG `build_doc.py`:
1. Bổ sung **Chương 1 mới: Bối cảnh Đô thị Thông minh & Thành phố Xanh (Smart Green City Impact)**:
   - Phân tích rõ 4 ứng dụng thực tế của UAV FPOLY tại Đà Nẵng & đô thị Việt Nam: (a) Giám sát chất lượng không khí & bức xạ nhiệt đô thị; (b) Lập bản đồ thảm thực vật / cây xanh & phát hiện sớm cháy rừng bán đảo Sơn Trà; (c) Kiểm tra lưới năng lượng tái tạo (pin mặt trời, turbine); (d) Tuần tra giao thông xanh & cứu hộ khẩn cấp.
   - Tính toán định lượng tác động môi trường/kinh tế: tách lớp tính toán biên (`ESP32 + Gemini Live AI`) khỏi lớp phản xạ cứng 400 Hz (`spi_pid_wrapper`), giảm năng lượng xử lý vòng điều khiển từ `2.197,8 nJ` xuống `1,485 nJ/loop`, giảm tỏa nhiệt và kéo dài tuổi thọ pin LiPo (giảm rác thải pin độc hại).
2. Đồng bộ hóa 100% Chương 2–5 với mã nguồn RTL & Golden Model thực tế (`|u'| ≤ 250`, 8 trạng thái FSM, Cấu hình A `14×29b` vs Cấu hình B `11×23b`, `3-FF synchronizer` & 8 chân tín hiệu của `spi_pid_wrapper.v`).
3. Thêm **Chương mới: Thiết kế Vật lý (RTL-to-GDSII) trên SkyWater 130 nm (`sky130A`) & Chuẩn bị Tape-out**:
   - Trình bày đầy đủ luồng LibreLane 3.0.17 (Yosys → OpenROAD Floorplan/Placement/CTS/Routing → OpenSTA 9 PVT corners → Magic/KLayout DRC → Netgen LVS → GDSII).
   - Lập bảng so sánh Post-Layout chi tiết giữa `spi_pid_wrapper` (Die `408,51 × 419,23 µm`, `171.260 µm²`, `9.219` cells, `22.459 GE`, `fmax 65,93 MHz TT / 31,99 MHz SS`, `0,7424 mW`, `1,485 nJ/loop`) và `pid_ctrl` (Die `393,90 × 404,62 µm`, `159.376 µm²`, `7.900` cells, `18.153 GE`, `fmax 73,45 MHz TT / 37,06 MHz SS`). Giải thích rõ bản chất vectorless power (`13,51 mW` ở `pid_ctrl` vs `0,7424 mW` ở `spi_pid_wrapper`).
   - Chèn trực tiếp 3 ảnh layout sắc nét vào file Word (`spi_pid_wrapper_layout_full.png`, `spi_pid_wrapper_layout_zoom.png`, `pid_ctrl_layout_full.png`) kèm chú thích từng lớp kim loại (`Met1–Met5`, Power Stripes, Standard-Cell Rows, 8-pin IO).
   - Trình bày bảng bằng chứng Signoff Gate: Magic DRC (`0` lỗi), KLayout DRC (`0` lỗi / `257` rules), Netgen LVS (`Circuits match uniquely`: `7.003` devices / `7.000` nets và `5.845` devices / `5.962` nets), Antenna (`0` vi phạm sau khi chèn `6`/`5` diodes), KLayout XOR (`0`), IR Drop (`0,0514 mV` / `1,35 mV`).
   - Chuẩn hóa công thức Dennard Scaling & Gate Equivalent khi so sánh với Lee et al. (IEEE Access 2021, 180 nm) và Hassan et al. (IEEE ICAC 2020, Artix-7 28 nm), kèm danh mục Tài liệu tham khảo chuẩn IEEE.

BƯỚC 3 — XUẤT FILE & KIỂM TRA BẰNG MẮT:
- Chạy `build_doc.py` để sinh `FPOLY_UAV_chip_PID_giai_thich.docx` và chuyển sang `FPOLY_UAV_chip_PID_giai_thich.pdf` (dùng Word COM hoặc LibreOffice nếu có).
- Render các trang có bảng biểu & ảnh GDSII trong PDF ra PNG bằng `pymupdf` (`fitz`), đọc ảnh kiểm tra trực quan đảm bảo KHÔNG tràn bảng, KHÔNG mất chữ, KHÔNG lỗi font tiếng Việt.
- Xóa file tạm, báo cáo số trang và các điểm đã nâng cấp.
```

---

## 📋 MISSION 2: FOUNDRY SIGNOFF LEVEL-UP (0 SLEW/CAP/FANOUT + CẤU HÌNH A SKY130A + GATE-LEVEL SIM + VCD POWER)

> **Copy toàn bộ khối prompt dưới đây đưa cho Claude:**

```text
Bạn là Kỹ sư Thiết kế Vật lý ASIC (Physical Design & Signoff Specialist).
Mục tiêu của Mission này là đưa phần Thiết kế Vật lý của FPOLY UAV tại `D:\TRIAD_PROJECT\Projects\QUAD-UAV\ic\pnr\` từ mức "Pass DRC/LVS" lên mức **Foundry Tape-out Perfection** và có **bộ số liệu DSE Post-Layout thật cho CẢ 2 Cấu hình A & B + VCD Power thật từ Gate-Level Simulation**:

NHIỆM VỤ CHI TIẾT:
1. **Triệt tiêu toàn bộ cảnh báo Max Slew / Max Cap / Max Fanout trên cả 9 PVT corners:**
   - Hiện tại `views/metrics.json` của `spi_pid_wrapper` có `design__max_slew_violation__count = 1419` (chủ yếu ở corner chậm `ss_100C_1v60`), `max_fanout = 29`, `max_cap = 6`.
   - Hãy đọc `ic/pnr/spi_pid_wrapper/config.json` và `ic/pnr/pid_ctrl/config.json`, nghiên cứu các biến LibreLane 3.0.17 (`MAX_FANOUT_CONSTRAINT`, `MAX_TRANSITION_CONSTRAINT`, `DESIGN_REPAIR_MAX_WIRE_LENGTH`, `GRT_RESIZER_*`, `PL_RESIZER_*`, `FP_CORE_UTIL`, `RUN_POST_GRT_RESIZER_TIMING`, `RUN_HEURISTIC_DIODE_INSERTION`) để tối ưu sao cho đạt:
     - `Magic DRC = 0`, `KLayout DRC = 0`, `Netgen LVS = 0`, `Antenna = 0`
     - **`design__max_cap_violation__count == 0`**, **`design__max_fanout_violation__count == 0`**, và giảm tối đa `max_slew_violation__count` về `0` (trên cả `nom/min/max` corners).
2. **Chạy thêm Cấu hình A (`FE=10, 14×29b` — Khớp MCU ≤ 1 µs) trên Sky130A:**
   - Tạo cấu hình sinh tự động hoặc thư mục `ic/pnr/spi_pid_wrapper_cfgA/` (không làm hỏng `ic/rtl/pid_params.vh` mặc định trừ khi trả lại sạch, hoặc tạo step trong workflow CI sinh `pid_params_cfgA.vh` tạm từ `python ic/model/export_rtl.py A`) để chạy LibreLane Sky130A cho Cấu hình A.
   - Kết quả: ta sẽ có **Bảng DSE Post-Layout thực sự trên Silicon 130 nm**: so sánh thẳng **Cấu hình A (14×29b)** vs **Cấu hình B (11×23b)** về Die Area, GE, `fmax`, Power và FoM!
3. **Chạy Gate-Level Simulation (Post-PnR Netlist + Standard Cell Behavioral Model) & VCD-based Power:**
   - Dùng `iverilog` (trong Docker LibreLane trên GitHub Actions hoặc `vsim.exe` trên Windows) mô phỏng `final/nl/spi_pid_wrapper.nl.v` và `final/nl/pid_ctrl.nl.v` cùng file behavioral `sky130_fd_sc_hd.v` trên bộ vector `ic/tb/vectors.txt`, chứng minh **Post-Layout Netlist vẫn PASS 100% chức năng**!
   - Xuất file `.vcd` thực tế của 1 chu kỳ tính 20 clock + 400 Hz idle, nạp vào OpenSTA (`read_vcd`) trong workflow CI để đo **Dynamic Power thật theo VCD (thay vì vectorless 0.2 mặc định)** cho CẢ `pid_ctrl` và `spi_pid_wrapper`!
4. Cập nhật `.github/workflows/asic_sky130_gds.yml`, đẩy lên GitHub Actions, theo dõi chạy xanh 100%, tải artifact mới về `ic/pnr/results/sky130A/`, và cập nhật `ic/pnr/BAO_CAO_THIET_KE_VAT_LY_SKY130.md` + Slides.
```

---

## 📋 MISSION 3: XUẤT DV REPORT & CODE/FSM/TOGGLE COVERAGE CHÍNH THỨC BẰNG MODELSIM (`vsim.exe`)

> **Copy toàn bộ khối prompt dưới đây đưa cho Claude:**

```text
Bạn là Kỹ sư Kiểm định Vi mạch (Design Verification Lead).
Trên máy hiện có sẵn ModelSim tại `C:\modeltech64_10.6d\win64\vsim.exe` (và `vlog.exe`, `vcover.exe`).
Kho lưu trữ hiện đã có `ic/tb/tb_pid_ctrl.v`, `ic/tb/tb_spi_pid_wrapper.v`, `ic/tb/vectors.txt` (16.000 mẫu), `ic/sim/run_modelsim.do`.

NHIỆM VỤ: Xây dựng quy trình Verification chuyên nghiệp để ăn trọn 10/10 điểm Mục 2.2.2 ("Dữ liệu mô phỏng: waveform, DV report"):
1. Viết script `ic/sim/run_dv_coverage.ps1` + `ic/sim/run_modelsim_cov.do` thực hiện tự động:
   - Biên dịch sạch với `vlog +cover=bcesft` (Branch, Condition, Expression, Statement, FSM, Toggle) cho `pid_ctrl.v`, `spi_pid_wrapper.v`, `tb_pid_ctrl.v`, `tb_spi_pid_wrapper.v` (0 errors, 0 lint warnings).
   - Chạy mô phỏng thu thập UCDB (`vsim -coverage`), lưu sóng WLF + xuất VCD mẫu (`pid_ctrl_20clk.vcd`, `spi_wrapper_frame.vcd`).
   - Tự động chạy `vcover report -details` xuất báo cáo độ phủ chi tiết sang `ic/sim/reports/coverage_report.txt` & `coverage_summary.html`.
2. Kiểm tra cả **2 Testbench**:
   - `tb_pid_ctrl.v`: 16.000 / 16.000 mẫu PASS.
   - `tb_spi_pid_wrapper.v`: kiểm tra xem đã chạy hết khung SPI 192-bit, `clear`, `armed`, `read_only`, `irq_out_valid` và `busy` chưa; nếu thiếu test corner nào (ví dụ `read_only=1` không kích PID, hoặc đổi tốc độ SCLK) thì bổ sung test case vào `tb_spi_pid_wrapper.v` để đạt PASS 100%.
3. Viết script tự động chạy **Fault Injection Proof** (tiêm 3 lỗi có chủ đích vào bản sao tạm của `vectors.txt` hoặc RTL: sai 1 LSB `m1`, sai dấu `mix_yaw`, sai trễ 1 clock `out_valid`) và chứng minh Testbench bắt trúng `FAIL` 3/3 trường hợp, không báo PASS giả.
4. Tổng hợp toàn bộ thành tài liệu chuẩn công nghiệp **`ic/sim/DV_REPORT.md`** (bảng PASS/FAIL từng kịch bản, bảng Coverage Statement/Branch/FSM/Condition/Toggle %, kết quả Fault Injection, kèm ảnh waveform trích xuất bằng Python từ `.vcd` hoặc chụp từ ModelSim).
```

---

## 📋 MISSION 4: NÂNG CẤP VIDEO DEMO ĐIỆN ẢNH CÓ VOICE-OVER TIẾNG VIỆT & PHỤ ĐỀ + ĐÓNG GÓI LẠI `.PPTX`

> **Copy toàn bộ khối prompt dưới đây đưa cho Claude:**

```text
Bạn là Đạo diễn Kỹ thuật & Multimedia Engineer.
Hãy nâng cấp `ic/doc/build_demo_video.py` và `ic/doc/export_pptx_with_video.ps1` tại `D:\TRIAD_PROJECT\Projects\QUAD-UAV` (Python: `C:\Users\trung\.platformio\penv\Scripts\python.exe`) để tạo phiên bản Video Demo xuất sắc nhất (≤ 2 phút 45 giây) cho Mục 3.3 (10/10 điểm) và nhúng lại vào file `.pptx`:

NHIỆM VỤ CHI TIẾT:
1. **Sửa lỗi layout nhỏ trong `build_demo_video.py`:**
   - Trong `render_scene_4`, bảng "KẾT QUẢ KIỂM ĐỊNH VẬT LÝ", dòng `[OK] Antenna Check & KLayout XOR` hiện chạm nhẹ vào `0 vi phạm` tại `x=1420`. Hãy dịch cột giá trị sang `x=1485` (hoặc rút nhãn thành `Antenna & XOR Check`) để có khoảng thở rộng rãi.
2. **Tạo Voice-Over tiếng Việt truyền cảm tự động bằng `edge-tts` (`vi-VN-NamMinhNeural` hoặc `vi-VN-HoaiMyNeural`):**
   - Cài đặt `edge-tts` vào `C:\Users\trung\.platformio\penv\Scripts\python.exe`.
   - Viết lời bình đồng bộ từng giây cho đủ 6 phân cảnh (tổng thời lượng ~2 phút 30 giây, nhịp độ tự nhiên, nhấn mạnh đúng từ khóa Thành phố Xanh, 20 chu kỳ = 2,0 µs, `1,485 nJ/loop`, Magic/KLayout DRC = 0, Netgen LVS PASS).
   - Tự động ghép giọng đọc + nhạc nền ambient nhẹ nhàng (hoặc synth sine-pad êm tai tạo bằng numpy nếu không có file nhạc, âm lượng nhạc -22 dB so với giọng nói) bằng `ffmpeg` (`amix`, `loudnorm`) thay thế track `anullsrc` câm hiện tại!
   - Tự động căn độ dài mỗi cảnh theo đúng độ dài file âm thanh `.mp3` của cảnh đó + 0.8s đệm để lời bình KHÔNG bao giờ bị cắt ngang!
3. **Bổ sung Phụ đề (Subtitles) thanh lịch & Hỗ trợ ghép clip thực tế:**
   - Thêm dải phụ đề bán trong suốt gọn ở đáy khung video cho từng câu thuyết minh.
   - Thêm hỗ trợ tùy chọn CLI `--real-drone-clip <path.mp4>` để nếu nhóm quay được thêm 15–20s cảnh đội thi + Drone thật cầm tay, script tự động chèn Picture-in-Picture hoặc cảnh mở đầu giới thiệu nhóm trước Cảnh 1!
4. **Chạy lại & Kiểm chứng:**
   - Xuất `ic/doc/FPOLY_UAV_Demo_Ban_Ket_1080p.mp4` (giữ dung lượng < 25 MB bằng `-crf 23` để file `.pptx` cuối < 32 MB).
   - Chạy `ic/doc/export_pptx_with_video.ps1` nhúng lại vào `FPOLY_UAV_Bao_Cao_Ban_Ket_Slides.pptx`.
   - Kiểm tra 4 frame mẫu + kiểm tra Slide 10 preview bằng `read_file` và kiểm tra âm thanh bằng `ffprobe` (xác nhận stream `aac` có audio thật).
```

---

## 📋 MISSION 5: RED-TEAM JURY DEFENSE — 30 CÂU HỎI SÁT THỦ & CHEAT-SHEET A4 CẦM TAY

> **Copy toàn bộ khối prompt dưới đây đưa cho Claude:**

```text
Hãy đóng vai 3 Giám khảo khó tính nhất của Cuộc thi Thiết kế Vi mạch cho Đô thị Thông minh (Vòng Bán kết):
- Giám khảo 1: Giáo sư Kiến trúc Số & Điều khiển Học (soi lỗi lượng tử hóa Q.FE, Anti-windup, độ trễ SPI, CDC Metastability).
- Giám khảo 2: Kỹ sư Foundry Signoff (soi Sky130A 130nm vs 45nm/180nm, vectorless vs VCD power, IR drop, Max Slew violations, Pad-limited vs IO Pad Ring thật khi tape-out MPW, cách tính GE).
- Giám khảo 3: Chuyên gia Đô thị Thông minh & Thành phố Xanh (soi giá trị thực tế so với STM32/ESP32 có sẵn, chi phí làm chip ASIC so với dùng MCU có FPU như STM32F4/ESP32-S3, khả năng thương mại hóa & lộ trình HIL FPGA).

NHIỆM VỤ:
Đọc `ic/rtl/pid_ctrl.v`, `ic/rtl/spi_pid_wrapper.v`, `ic/pnr/BAO_CAO_THIET_KE_VAT_LY_SKY130.md`, `ic/pnr/results/sky130A/*/views/metrics.json`, và `ic/doc/KICH_BAN_THUYET_TRINH_VA_QA_BAN_KET.md`.
Tạo file `ic/doc/RED_TEAM_30_QA_VA_CHEATSHEET_A4.md` gồm:
1. **30 câu hỏi phản biện hóc búa nhất** (chia 3 nhóm 10+10+10), mỗi câu gồm: *Ý đồ bẫy của giám khảo* → *Câu trả lời mẫu 30–45 giây trúng tim đen (kèm số liệu trích đúng từ repo)* → *Câu trả lời dự phòng nếu giám khảo truy tiếp*.
   - BẮT BUỘC có câu hỏi bẫy về: (a) Tại sao không dùng luôn STM32F4/ESP32-S3 có sẵn FPU mà đi làm ASIC? (b) Tại sao `pid_ctrl` báo `13,51 mW` mà `spi_pid_wrapper` chỉ `0,742 mW`? (c) Nếu đóng gói thật trên Sky130A thì 8 chân tín hiệu đã gồm I/O pad ring chưa hay mới là core-only? (d) Tại sao `max_slew_violation` có số `1419` ở góc `SS` mà `WNS` vẫn `0`? (e) Tại sao cấu hình B lệch `4 µs` không bị mất ổn định vòng kín?
2. **Cheat-Sheet đúng 1 trang A4** in ra giấy cho cả 3 thành viên cầm tay lên sân khấu (bảng tra cứu nhanh mọi con số vàng + phân công ai trả lời mảng nào).
```

---

## 🔥 BONUS: 1 MEGA-PROMPT TỔNG (CHẠY TỰ ĐỘNG TRỌN GÓI TRÊN CLAUDE CODE)

> **Nếu cậu mở Claude Code tại `D:\TRIAD_PROJECT\Projects\QUAD-UAV` và muốn giao trọn gói "tất tay" không cần copy từng prompt lẻ, dán nguyên khối này:**

```text
Hãy đọc toàn bộ hướng dẫn và Ground-Truth Facts Lockbox trong file:
`ic/doc/MASTER_PROMPT_CLAUDE_TOI_UU_100_DIEM_BAN_KET.md`

Hãy thực thi tự động, tuần tự và triệt để các Mission trong file đó theo đúng thứ tự ưu tiên sau (không hỏi lại trừ khi gặp lỗi hệ thống không thể tự xử lý):
1. Thực hiện **Mission 3** (Chạy ModelSim `C:\modeltech64_10.6d\win64\vsim.exe` xuất DV_REPORT.md + Coverage + Fault Injection proof).
2. Thực hiện **Mission 2** (Tối ưu LibreLane Sky130A triệt tiêu Max Cap/Fanout/Slew, thêm Cấu hình A Sky130A để có DSE thật, thêm Gate-Level Sim + VCD Power trên GitHub Actions, tải artifact về `ic/pnr/results/sky130A/` và cập nhật `BAO_CAO_THIET_KE_VAT_LY_SKY130.md`).
3. Thực hiện **Mission 1** (Nâng cấp `ic/doc/build_doc.py` -> xuất `FPOLY_UAV_chip_PID_giai_thich.docx`/`.pdf` hoàn chỉnh với Chương Thành phố Xanh + Chương Sky130A Post-Layout mới nhất từ Mission 2 + DV Report từ Mission 3).
4. Thực hiện **Mission 4** (Nâng cấp `build_demo_video.py` thêm Voice-Over `edge-tts` tiếng Việt + phụ đề + sửa `x=1485` ở Cảnh 4 + cập nhật số liệu mới nhất từ Mission 2/3, rồi cập nhật `build_semifinal_slides.py` và chạy `export_pptx_with_video.ps1` ra `.pptx` mới).
5. Thực hiện **Mission 5** (Tạo `ic/doc/RED_TEAM_30_QA_VA_CHEATSHEET_A4.md`).
6. Cuối cùng, đóng gói lại toàn bộ vào `ic/BAN_GIAO_TEAM_BAN_KET_FPOLY_UAV/` và `ic/BAN_GIAO_TEAM_BAN_KET_FPOLY_UAV.zip`, chạy kiểm tra toàn diện (JSON/DRC/LVS/ModelSim/PPTX ZIP integrity/PNG visual check) và commit + push các file mã nguồn/tài liệu lên `origin main`.

Quy tắc bất biến:
- Dùng Python tại `C:\Users\trung\.platformio\penv\Scripts\python.exe`.
- Mọi con số ghi vào tài liệu/slide/video PHẢI trích trực tiếp từ tool output / `metrics.json` / `coverage_report.txt` thật, tuyệt đối không bịa số.
- Kiểm tra mọi ảnh PNG / trang PDF mới sinh ra bằng mắt trước khi kết luận hoàn tất.
```
