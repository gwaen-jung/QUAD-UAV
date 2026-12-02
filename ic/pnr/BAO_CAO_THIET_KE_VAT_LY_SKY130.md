# Báo cáo Thiết kế Vật lý (RTL-to-GDSII) — SkyWater 130 nm (`sky130A`)

**Dự án:** Chip điều khiển bay PID 3 trục cho UAV Đô thị Thông minh (**FPOLY UAV**)  
**Cuộc thi:** Thiết kế Vi mạch cho Đô thị Thông minh lần 3 — Bảng Sinh viên  
**Luồng thiết kế:** LibreLane `3.0.17` (OpenLane 2: Yosys + OpenROAD + OpenSTA + Magic + KLayout + Netgen)  
**Công nghệ & Thư viện chuẩn:** SkyWater SKY130 (`sky130A`, CMOS 130 nm, thư viện `sky130_fd_sc_hd`)  
**Cấu hình RTL:** Cấu hình B (`FE=6, WK=10, FA=8, FD=2, FU=6`, `pid_params.vh`)  
**Ràng buộc xung nhịp mục tiêu:** `CLOCK_PERIOD = 100.0 ns` ($f_{\text{target}} = 10{,}0\,\text{MHz}$)  
**Bằng chứng tái lập CI:** GitHub Actions Run `46908163394` (`gwaen-jung/QUAD-UAV`, workflow `.github/workflows/asic_sky130_gds.yml`)

---

## 1. Tổng hợp Thông số Post-Layout (Số đo thực tế sau Place & Route)

Cả hai phiên bản đều được tổng hợp, bố trí mặt bằng (Floorplan), định vị cell (Placement), tổng hợp cây xung nhịp (CTS), đi dây chi tiết (Detailed Routing), phân tích tĩnh đa góc PVT (Multi-corner STA), kiểm tra quy tắc thiết kế (Magic DRC + KLayout DRC) và đối chiếu sơ đồ nguyên lý (Netgen LVS):
- **`spi_pid_wrapper` (Bản ASIC sẵn sàng đóng gói Tape-out):** Lõi `pid_ctrl` tích hợp giao tiếp SPI Slave 4 dây + `irq_out_valid` + `busy`, thu gọn toàn bộ 200 chân song song về **8 chân tín hiệu** (chống Pad-limited).
- **`pid_ctrl` (Lõi IP thuần):** Lõi điều khiển bay PID 3 trục + Mixer X-frame giao tiếp song song, sẵn sàng nhúng vào SoC.

