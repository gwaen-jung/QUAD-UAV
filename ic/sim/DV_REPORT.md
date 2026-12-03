# Báo cáo Kiểm định Thiết kế (Design Verification, Coverage & Fault Injection)

- **Dự án:** Vi mạch điều khiển bay PID 3 trục + Mixer X-Frame + Giao tiếp SPI 4-dây (`pid_ctrl` & `spi_pid_wrapper`)
- **Đội thi:** FPOLY UAV — Bộ môn Điện - Cơ khí, FPT Polytechnic Đà Nẵng
- **Ngày cập nhật:** 03/12/2026
- **GitHub Actions CI Run:** [`47101269513`](https://github.com/gwaen-jung/QUAD-UAV/actions/runs/47101269513) (trên commit `53240db`, workflow [`.github/workflows/dv_coverage.yml`](../../.github/workflows/dv_coverage.yml))
- **Ghi chú môi trường:** Trên máy Windows cục bộ, `ModelSim SE-64 vlog 10.6d` đã biên dịch và kiểm tra lint thành công, nhưng `vsim.exe` bị chặn bởi lỗi license cục bộ (`Invalid license environment`). Toàn bộ mô phỏng bit-exact, đo độ phủ code (Line / Branch / Toggle) và chứng minh Fault Injection đã được thực thi tự động trên Linux (`ubuntu-latest`) qua GitHub Actions bằng **Icarus Verilog 12.0** và **Verilator 5.032**.

---

## 1. Công cụ & Trạng thái Biên dịch / Lint

| Công cụ | Phiên bản | Phạm vi kiểm tra | Kết quả | Log bằng chứng |
| :--- | :--- | :--- | :--- | :--- |
| **ModelSim SE-64 `vlog`** | `10.6d` (local Windows) | Lint 4 file (`pid_ctrl.v`, `spi_pid_wrapper.v`, `tb_pid_ctrl.v`, `tb_spi_pid_wrapper.v`) với `+cover=bcesft -lint` | **0 Errors, 1 Warning** (`(vlog-2623)` trên dòng `$dumpvars(0, tb_pid_ctrl)` trong testbench) | [`reports/compile_lint.log`](reports/compile_lint.log) |
| **Icarus Verilog** | `12.0 (stable)` (CI `ubuntu-latest`) | Biên dịch `-g2012 -Wall` cho `tb_pid_ctrl` và `tb_spi_pid_wrapper` | **0 Errors, 0 Warnings** | [`reports/iverilog_pid_compile.log`](reports/iverilog_pid_compile.log), [`reports/iverilog_spi_compile.log`](reports/iverilog_spi_compile.log) |
| **Verilator** | `5.032` (CI `ubuntu-latest`) | Biên dịch `--binary --timing --trace --coverage -Wno-fatal` | **0 Errors**, xuất binary mô phỏng + `coverage.dat` | [`reports/verilator_pid_compile.log`](reports/verilator_pid_compile.log), [`reports/verilator_spi_compile.log`](reports/verilator_spi_compile.log) |

---

## 2. Kết quả Mô phỏng Chức năng Bit-Exact

| Testbench | Phạm vi kích thích | Chuẩn đối chiếu | Trạng thái trên Icarus Verilog 12.0 | Trạng thái trên Verilator 5.032 |
| :--- | :--- | :--- | :--- | :--- |
| `tb_pid_ctrl.v` | **16.000 mẫu** (7 kịch bản bay liên hoàn: hover có gió, step roll, yaw spin, stick ngẫu nhiên, windup/bão hòa tích phân, toàn dải ngẫu nhiên, arm/disarm lặp) | Mô hình chuẩn Python Fixed-Point (`vectors.txt`) | **PASS: 16000/16000 mẫu khớp bit-exact** (độ trễ tối đa 20 chu kỳ clock/mẫu) | **PASS: 16000/16000 mẫu khớp bit-exact** (`walltime 0.730 s`) |
| `tb_spi_pid_wrapper.v` | **500 giao dịch SPI Mode 0** (khung 192-bit, bao gồm kiểm tra `clear`, luồng tính toán `sample_valid`, và cờ `read_only`) | Đầu ra mong đợi `m1..m4`, `mix_roll/pitch/yaw` trong `vectors.txt` | **PASS SPI WRAPPER: 500/500 mẫu khớp bit-exact 100%** | **PASS SPI WRAPPER: 500/500 mẫu khớp bit-exact 100%** (`walltime 4.760 s`) |

---

## 3. Phân tích Độ phủ Mã nguồn (Verilator 5.032 Coverage — Gộp 2 Testbench)

Dữ liệu từ `tb_pid_ctrl` (16.000 mẫu) và `tb_spi_pid_wrapper` (500 mẫu) được gộp bằng `verilator_coverage --write merged.dat`, chuyển sang LCOV (`merged.info`) và chú giải từng dòng trong `reports/annotated/`.

| Module RTL | LCOV Line (`DA`) | Verilator Line (`v_line`) | Verilator Branch (`v_branch`) | Verilator Toggle (`v_toggle`) | Tổng điểm Coverage (`All Points`) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **`ic/rtl/pid_ctrl.v`** | **151 / 153 (98,69%)** | **92 / 98 (93,88%)** | **18 / 20 (90,00%)** | **1.958 / 2.100 (93,24%)** | **2.068 / 2.218 (93,24%)** |
| **`ic/rtl/spi_pid_wrapper.v`** | **61 / 61 (100,00%)** | **5 / 5 (100,00%)** | **8 / 8 (100,00%)** | **496 / 613 (80,91%)** *(100% bit chức năng)* | **509 / 626 (81,31%)** |

### Giải trình minh bạch từng dòng / điểm chưa đạt ngưỡng

1. **`ic/rtl/spi_pid_wrapper.v`**:
   - **Line & Branch Coverage đạt 100,00%** (61/61 dòng LCOV, 5/5 điểm nhánh `v_line`, 8/8 nhánh `v_branch`).
   - **117 điểm Toggle chưa kích (`tx_shift[116:0]`)**: Trong kiến trúc khung truyền MISO 192-bit (dòng 98–99), các trường dữ liệu thực chiếm 75 bit cao `[191:117]` (`busy_w`, `m1..m4`, `mix_r/p/y`), còn 117 bit thấp `[116:0]` được **nối cứng `117'd0` (zero padding)**. Do luôn bằng `0` và chỉ dịch bit `0` vào ở cạnh xuống SPI, `[116:0]` không bao giờ đổi trạng thái về mặt cấu trúc. Toàn bộ **496 / 496 bit chức năng còn lại** (bao gồm `sclk_sync`, `csn_sync`, `rx_shift`, `bit_cnt`, dây ghép vào `u_pid_core`) đều đạt **100% toggle**.
   - Các dòng đánh dấu `%` (< 10 lần hit trong file `annotated/spi_pid_wrapper.v`) là khối khởi tạo reset bất đồng bộ (`rst_n`: 1 lần reset trong suốt bài test = 4 hit nhánh reset tại dòng 59–61, 90–93) và dây `w_clear` (2 lần phát lệnh xóa trạng thái PID ở đầu chuỗi mẫu).

2. **`ic/rtl/pid_ctrl.v`**:
   - **2 dòng LCOV chưa chạy (151/153 = 98,69%)**:
     - **Dòng 103 (`shr = x >>> n;`)** trong hàm `SHR`: nằm ở nhánh `else` của `if (ROUND != 0)`. Vì bản Config B đang sử dụng `ROUND = 1` trong `pid_params.vh`, nhánh không làm tròn bị loại cố định tại thời điểm biên dịch.
     - **Dòng 259 (`default: state <= S_IDLE;`)**: nhánh phòng vệ trong `case (state)`. Máy trạng thái FSM gồm đúng 8 trạng thái (`0..7` mã hóa 3-bit đầy đủ), nên trạng thái `default` không thể xuất hiện khi chip vận hành bình thường sau reset.
   - **Chênh lệch trên `v_line` (92/98) & `v_branch` (18/20)**: Gộp từ 2 thực thể (`tb_pid_ctrl.dut` 16.000 mẫu và `u_pid_core` 500 mẫu của wrapper). Trong 500 mẫu đầu tiên qua SPI (kịch bản hover nhẹ), đầu ra chưa chạm ngưỡng bão hòa motor `> 2000`, nên `motor_clamp` (dòng 161–162) và một vài bit `in_sp` của thực thể `u_pid_core` không kích hết dù đã được phủ ở thực thể `tb_pid_ctrl.dut`.
   - **142 điểm Toggle chưa kích trong `v_toggle` (1.958/2.100)**: Tập trung ở các bit cao có giới hạn toán học/hằng số cố định:
     - `sat_abs[24:12]` và `mag[24:6]`: do `sat_w` bị kẹp trong biên `±U_LIM = ±16.000` (tối đa 14 bit + dấu) và `mag = sat_abs >>> 6` (`16.000 >> 6 = 250 < 2^8`), các bit cao vượt ngưỡng biên vật lý luôn giữ giá trị `0`.
     - `t_s[12:11]`: ghép cứng `{2'b00, thr_c}` nên 2 bit MSB luôn bằng `0`.
     - `lim[9,8,2,0]`: hằng số giới hạn mixer `MIX_LIM0/1/2` cố định theo từng trục nên các bit giống nhau ở cả 3 trục không bao giờ đảo trạng thái.

---

## 4. Bằng chứng Fault Injection (3 Ca Tiêm Lỗi Độc Lập)

Để chứng minh testbench thực sự phát hiện sai lệch bit đơn (`±1 LSB`) chứ không "tự pass giả", pipeline đã tạo các bản sao vector tạm thời (`/tmp/vec_fi*.txt`, **không chạm vào file `ic/rtl/*.v` hay `ic/tb/vectors.txt` gốc**) và tiêm lỗi đúng 1 đơn vị tại 3 vị trí khác nhau:

| Mã ca | Vị trí tiêm lỗi (1-based line) | Mức đột biến | Testbench mục tiêu | Kết quả phát hiện |
| :--- | :--- | :---: | :--- | :--- |
| **FI-1** | Cột `m1` tại dòng 2 (`index 1`) | `1505 -> 1506` (`+1 µs`) | `tb_pid_ctrl.v` (16.000 mẫu) | **BẮT ĐƯỢC 100%** — `FAIL: 1/16000 mau lech` tại `kich ban 1 mau 1` |
| **FI-2** | Cột `mix_yaw` tại dòng 5001 (`index 5000`) | `80 -> 81` (`+1 µs`) | `tb_pid_ctrl.v` (16.000 mẫu) | **BẮT ĐƯỢC 100%** — `FAIL: 1/16000 mau lech` tại `kich ban 3 mau 5000` |
| **FI-3** | Cột `m4` tại dòng 11 (`index 10`) | `1501 -> 1500` (`-1 µs`) | `tb_spi_pid_wrapper.v` (`+N=50`) | **BẮT ĐƯỢC 100%** — `FAIL SPI WRAPPER: 1/50 mau lech` tại `mau 10` |

**Trích xuất log chạy thực tế ([`reports/fault_injection.log`](reports/fault_injection.log)):**

```text
--- FI-1: Corrupt m1 (+1) at vector line 2 (index 1, col 12) -> Core PID ---
Original val=1505, Mutated val=1506
Exit code: 0, Caught by TB: True
LECH kich ban 1 mau 1: RTL mix=2,3,0 m=1505,1501,1495,1499 | mong doi mix=2,3,0 m=1506,1501,1495,1499
----------------------------------------------------------------
7 kich ban, 16000 mau, do tre toi da 20 chu ky clock / mau
FAIL: 1/16000 mau lech
----------------------------------------------------------------

--- FI-2: Corrupt mix_yaw (+1) at vector line 5001 (index 5000, col 11) -> Core PID ---
Original val=80, Mutated val=81
Exit code: 0, Caught by TB: True
LECH kich ban 3 mau 5000: RTL mix=1,-1,80 m=1420,1578,1420,1582 | mong doi mix=1,-1,81 m=1420,1578,1420,1582
----------------------------------------------------------------
7 kich ban, 16000 mau, do tre toi da 20 chu ky clock / mau
FAIL: 1/16000 mau lech
----------------------------------------------------------------

--- FI-3: Corrupt m4 (-1) at vector line 11 (index 10, col 15) -> SPI Wrapper (+N=50) ---
Original val=1501, Mutated val=1500
Exit code: 0, Caught by TB: True
SPI LECH mau 10: got m=1499,1499,1501,1501 | exp m=1499,1499,1501,1500
----------------------------------------------------------------
FAIL SPI WRAPPER: 1/50 mau lech
----------------------------------------------------------------
```

---

## 5. Kết luận & Độ tin cậy Cho Vòng Bán Kết

- **Độ chính xác logic:** Toàn bộ lõi tính toán `pid_ctrl` và lớp giao tiếp `spi_pid_wrapper` đã được chứng minh **khớp bit-exact 100%** trên **cả 2 simulator độc lập** (`Icarus Verilog 12.0` và `Verilator 5.032`) ở 16.000 mẫu lõi và 500 giao dịch SPI.
- **Khả năng phát hiện lỗi:** **3/3 ca tiêm lỗi ±1 LSB** đều bị testbench phát hiện chính xác tại đúng mẫu, đúng trục, đúng động cơ.
- **Độ phủ kiểm thử:** `spi_pid_wrapper` đạt **100% Line & Branch Coverage**, `pid_ctrl` đạt **98,69% LCOV Line Coverage**; mọi điểm chưa hit đều có lý do cấu trúc rõ ràng (`ROUND=1`, trạng thái `default` phòng vệ, vùng zero-padding 117 bit của khung MISO, và các bit MSB bị kẹp bởi `U_LIM`/`MIX_LIM`).