| Hạng mục đo (Post-Layout) | `spi_pid_wrapper` (Chip 8 chân) | `pid_ctrl` (Lõi IP thuần) | Nguồn trích xuất |
|---|---:|---:|---|
| **Kích thước Die (`bbox`, µm)** | `408,51 × 419,23` | `393,90 × 404,62` | `views/metrics.json` |
| **Diện tích Die ($\mu\text{m}^2$)** | **171.260** (`0,171 mm²`) | **159.376** (`0,159 mm²`) | `views/metrics.json` |
| **Diện tích Core ($\mu\text{m}^2$)** | **157.831** | **145.740** | `views/metrics.json` |
| **Diện tích Standard Cell ($\mu\text{m}^2$)** | **84.300,9** | **68.140,4** | `views/metrics.json` |
| **Số lượng Standard Cell** | **9.219** | **7.900** | `views/metrics.json` |
| **Cổng tương đương (GE, $1\,\text{NAND2\_1} = 3{,}7536\,\mu\text{m}^2$)** | **22.459 GE** | **18.153 GE** | Quy đổi từ `stdcell area` |
| **Mật độ sử dụng lõi (Core Utilization)** | `53,41%` | `46,75%` | `views/metrics.json` |
| **Số thanh ghi (Sequential Cells)** | `847` (`22.255,1 µm²`) | `563` (`14.792,9 µm²`) | `views/metrics.json` |
| **Tổng chiều dài dây đi (Wirelength)** | `190.409 µm` | `168.042 µm` | `views/metrics.json` |
| **Tổng số Via** | `47.706` | `39.783` | `views/metrics.json` |
| **Số chân I/O (Tín hiệu + Nguồn)** | **8** tín hiệu + `2` nguồn (`VPWR`/`VGND`) | **200** tín hiệu + `2` nguồn | `views/metrics.json` |
| **Setup WNS / TNS (cả 9 PVT corners)** | **0,000 ns / 0,000 ns** (MET) | **0,000 ns / 0,000 ns** (MET) | `reports/sta/summary.rpt` |
| **Hold WNS / TNS (cả 9 PVT corners)** | **0,000 ns / 0,000 ns** (MET) | **0,000 ns / 0,000 ns** (MET) | `reports/sta/summary.rpt` |
| **Worst Setup Slack (`max_ss_100C_1v60`)** | `+68,74 ns` (Reg-to-Reg: `+68,74 ns`) | `+71,84 ns` (Reg-to-Reg: `+73,02 ns`) | `reports/sta/summary.rpt` |
| **Worst Hold Slack (`min_ff_n40C_1v95`)** | `+0,1065 ns` | `+0,1066 ns` | `reports/sta/summary.rpt` |
| **$f_{\max}$ tại góc xấu nhất (`SS 100°C, 1,60 V`)** | **31,99 MHz** (`31,26 ns`) | **37,06 MHz** (`26,98 ns`) | `100 - setup_r2r__ws` |
| **$f_{\max}$ tại góc chuẩn (`TT 25°C, 1,80 V`)** | **65,93 MHz** (`15,17 ns`) | **73,45 MHz** (`13,62 ns`) | `100 - setup_r2r__ws` |
| **$f_{\max}$ tại góc nhanh (`FF -40°C, 1,95 V`)** | **107,69 MHz** (`9,29 ns`) | **116,12 MHz** (`8,61 ns`) | `reports/sta/clock.rpt` |
| **Sụt áp IR xấu nhất (Rail `1,80 V`)** | `0,0514 mV` (`0,003%`) | `1,35 mV` (`0,075%`) | `views/metrics.json` |

---

## 2. Công suất thực tế & Chỉ số Hiệu năng FoM (Energy per Control Loop)

### Phân tích công suất đo từ OpenSTA Post-PnR (@ `clk = 10 MHz`, `FF -40°C, 1,95 V` worst-case power)
- **`spi_pid_wrapper` (Báo cáo phản ánh đúng hoạt động thực tế của chip):**
  - Internal Power: `0,5578 mW`
  - Switching Power: `0,1844 mW`
  - Leakage Power (tĩnh): `169,45 nW` (`0,169 µW`)
  - **Tổng công suất khi tính toán ở `10 MHz`:** **$P_{\text{active}} = 0{,}7424\,\text{mW}$** (`power__total = 0.00074235 W`)
- **Lưu ý kỹ thuật cho `pid_ctrl` độc lập (`13,51 mW`):** Trong phân tích STA không vector (vectorless), OpenSTA mặc định gán hệ số đảo bit `0,2` ở `10 MHz` đồng loạt cho toàn bộ **119 chân đầu vào song song** của `pid_ctrl`, làm công suất tổ hợp bị khuếch đại giả tạo lên `12,55 mW`. Khi bọc qua giao tiếp nối tiếp 8 chân trong `spi_pid_wrapper` (chính lõi `pid_ctrl` nằm bên trong), mức chuyển mạch nội bộ phản ánh sát thực tế hơn là **`0,7424 mW`**.

### So sánh trực tiếp FoM: Năng lượng cho 1 vòng lặp điều khiển 3 trục ($E_{\text{loop}} = P_{\text{active}} \times T_{\text{exec}}$)
*(Lưu ý quy đổi chuẩn: $\text{mW} \times \mu\text{s} = 10^{-3}\,\text{W} \times 10^{-6}\,\text{s} = 10^{-9}\,\text{J} = \text{nJ}$)*

| Nền tảng thực thi | Công suất hoạt động $P_{\text{active}}$ | Thời gian 1 vòng lặp $T_{\text{exec}}$ | Năng lượng / vòng $E_{\text{loop}}$ | Mức tiết kiệm |
|---|---:|---:|---:|---|
| **STM32F103C8 (72 MHz, không FPU — thực tế trên Drone)** | `118,8 mW` (`3,3 V × 36 mA`) | `18,5 µs` | **`2.197,80 nJ/loop`** | Tham chiếu (`1×`) |
| **ASIC `spi_pid_wrapper` (`sky130A`, 10 MHz — số đo Post-PnR)** | **`0,7424 mW`** | **`2,0 µs`** (`20 chu kỳ`) | **`1,485 nJ/loop`** | **Tiết kiệm ~1.480 lần** |

Ở tần số cập nhật IMU thực tế của drone là **400 Hz** (chu kỳ `2.500 µs`), chip chỉ làm việc **`2,0 µs`** (`Duty Cycle = 0,08%`) rồi nghỉ:
$$P_{\text{avg, 400 Hz}} = P_{\text{active}} \times 0{,}0008 + P_{\text{leakage}} = 0{,}7424\,\text{mW} \times 0{,}0008 + 0{,}169\,\mu\text{W} \approx \mathbf{0{,}76\,\mu\text{W}}$$

---

## 3. Kết quả Kiểm định Vật lý (DRC, LVS, Antenna, Signoff Gate)

| Cổng kiểm tra (Signoff Gate) | Công cụ | `spi_pid_wrapper` | `pid_ctrl` | Bằng chứng chi tiết |
|---|---|---:|---:|---|
| **Magic DRC** | Magic VLSI | **0 lỗi** | **0 lỗi** | `drc.magic.rpt`: `[INFO] COUNT: 0` |
| **KLayout DRC (257 quy tắc Sky130)** | KLayout | **0 lỗi** | **0 lỗi** | `drc.klayout.json`: `"total": 0` |
| **Netgen LVS (Layout vs Schematic)** | Netgen | **PASS (0 lỗi)** | **PASS (0 lỗi)** | `lvs.netgen.rpt`: `Circuits match uniquely` (`7.003` devices / `7.000` nets cho `spi_pid_wrapper`; `5.845` devices / `5.962` nets cho `pid_ctrl`) |
| **KLayout XOR** | KLayout | **0 khác biệt** | **0 khác biệt** | `design__xor_difference__count: 0` |
| **Antenna Check (Post-Route)** | OpenROAD | **0 vi phạm** | **0 vi phạm** | `metrics.json`: `antenna__violating__nets: 0` (đã tự động chèn `6` / `5` diode bảo vệ) |
| **Power Grid / IR Drop** | OpenROAD PSM | **0 vi phạm** | **0 vi phạm** | `design__power_grid_violation__count: 0` |

---

## 4. Ảnh chụp Layout GDSII & Danh mục File bàn giao

### Ảnh Render Layout trực tiếp từ file `.gds`
- **`spi_pid_wrapper` (Chip 8 chân sẵn sàng Tape-out):**
  - Toàn bộ Die (`408,51 × 419,23 µm`): [spi_pid_wrapper_layout_full.png](results/sky130A/sky130-spi_pid_wrapper-signoff/images/spi_pid_wrapper_layout_full.png)
  - Cận cảnh 25% trung tâm (Standard cells, Power stripes Met4/Met5, Routing Met1–Met3): [spi_pid_wrapper_layout_zoom.png](results/sky130A/sky130-spi_pid_wrapper-signoff/images/spi_pid_wrapper_layout_zoom.png)
- **`pid_ctrl` (Lõi IP thuần):**
  - Toàn bộ Die (`393,90 × 404,62 µm`): [pid_ctrl_layout_full.png](results/sky130A/sky130-pid_ctrl-signoff/images/pid_ctrl_layout_full.png)
  - Cận cảnh 25% trung tâm: [pid_ctrl_layout_zoom.png](results/sky130A/sky130-pid_ctrl-signoff/images/pid_ctrl_layout_zoom.png)

### File GDSII & Báo cáo Signoff
- File GDSII `spi_pid_wrapper`: [spi_pid_wrapper.gds](results/sky130A/sky130-spi_pid_wrapper-signoff/gds/spi_pid_wrapper.gds) (`11,76 MB`)
- File GDSII `pid_ctrl`: [pid_ctrl.gds](results/sky130A/sky130-pid_ctrl-signoff/gds/pid_ctrl.gds) (`10,34 MB`)
- Báo cáo DRC/LVS/STA cho `spi_pid_wrapper`:
  - [drc.magic.rpt](results/sky130A/sky130-spi_pid_wrapper-signoff/reports/drc/drc.magic.rpt) · [drc.klayout.json](results/sky130A/sky130-spi_pid_wrapper-signoff/reports/drc/drc.klayout.json) · [lvs.netgen.rpt](results/sky130A/sky130-spi_pid_wrapper-signoff/reports/lvs/lvs.netgen.rpt) · [summary.rpt](results/sky130A/sky130-spi_pid_wrapper-signoff/reports/sta/summary.rpt) · [power.rpt](results/sky130A/sky130-spi_pid_wrapper-signoff/reports/sta/power.rpt) · [metrics.json](results/sky130A/sky130-spi_pid_wrapper-signoff/views/metrics.json)
- Báo cáo DRC/LVS/STA cho `pid_ctrl`:
  - [drc.magic.rpt](results/sky130A/sky130-pid_ctrl-signoff/reports/drc/drc.magic.rpt) · [drc.klayout.json](results/sky130A/sky130-pid_ctrl-signoff/reports/drc/drc.klayout.json) · [lvs.netgen.rpt](results/sky130A/sky130-pid_ctrl-signoff/reports/lvs/lvs.netgen.rpt) · [summary.rpt](results/sky130A/sky130-pid_ctrl-signoff/reports/sta/summary.rpt) · [power.rpt](results/sky130A/sky130-pid_ctrl-signoff/reports/sta/power.rpt) · [metrics.json](results/sky130A/sky130-pid_ctrl-signoff/views/metrics.json)

---

## 5. Đối chiếu trực tiếp với Thang điểm Vòng Bán kết

- **Tiêu chí 2.1 (15 điểm — Thông số kỹ thuật vi mạch/IP):** Đầy đủ số đo thực tế Post-Layout về **Diện tích** (`0,171 mm²` / `22.459 GE`), **Công suất & Tiết kiệm năng lượng** (`0,742 mW` @ `10 MHz`, `1,485 nJ/loop`, trung bình `0,76 µW` @ `400 Hz`), **Tốc độ & Độ trễ** (`2,0 µs`, $f_{\max} = 65{,}93\,\text{MHz}$ tại `TT` và `31,99 MHz` tại góc xấu nhất `SS 100°C`).
- **Tiêu chí 2.2.3 (25 điểm — Bản thiết kế vật lý chuẩn bị tapeout):** Có đủ **2 file `.gds`**, **Magic DRC = 0**, **KLayout DRC = 0**, **Netgen LVS = Circuits match uniquely** (mở khóa trọn vẹn thang điểm `60/60` của mục 2).
- **Tiêu chí 3.2 (10 điểm — Tổng hợp kết quả thiết kế vật lý trong báo cáo):** Đầy đủ ảnh layout Full Die + Zoom 25%, bảng số liệu PPA Post-Layout và trích xuất kiểm tra DRC/LVS sẵn sàng đưa vào Slide và Báo cáo PDF.
