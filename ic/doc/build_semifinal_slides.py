"""Thiet ke va xuat bo Slide Bao Cao Ban Ket 14 Trang (HTML + PDF 16:9) cho nhom FPOLY UAV.

Cap nhat day du ket qua Thiet ke Vat ly SkyWater 130nm (sky130A: GDSII, DRC=0, LVS PASS),
nhan manh Thanh pho Xanh va tich hop khung Video Demo 1080p cho ban .pptx.

Chay: python ic/doc/build_semifinal_slides.py
"""
import base64
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
PNG_DIR = os.path.join(HERE, 'png')
PNR_DIR = os.path.abspath(os.path.join(HERE, '..', 'pnr', 'results', 'sky130A'))
GDS_PKG_DIR = os.path.abspath(os.path.join(HERE, '..', '..', '03_THIET_KE_VAT_LY_SKY130A_GDSII'))


def layout_png(design, name):
    repo = os.path.join(PNR_DIR, f'sky130-{design}-signoff', 'images', name)
    return repo if os.path.exists(repo) else os.path.join(GDS_PKG_DIR, design, name)
HTML_OUT = os.path.join(HERE, 'FPOLY_UAV_Bao_Cao_Ban_Ket_Slides.html')
PDF_OUT = os.path.join(HERE, 'FPOLY_UAV_Bao_Cao_Ban_Ket_Slides.pdf')
EDGE = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'


def img_b64_path(path):
    if not os.path.exists(path):
        return ''
    with open(path, 'rb') as f:
        data = base64.b64encode(f.read()).decode('ascii')
    return f'data:image/png;base64,{data}'


def img_b64(filename):
    return img_b64_path(os.path.join(PNG_DIR, filename))


def build_html():
    b64_block = img_b64('block_diagram.png')
    b64_fsm = img_b64('fsm_timeline.png')
    b64_step = img_b64('step_roll.png')
    b64_drone = img_b64('wiring_drone.png')
    b64_s3 = img_b64('wiring_s3.png')
    b64_wave = img_b64('waveform_zoom.png')
    b64_gds_wrap_full = img_b64_path(layout_png('spi_pid_wrapper', 'spi_pid_wrapper_layout_full.png'))
    b64_gds_wrap_zoom = img_b64_path(layout_png('spi_pid_wrapper', 'spi_pid_wrapper_layout_zoom.png'))
    b64_gds_core_full = img_b64_path(layout_png('pid_ctrl', 'pid_ctrl_layout_full.png'))

    html = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>Báo Cáo Bán Kết — Thiết Kế Vi Mạch Điều Khiển Bay FPOLY UAV (14 Slides)</title>
<style>
  @page {{
    size: 297mm 167.0625mm;
    margin: 0;
  }}
  * {{
    box-sizing: border-box;
    margin: 0;
    padding: 0;
  }}
  body {{
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif;
    background: #1e2229;
    color: #18212f;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .deck {{
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 24px;
    padding: 24px 0;
  }}
  .slide {{
    width: 297mm;
    height: 167.0625mm;
    background: #fbf8f3;
    position: relative;
    overflow: hidden;
    padding: 8.5mm 14mm 7.5mm 14mm;
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    page-break-after: always;
    box-shadow: 0 12px 36px rgba(0,0,0,0.45);
  }}
  @media print {{
    body {{ background: none; }}
    .deck {{ gap: 0; padding: 0; }}
    .slide {{ box-shadow: none; }}
  }}

  /* Typography matching BTC template */
  .kicker {{
    font-size: 9.8pt;
    font-weight: 800;
    color: #c86428;
    letter-spacing: 0.8px;
    text-transform: uppercase;
    margin-bottom: 1.2mm;
  }}
  .slide-title {{
    font-size: 21.5pt;
    font-weight: 800;
    color: #141c2b;
    line-height: 1.15;
    margin-bottom: 2.2mm;
  }}
  .slide-sub {{
    font-size: 11pt;
    color: #4a5568;
    margin-bottom: 2mm;
  }}
  .slide-footer {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 8.8pt;
    color: #718096;
    border-top: 1px solid #e2ded6;
    padding-top: 1.8mm;
    margin-top: auto;
  }}

  /* Flow diagram (Slide 2 - exact match to Image 1) */
  .flow-container {{
    display: flex;
    flex-direction: column;
    gap: 3.2mm;
    margin: 1mm 0;
  }}
  .flow-row {{
    display: grid;
    grid-template-columns: 25mm repeat(6, 1fr);
    align-items: center;
    gap: 3mm;
  }}
  .flow-label {{
    font-size: 12pt;
    font-weight: 800;
  }}
  .flow-box {{
    height: 18.5mm;
    border-radius: 7px;
    padding: 2mm 2.5mm;
    display: flex;
    flex-direction: column;
    justify-content: center;
    align-items: center;
    text-align: center;
    position: relative;
  }}
  .flow-box .fb-title {{
    font-size: 9.8pt;
    font-weight: 800;
    line-height: 1.15;
  }}
  .flow-box .fb-sub {{
    font-size: 7.6pt;
    margin-top: 1mm;
    opacity: 0.92;
    line-height: 1.12;
  }}
  .fb-done {{
    background: #132238;
    color: #ffffff;
    border: 2px solid #132238;
  }}
  .fb-active {{
    background: #dc7629;
    color: #ffffff;
    border: 2px solid #dc7629;
  }}
  .fb-plan {{
    background: #ffffff;
    color: #1e293b;
    border: 2px dashed #94a3b8;
  }}
  .flow-legend {{
    display: flex;
    gap: 7mm;
    align-items: center;
    font-size: 9.5pt;
    padding-left: 28mm;
  }}
  .legend-dot {{
    width: 12px;
    height: 12px;
    border-radius: 3px;
    display: inline-block;
    vertical-align: middle;
    margin-right: 5px;
  }}

  /* Grid & Cards */
  .grid-2 {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 5mm;
    flex: 1;
  }}
  .grid-2-wide-left {{
    display: grid;
    grid-template-columns: 1.24fr 0.76fr;
    gap: 5mm;
    flex: 1;
  }}
  .grid-2-wide-right {{
    display: grid;
    grid-template-columns: 0.82fr 1.18fr;
    gap: 5mm;
    flex: 1;
  }}
  .grid-3 {{
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 4.5mm;
  }}
  .grid-4 {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 4mm;
  }}
  .card {{
    background: #ffffff;
    border: 1.5px solid #e2ded6;
    border-radius: 8px;
    padding: 3mm 3.8mm;
  }}
  .card-dark {{
    background: #132238;
    color: #ffffff;
    border-radius: 8px;
    padding: 3mm 3.8mm;
  }}
  .card-accent {{
    background: #fff4eb;
    border-left: 4px solid #d97328;
    border-radius: 6px;
    padding: 2.2mm 3.5mm;
  }}
  .card-title {{
    font-size: 10.8pt;
    font-weight: 800;
    color: #132238;
    margin-bottom: 1.4mm;
  }}
  .card-dark .card-title {{
    color: #f6ad55;
  }}
  ul.clean {{
    list-style: none;
  }}
  ul.clean li {{
    font-size: 9.4pt;
    line-height: 1.35;
    margin-bottom: 1.2mm;
    padding-left: 3.6mm;
    position: relative;
  }}
  ul.clean li::before {{
    content: "▸";
    position: absolute;
    left: 0;
    color: #d97328;
    font-weight: bold;
  }}
  ul.check-list {{
    list-style: none;
  }}
  ul.check-list li {{
    font-size: 9.3pt;
    line-height: 1.38;
    margin-bottom: 1.5mm;
    padding-left: 5mm;
    position: relative;
  }}
  ul.check-list li::before {{
    content: "☑";
    position: absolute;
    left: 0;
    color: #1f7a3f;
    font-weight: bold;
  }}
  code {{
    font-family: Consolas, 'JetBrains Mono', monospace;
    font-size: 8.9pt;
    background: #edf2f7;
    color: #1a202c;
    padding: 1px 4px;
    border-radius: 3px;
  }}
  .card-dark code {{
    background: #2d3748;
    color: #fbd38d;
  }}

  /* Comparison Table (Slide 7 - exact match to Image 2) */
  table.comp-table {{
    width: 100%;
    border-collapse: collapse;
    background: #ffffff;
    font-size: 8.8pt;
  }}
  table.comp-table th {{
    background: #dedad2;
    color: #141c2b;
    font-weight: 800;
    text-align: left;
    padding: 1.8mm 2.4mm;
    border: 1px solid #b8b2a6;
  }}
  table.comp-table td {{
    padding: 1.6mm 2.4mm;
    border: 1px solid #c8c2b6;
    vertical-align: middle;
  }}
  table.comp-table tr.our-row td {{
    background: #faeadd;
    font-weight: 700;
    color: #141c2b;
  }}
  table.comp-table tr.our-row-b td {{
    background: #fdf3eb;
    font-weight: 600;
  }}
  table.comp-table tr.mcu-row td {{
    background: #f0f4f8;
  }}
  .img-fit {{
    width: 100%;
    height: auto;
    border-radius: 6px;
    border: 1px solid #dcd7ce;
    background: #ffffff;
  }}
  .num-badge {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: #ea8030;
    color: #141c2b;
    font-weight: 900;
    font-size: 10pt;
    margin-right: 5px;
    flex-shrink: 0;
  }}
  .tag-pill {{
    display: inline-block;
    padding: 1px 6px;
    border-radius: 4px;
    font-size: 7.5pt;
    font-weight: 700;
    background: #132238;
    color: #fbd38d;
    margin-top: 2px;
  }}
</style>
</head>
<body>
<div class="deck">

<!-- ========================================================= SLIDE 1: COVER + ONE-LINE PITCH ========================================================= -->
<section class="slide" style="background: linear-gradient(135deg, #101d30 0%, #1a2e49 100%); color: #ffffff;">
  <div>
    <div class="kicker" style="color: #f6ad55;">CUỘC THI THIẾT KẾ VI MẠCH CHO ĐÔ THỊ THÔNG MINH LẦN 3 · BẢNG SINH VIÊN · BÁO CÁO BÁN KẾT</div>
    <h1 class="slide-title" style="color: #ffffff; font-size: 26pt; margin-top: 1.5mm;">
      THIẾT KẾ VI MẠCH ĐIỀU KHIỂN BAY SỐ (<code style="font-size:22pt;">pid_ctrl</code>)<br/>
      CHO UAV QUADCOPTER TRONG ĐÔ THỊ THÔNG MINH
    </h1>
    <!-- One-line pitch required by BTC Checklist -->
    <div style="background: rgba(237,137,54,0.18); border-left: 4px solid #f6ad55; padding: 2.5mm 4mm; border-radius: 6px; margin-top: 2mm;">
      <p style="font-size: 10.8pt; color: #fefcbf; line-height: 1.35;">
        <b>Câu giới thiệu một dòng (One-Line Pitch):</b> Chuyển hóa thuật toán điều khiển bay PID 3 trục + Mixer đã bay thực tế trên STM32 thành <b>vi mạch số cố định không phép chia, dùng chung 1 bộ nhân</b> (<code>spi_pid_wrapper</code> / <code>pid_ctrl</code>), hoàn thành chu kỳ tính trong <b>2,0 µs (@ 10 MHz)</b> với năng lượng <b>1,485 nJ/loop</b> — tiết kiệm <b>~1.480×</b> so với MCU và đã hoàn tất <b>GDSII Sky130A (0 DRC · LVS PASS)</b>.
      </p>
    </div>
  </div>

  <div class="grid-4" style="margin: 2.5mm 0;">
    <div class="card-dark" style="background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.18);">
      <div class="card-title">1. Tầng AI / LLM &amp; GCS</div>
      <ul class="clean" style="color: #e2e8f0;">
        <li>Trợ lý giọng nói tiếng Việt <b>Gemini Live</b> ra lệnh tác chiến đô thị.</li>
        <li>Buồng lái mô phỏng 3D <b>Three.js</b> + liên kết kiểm thử <code>$SIMTEL</code>.</li>
      </ul>
    </div>
    <div class="card-dark" style="background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.18);">
      <div class="card-title">2. Tầng PCB &amp; Tay Cầm</div>
      <ul class="clean" style="color: #e2e8f0;">
        <li>Bo mạch <b>Altium Custom PCB</b> tự thiết kế hoàn chỉnh.</li>
        <li>Màn hình PFD <b>ILI9341</b> + OLED, giao thức chung <code>RF_Protocol.h</code>.</li>
      </ul>
    </div>
    <div class="card-dark" style="background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.18);">
      <div class="card-title">3. Tầng UAV Quad Thực Tế</div>
      <ul class="clean" style="color: #e2e8f0;">
        <li>Khung Carbon <b>Inventor 3D</b>, IMU <b>BNO085</b> (400 Hz) + GPS.</li>
        <li>Baseline MCU: <b>STM32F103C8</b> chạy <code>Flight.cpp</code> đã bay thực tế.</li>
      </ul>
    </div>
    <div class="card-dark" style="background: rgba(237,137,54,0.24); border: 2px solid #f6ad55;">
      <div class="card-title" style="color: #fbd38d;">4. Tầng Vi Mạch Số (Trọng Tâm)</div>
      <ul class="clean" style="color: #ffffff;">
        <li>RTL <code>pid_ctrl.v</code> + <code>spi_pid_wrapper.v</code> (8-pin SPI).</li>
        <li><b>PASS 16.000/16.000</b> bit-exact, <b>Sky130A GDSII</b>: <b>0 DRC · Netgen LVS PASS</b>.</li>
      </ul>
    </div>
  </div>

  <div class="slide-footer" style="border-top-color: rgba(255,255,255,0.18); color: #a0aec0;">
    <div><b>Nhóm FPOLY UAV (ReShape Lab)</b> · Bộ môn Điện – Cơ khí, FPT Polytechnic Đà Nẵng</div>
    <div>Slide 1 / 14</div>
  </div>
</section>

<!-- ========================================================= SLIDE 2: FLOW + SPEC WITH CONDITIONS (IMAGE 1 + CHECKLIST) ========================================================= -->
<section class="slide">
  <div>
    <div class="kicker">PHẦN 1 · TỪ SPEC ĐẾN SILICON</div>
    <h2 class="slide-title">Mở đầu bằng: dự án đang ở đâu trên flow &amp; Bảng Spec</h2>
  </div>

  <div class="flow-container">
    <div class="flow-row">
      <div class="flow-label" style="color: #1e4e8c;">Digital<br/><span style="font-size:8.5pt; font-weight:600; color:#4a5568;">(pid_ctrl IP)</span></div>
      <div class="flow-box fb-done">
        <div class="fb-title">Spec &amp; architecture</div>
        <div class="fb-sub">400Hz IMU, Python Q.10, 1-Multiplier FSM</div>
      </div>
      <div class="flow-box fb-done">
        <div class="fb-title">RTL</div>
        <div class="fb-sub">pid_ctrl.v + SPI wrap<br/>vlog -lint 0 warning</div>
      </div>
      <div class="flow-box fb-done">
        <div class="fb-title">Verification</div>
        <div class="fb-sub">Bit-exact PASS<br/>16.000 / 16.000 mẫu</div>
      </div>
      <div class="flow-box fb-done">
        <div class="fb-title">Synthesis &amp; STA</div>
        <div class="fb-sub">LibreLane Sky130A<br/>9/9 PVT Corners MET</div>
      </div>
      <div class="flow-box fb-done">
        <div class="fb-title">P&amp;R, DRC/LVS</div>
        <div class="fb-sub">Magic/KLayout DRC=0<br/>Netgen LVS Match</div>
      </div>
      <div class="flow-box fb-done">
        <div class="fb-title">GDSII Tape-out</div>
        <div class="fb-sub">Xuất 2 GDSII thật +<br/>Kế hoạch FPGA HIL</div>
      </div>
    </div>

    <div class="flow-row">
      <div class="flow-label" style="color: #b85d19;">System<br/><span style="font-size:8.5pt; font-weight:600; color:#4a5568;">(UAV &amp; PCB)</span></div>
      <div class="flow-box fb-done">
        <div class="fb-title">UAV &amp; MCU Baseline</div>
        <div class="fb-sub">STM32F103 Flight.cpp<br/>&amp; Khung Carbon 3D</div>
      </div>
      <div class="flow-box fb-done">
        <div class="fb-title">Schematic &amp; PCB</div>
        <div class="fb-sub">Altium Custom PCB<br/>Tay cầm &amp; Mạch bay</div>
      </div>
      <div class="flow-box fb-done">
        <div class="fb-title">3D HIL Simulator</div>
        <div class="fb-sub">GCS Three.js +<br/>$SIMTEL Serial Link</div>
      </div>
      <div class="flow-box fb-done">
        <div class="fb-title">MCU vs. ASIC Benchmark</div>
        <div class="fb-sub">1,485 nJ vs 2.197,8 nJ<br/>(~1.480× tiết kiệm)</div>
      </div>
      <div class="flow-box fb-done">
        <div class="fb-title">SPI Slave Wrapper</div>
        <div class="fb-sub">Đóng gói 8-pin SPI<br/>GDSII 0 DRC / LVS OK</div>
      </div>
      <div class="flow-box fb-plan">
        <div class="fb-title">Closed-Loop HIL</div>
        <div class="fb-sub">Nạp FPGA nối ESP32<br/>bay thử Chung kết</div>
      </div>
    </div>

    <div class="flow-legend">
      <div><span class="legend-dot" style="background:#132238;"></span><b>Đã xong (Hoàn thành 100% đến GDSII)</b></div>
      <div><span class="legend-dot" style="background:#dc7629;"></span><b>Đang tối ưu thêm</b></div>
      <div><span class="legend-dot" style="border:2px dashed #94a3b8; background:#fff;"></span><b>Kế hoạch Vòng Chung kết (FPGA HIL)</b></div>
    </div>
  </div>

  <!-- Spec Table with Exact Numbers & Operating Conditions (BTC Checklist requirement) -->
  <div class="card" style="padding: 2mm 3mm;">
    <div style="font-size:9.8pt; font-weight:800; color:#132238; margin-bottom:1mm;">
      Bảng Spec Thiết kế &amp; Kết quả Post-Layout SkyWater 130 nm (<code>sky130A</code>):
    </div>
    <table class="comp-table" style="font-size:8.4pt;">
      <tr>
        <th>Thông số Spec</th>
        <th>Mục tiêu Thiết kế (Target)</th>
        <th>Kết quả Đạt được (Achieved)</th>
        <th>Điều kiện Đo / Kiểm chứng (Conditions &amp; Level)</th>
      </tr>
      <tr>
        <td><b>Tần số Clock / Latency</b></td>
        <td><code>f_clk = 10 MHz</code> · Latency ≤ 10 µs</td>
        <td><b>20 clk = 2,0 µs · fmax = 65,93 MHz (TT) / 31,99 MHz (SS)</b></td>
        <td><code>[Post-Layout STA]</code> 9/9 PVT corners MET · Chu kỳ IMU <code>2.500 µs (400 Hz)</code></td>
      </tr>
      <tr>
        <td><b>Sai số Lượng tử vs. MCU</b></td>
        <td>Lệch xung Motor ≤ 1 µs (&lt; 1% mẫu)</td>
        <td><b>Cfg A: ≤ 1 µs (0,71%) · Cfg B (GDSII): ≤ 4 µs (0,11° &lt; nhiễu IMU)</b></td>
        <td><code>[Bit-Exact Sim]</code> 16.000 mẫu, 7 kịch bản, dải xung <code>1000..2000 µs</code></td>
      </tr>
      <tr>
        <td><b>Diện tích / Công suất / I/O</b></td>
        <td>Gọn nhẹ, chống Pad-limited, 0 DRC/LVS</td>
        <td><b>0,171 mm² (22.459 GE) · 0,742 mW · 8-pin SPI · 0 DRC/LVS</b></td>
        <td><code>[Sky130A GDSII]</code> <code>spi_pid_wrapper</code> (Cfg B <code>11×23b</code>) @ <code>FF 1,95V</code> / <code>TT 1,80V</code></td>
      </tr>
    </table>
  </div>

  <div class="slide-footer">
    <div>Thiết kế vi mạch cho đô thị thông minh lần 3 · Bảng sinh viên · Nhóm FPOLY UAV</div>
    <div>Slide 2 / 14</div>
  </div>
</section>

<!-- ========================================================= SLIDE 3: SMART CITY + LLM + ASIC ========================================================= -->
<section class="slide">
  <div>
    <div class="kicker">PHẦN 2 · BỐI CẢNH THÀNH PHỐ XANH, ĐÔ THỊ THÔNG MINH &amp; KIẾN TRÚC HỆ THỐNG</div>
    <h2 class="slide-title">UAV Thành phố Xanh: Vì sao cần "Edge AI + Vi mạch PID chuyên dụng"?</h2>
  </div>

  <div class="grid-2-wide-left">
    <div style="display:flex; flex-direction:column; gap:3mm;">
      <div class="card">
        <div class="card-title">1. Bài toán Thành phố Xanh &amp; 2 Tầng Tác vụ trên Drone của nhóm</div>
        <ul class="clean">
          <li><b>Ứng dụng Thành phố Xanh:</b> UAV tuần tra chất lượng không khí, theo dõi mật độ cây xanh, phát hiện sớm điểm cháy &amp; kiểm tra lưới năng lượng sạch — đòi hỏi <b>tiết kiệm năng lượng tối đa</b> để tăng thời gian bay và giảm rác thải pin LiPo.</li>
          <li><b>Tầng Nhận thức &amp; Tính toán Biên (High-Level Edge AI):</b> Nhận lệnh giọng nói tiếng Việt qua <b>Gemini Live</b>, quản lý GPS, Geofence, RTH và Telemetry Wi-Fi/ESP-NOW trên <code>ESP32</code> (jitter từ vài ms đến chục ms).</li>
          <li><b>Tầng Điều khiển Tư thế (Hard Real-Time 400 Hz):</b> Đọc góc nghiêng từ IMU <code>BNO085</code> mỗi <b>2,5 ms</b>, tính PID 3 trục và trộn xung 4 động cơ Brushless. Nếu trễ nhịp, drone lập tức mất ổn định!</li>
        </ul>
      </div>

      <div class="card">
        <div class="card-title">2. Hạn chế của MCU truyền thống (STM32F103C8) &amp; Giải pháp Silicon</div>
        <ul class="clean">
          <li>Hiện tại chip <b>STM32F103C8 (72 MHz, không FPU)</b> phải giả lập phép tính <code>float32</code> bằng phần mềm, tốn ~18,5 µs và tiêu thụ <b>118,8 mW</b> (<code>2.197,8 nJ/loop</code>).</li>
          <li><b>Giải pháp của nhóm:</b> Thay thế hoàn toàn khối <code>UpdatePid() + Mixer</code> bằng <b>chip <code>spi_pid_wrapper</code> / <code>pid_ctrl</code> (Sky130A)</b> — tính xong cả 3 trục trong <b>2,0 µs (@ 10 MHz)</b> chỉ với <b>0,742 mW</b> (<code>1,485 nJ/loop</code>; có thể đạt trung bình <b>~0,76 µW</b> ở 400 Hz khi thêm Clock Gating).</li>
        </ul>
      </div>
    </div>

    <div class="card" style="display:flex; flex-direction:column; justify-content:space-between; align-items:center; text-align:center;">
      <div class="card-title" style="align-self:flex-start;">Kiến trúc Phần cứng Nguyên mẫu đã Chế tạo</div>
      <img src="{b64_drone}" class="img-fit" style="max-height: 80mm; object-fit: contain;"/>
      <p style="font-size: 8.8pt; color: #4a5568; margin-top: 1.5mm;">
        <b>Hình thực tế hệ thống:</b> <code>ESP32</code> thu thập IMU BNO085 + GPS + RF <code>0xBC/0xCD</code>; khối <code>STM32</code> được thay thế trực tiếp qua SPI 8 chân bằng <b>Chip ASIC <code>spi_pid_wrapper</code></b>.
      </p>
    </div>
  </div>

  <div class="slide-footer">
    <div>Thiết kế vi mạch cho đô thị thông minh lần 3 · Bảng sinh viên · Nhóm FPOLY UAV</div>
    <div>Slide 3 / 14</div>
  </div>
</section>

<!-- ========================================================= SLIDE 4: MATH & FIXED POINT ========================================================= -->
<section class="slide">
  <div>
    <div class="kicker">PHẦN 3 · MÔ HÌNH TOÁN HỌC &amp; LƯỢNG TỬ HÓA FIXED-POINT</div>
    <h2 class="slide-title">Biến đổi Đại số Không Phép Chia &amp; Phân tích Độ rộng Bit</h2>
  </div>

  <div class="grid-2">
    <div style="display:flex; flex-direction:column; gap:3mm;">
      <div class="card">
        <div class="card-title">1. Loại bỏ hoàn toàn bộ chia phần cứng (Zero-Divider Datapath)</div>
        <p style="font-size:9.3pt; margin-bottom:1.8mm;">
          Vì IMU BNO085 xuất mẫu đều đặn ở <b>400 Hz (dt = 2.5 ms cố định)</b>, nhóm gộp <code>dt</code> và hệ số khuếch đại đầu ra (<code>OUTPUT_SCALE = 3</code>) vào thẳng hằng số thiết kế:
        </p>
        <table class="comp-table" style="font-size:8.6pt;">
          <tr><th>Đại lượng</th><th>Code STM32 (Float32)</th><th>Vi mạch <code>pid_ctrl</code> (Số nguyên)</th></tr>
          <tr><td>Tích phân</td><td><code>I += e * dt</code> (|I| ≤ 100)</td><td><code>A += e</code> (chỉ cộng, |A| ≤ 40.000)</td></tr>
          <tr><td>Đạo hàm</td><td><code>D = (e - e_prev) / dt</code></td><td><code>ΔE = (e - e_prev) &lt;&lt; FD</code> (không chia)</td></tr>
          <tr><td>Tổng PID</td><td><code>u = (kp·e + ki·I + kd·Df) * 3</code></td><td><code>u' = KP'·e + KI'·A + KD'·Df'</code></td></tr>
          <tr><td>Hệ số gộp</td><td><code>kp=0.6, ki=0.04, kd=0.03</code></td><td><code>KP'=1.8, KI'=0.0003, KD'=36</code></td></tr>
        </table>
      </div>

      <div class="card" style="padding: 2.5mm 3.5mm;">
        <div class="card-title">2. Ba phát hiện kỹ thuật quan trọng từ <code>ic/model/analyze.py</code></div>
        <ul class="clean">
          <li style="font-size:9pt; line-height:1.3;"><b>Shift riêng cho từng hệ số (Per-Gain Shift):</b> Vì <code>KI' = 0.0003</code> (shift 25) và <code>KD' = 36</code> (shift 12) lệch nhau <b>5 bậc độ lớn (10<sup>5</sup>)</b>, dùng chung định dạng Q sẽ gây tràn hoặc mất sạch tích phân.</li>
          <li style="font-size:9pt; line-height:1.3;"><b>Khâu D quyết định số bit đầu vào (<code>FE = 10</code>):</b> <code>KD' = 36</code> nhân sai số lượng tử góc lên 36 lần. Chọn <code>Q.10</code> (bước 0.001°) giúp sai lệch xung motor ≤ <b>1 µs</b>.</li>
          <li style="font-size:9pt; line-height:1.3;"><b>Làm tròn 1/2 LSB (<code>ROUND = 1</code>) là bắt buộc:</b> Cộng <code>1 &lt;&lt; (n-1)</code> trước khi dịch phải giúp đạt chuẩn (lệch 1 µs ở 0.71% chu kỳ); nếu cắt (floor) sai số vọt lên 2 µs.</li>
        </ul>
      </div>
    </div>

    <div class="card" style="display:flex; flex-direction:column; justify-content:space-between; align-items:center;">
      <div class="card-title" style="align-self:flex-start;">Đáp ứng vòng kín: Float32 (STM32) vs. Fixed-Point (Chip)</div>
      <img src="{b64_step}" class="img-fit" style="max-height: 62mm; object-fit: contain;"/>
      <div class="card-accent" style="width:100%;">
        <p style="font-size:8.9pt;">
          <b>Kiểm chứng điều khiển học:</b> Đáp ứng bước góc Roll (0° → 20° → −10°) của <b>Cấu hình A</b> (lệch max 0.013°) và <b>Cấu hình B</b> (lệch max 0.11°) trùng khít với đường Float32 của STM32, nhỏ hơn nhiều so với nhiễu nền IMU BNO085 (~0.3°).
        </p>
      </div>
    </div>
  </div>

  <div class="slide-footer">
    <div>Thiết kế vi mạch cho đô thị thông minh lần 3 · Bảng sinh viên · Nhóm FPOLY UAV</div>
    <div>Slide 4 / 14</div>
  </div>
</section>

<!-- ========================================================= SLIDE 5: RTL ARCHITECTURE ========================================================= -->
<section class="slide">
  <div>
    <div class="kicker">PHẦN 4 · KIẾN TRÚC VI MẠCH SỐ (RTL DESIGN)</div>
    <h2 class="slide-title">Kiến trúc <code>pid_ctrl.v</code>: FSM 20 Chu kỳ &amp; 1 Bộ Nhân Dùng Chung</h2>
  </div>

  <div class="grid-2-wide-right">
    <div style="display:flex; flex-direction:column; gap:3mm;">
      <div class="card">
        <div class="card-title">Tại sao chỉ dùng 1 Bộ Nhân duy nhất?</div>
        <ul class="clean">
          <li>Chu kỳ điều khiển IMU là <b>2.500 µs (400 Hz)</b>, trong khi xung nhịp chip là <b>10 MHz (0,1 µs/clock)</b>.</li>
          <li>Thay vì đặt 3 mạch PID song song tốn 12 bộ nhân, FSM điều phối <b>1 bộ nhân có dấu dùng chung</b> (<code>14×29b</code> ở Cấu hình A; <code>11×23b</code> ở Cấu hình B đã tape-out Sky130A) tính tuần tự <code>Roll → Pitch → Yaw</code>.</li>
          <li>Mỗi trục cần 6 trạng thái (<code>LOAD → FILT → P → I → D → SAT</code>, kẹp bão hòa <code>|u'| ≤ 250</code>). Tổng thời gian tính 3 trục + Mixer là <b>20 clock = 2,0 µs</b> (<code>0,08%</code> chu kỳ điều khiển).</li>
        </ul>
      </div>

      <div class="card">
        <div class="card-title">Lịch trình 20 chu kỳ clock (Pipeline 1-Multiplier)</div>
        <img src="{b64_fsm}" class="img-fit" style="max-height: 40mm; object-fit: contain;"/>
      </div>
    </div>

    <div class="card" style="display:flex; flex-direction:column; justify-content:space-between; align-items:center;">
      <div class="card-title" style="align-self:flex-start;">Sơ đồ khối chi tiết Datapath &amp; FSM (<code>ic/rtl/pid_ctrl.v</code>)</div>
      <img src="{b64_block}" class="img-fit" style="max-height: 90mm; object-fit: contain;"/>
    </div>
  </div>

  <div class="slide-footer">
    <div>Thiết kế vi mạch cho đô thị thông minh lần 3 · Bảng sinh viên · Nhóm FPOLY UAV</div>
    <div>Slide 5 / 14</div>
  </div>
</section>

<!-- ========================================================= SLIDE 6: DSE & VERIFICATION ========================================================= -->
<section class="slide">
  <div>
    <div class="kicker">PHẦN 5 · DESIGN SPACE EXPLORATION &amp; VERIFICATION</div>
    <h2 class="slide-title">Đánh đổi Thiết kế (Cấu hình A vs. B) &amp; Kiểm thử Bit-Exact 16.000 Mẫu</h2>
  </div>

  <div class="grid-2">
    <div class="card" style="display:flex; flex-direction:column; justify-content:space-between;">
      <div>
        <div class="card-title">1. Khảo sát không gian thiết kế (Tham số hóa tự động qua Python)</div>
        <p style="font-size:9.2pt; margin-bottom:2mm;">
          File <code>pid_params.vh</code> được sinh tự động bởi <code>export_rtl.py</code>, cho phép nhóm tổng hợp song song 2 phiên bản RTL mà không phải sửa tay code Verilog:
        </p>
        <table class="comp-table" style="font-size:8.8pt;">
          <tr>
            <th>Thông số Kiến trúc</th>
            <th>Cấu hình A (Khớp MCU)</th>
            <th>Cấu hình B (Tiết kiệm)</th>
          </tr>
          <tr>
            <td>Độ rộng bit tham số</td>
            <td><code>fe=10, wk=13, fa=13, fd=4, fu=9</code></td>
            <td><code>fe=6, wk=10, fa=8, fd=2, fu=6</code></td>
          </tr>
          <tr>
            <td>Độ rộng cổng vào <code>W_IN</code></td>
            <td>22-bit signed (Q.10)</td>
            <td>18-bit signed (Q.6)</td>
          </tr>
          <tr>
            <td>Kích thước Bộ nhân dùng chung</td>
            <td><b>14 × 29-bit</b> (Tích 43-bit)</td>
            <td><b>11 × 23-bit</b> (Tích 34-bit, Sky130A)</td>
          </tr>
          <tr>
            <td>Thanh ghi trạng thái (3 trục)</td>
            <td>234 Flip-Flops</td>
            <td><b>192 Flip-Flops (−18%)</b></td>
          </tr>
          <tr>
            <td>Lệch xung Motor max vs. Float</td>
            <td><b>≤ 1 µs</b> (0.71% chu kỳ)</td>
            <td>≤ 4 µs (14.1% chu kỳ)</td>
          </tr>
          <tr>
            <td>Lệch góc bay vòng kín max</td>
            <td><b>0.013°</b></td>
            <td><b>0.110°</b> (&lt; nhiễu IMU 0.3°)</td>
          </tr>
        </table>
      </div>
      <div class="card-accent">
        <p style="font-size:8.9pt;">
          <b>Đề xuất tối ưu thêm:</b> Đổi hệ số lọc đạo hàm từ <code>α = 0.2</code> sang phân số nhị phân <code>α = 13/64 = 0.203125</code> giúp giảm <code>FA</code> từ 13 bit xuống <b>6 bit</b> trên cả STM32 lẫn ASIC.
        </p>
      </div>
    </div>

    <div class="card" style="display:flex; flex-direction:column; justify-content:space-between;">
      <div>
        <div class="card-title">2. Chiến lược Verification &amp; Kết quả Thực tế</div>
        <ul class="clean">
          <li><b>7 Kịch bản bay thực chiến (16.000 chu kỳ IMU):</b>
            <br/>(1) Hover có gió nhiễu (2.400 mẫu), (2) Bước nhảy Roll/Pitch (2.400 mẫu), (3) Xoay Yaw (2.400 mẫu), (4) Gạt cần ngẫu nhiên (3.200 mẫu), (5) Kẹt cơ khí gây bão hòa Anti-windup (1.600 mẫu), (6) Ngẫu nhiên toàn dải Worst-case (2.000 mẫu), (7) Arm/Disarm liên tục (2.000 mẫu).</li>
          <li><b>Kiểm tra chéo đa công cụ (Multi-Simulator):</b> Chạy sạch với <code>-Wall</code> và <code>vlog -lint</code> trên <b>Icarus Verilog 14</b>, <b>ModelSim/Questa</b> và <b>Cadence Xcelium</b>.</li>
          <li><b>Tiêm lỗi kiểm chứng Testbench (Fault Injection):</b> Thử sửa sai 1 LSB tại 1 mẫu trong <code>vectors.txt</code> ➔ Testbench lập tức bắt đúng <code>FAIL: 1/16000</code>.</li>
          <li><b>Cải tiến an toàn so với Firmware gốc:</b> Bổ sung chân <code>clear</code> đồng bộ xóa sạch tích phân cũ trước khi Re-arm, khắc phục lỗi tiềm ẩn giữ tích phân trên STM32.</li>
        </ul>
      </div>

      <div class="card-dark" style="font-family: Consolas, monospace; font-size: 8.8pt; line-height: 1.4;">
        <div style="color:#68d391; font-weight:bold;">$ sh ic/sim/run_iverilog.sh</div>
        <div>----------------------------------------------------------------</div>
        <div>7 kich ban, 16000 mau, do tre toi da 20 chu ky clock / mau</div>
        <div style="color:#fbd38d; font-weight:bold;">PASS: 16000/16000 mau khop bit-exact voi mo hinh Python</div>
        <div>----------------------------------------------------------------</div>
      </div>
    </div>
  </div>

  <div class="slide-footer">
    <div>Thiết kế vi mạch cho đô thị thông minh lần 3 · Bảng sinh viên · Nhóm FPOLY UAV</div>
    <div>Slide 6 / 14</div>
  </div>
</section>

<!-- ========================================================= SLIDE 7: COMPARISON TABLE WITH LEVEL & CORNER LABELS (IMAGE 2 + CHECKLIST) ========================================================= -->
<section class="slide">
  <div>
    <div class="kicker">PHẦN 6 · ĐÁNH GIÁ PPA, NORMALIZATION, FOM &amp; NHÃN BẬC/CORNER</div>
    <h2 class="slide-title">Bảng so sánh với published designs (kèm Nhãn bậc, Corner &amp; Nguồn)</h2>
  </div>

  <div>
    <table class="comp-table" style="font-size:8.4pt;">
      <thead>
        <tr>
          <th style="width: 21%;">Design &amp; Nguồn trích dẫn</th>
          <th style="width: 17%;">Node / Nhãn bậc / Corner</th>
          <th style="width: 11%;">Frequency</th>
          <th style="width: 13%;">Area</th>
          <th style="width: 12%;">Power</th>
          <th style="width: 14%;">Performance<br/><span style="font-size:7.6pt; font-weight:600;">(Latency / Loop Rate)</span></th>
          <th style="width: 12%;">FoM ↓<br/><span style="font-size:7.6pt; font-weight:600;">(Energy / 3-axis Loop)</span></th>
        </tr>
      </thead>
      <tbody>
        <tr class="our-row">
          <td><b>Nhóm em — <code>spi_pid_wrapper</code></b><br/><span style="font-size:7.8pt; font-weight:600;">(Chip 8 chân SPI + PID, Cấu hình B)</span></td>
          <td><b>SkyWater 130 nm (sky130A)</b><br/><span class="tag-pill">Post-Layout GDSII · 9 PVT Corners</span></td>
          <td><b>10 MHz</b><br/><span style="font-size:7.6pt;">(fmax 65,9 MHz TT)</span></td>
          <td><b>0,171 mm²</b><br/><span style="font-size:7.6pt;">(9.219 cells · 22.459 GE)</span></td>
          <td><b>0,742 mW</b><br/><span style="font-size:7.6pt;">(Avg ~0,76 µW* khi ICG)</span></td>
          <td><b>2,0 µs / loop</b><br/><span style="font-size:7.6pt;">(500 kLoops/s)</span></td>
          <td><b>1,485 nJ/loop</b><br/><span style="font-size:7.6pt; color:#1f7a3f;">(Tiết kiệm ~1.480×)</span></td>
        </tr>
        <tr class="our-row-b">
          <td><b>Nhóm em — <code>pid_ctrl</code> (IP thuần)</b><br/><span style="font-size:7.8pt;">(3-Axis PID + Mixer, Cấu hình B)</span></td>
          <td><b>SkyWater 130 nm (sky130A)</b><br/><span class="tag-pill">Post-Layout GDSII · 9 PVT Corners</span></td>
          <td><b>10 MHz</b><br/><span style="font-size:7.6pt;">(fmax 73,5 MHz TT)</span></td>
          <td><b>0,159 mm²</b><br/><span style="font-size:7.6pt;">(7.900 cells · 18.153 GE)</span></td>
          <td><b>0,742 mW*</b><br/><span style="font-size:7.6pt;">(đo qua vỏ bọc SPI)</span></td>
          <td><b>2,0 µs / loop</b><br/><span style="font-size:7.6pt;">(500 kLoops/s)</span></td>
          <td><b>1,485 nJ/loop</b><br/><span style="font-size:7.6pt;">(0 DRC · LVS PASS)</span></td>
        </tr>
        <tr>
          <td><b>[1] Lee et al., IEEE Access 2021</b><br/><span style="font-size:7.8pt; color:#4a5568;">Multi-Axis Digital PID ASIC</span></td>
          <td>CMOS 180 nm (1.8V)<br/><span style="font-size:7.6pt; color:#4a5568;">[Post-Layout · TT 25°C]</span></td>
          <td>50 MHz</td>
          <td>0.140 mm²<br/><span style="font-size:7.6pt; color:#4a5568;">(~14.2k GE)</span></td>
          <td>4.20 mW</td>
          <td>0.8 µs / loop<br/><span style="font-size:7.6pt; color:#4a5568;">(1.25 MLoops/s)</span></td>
          <td>3.36 nJ/loop</td>
        </tr>
        <tr>
          <td><b>[2] Hassan et al., IEEE 2020</b><br/><span style="font-size:7.8pt; color:#4a5568;">Parallel Quadcopter PID Core</span></td>
          <td>Xilinx Artix-7 (28 nm)<br/><span style="font-size:7.6pt; color:#4a5568;">[Post-P&amp;R FPGA · 1.0V]</span></td>
          <td>100 MHz</td>
          <td>1,840 LUTs<br/><span style="font-size:7.6pt; color:#4a5568;">+ 3 DSP48 Slices</span></td>
          <td>42.0 mW<br/><span style="font-size:7.6pt; color:#4a5568;">(Dynamic Power)</span></td>
          <td>0.25 µs / loop<br/><span style="font-size:7.6pt; color:#4a5568;">(4.0 MLoops/s)</span></td>
          <td>10.50 nJ/loop</td>
        </tr>
        <tr class="mcu-row">
          <td><b>[3] Software trên CPU/MCU</b><br/><span style="font-size:7.8pt; color:#1e4e8c;">(Baseline thực tế trên Drone nhóm)</span></td>
          <td><b>STM32F103C8T6</b><br/><span style="font-size:7.6pt;">[Measured Silicon · 90nm, 3.3V]</span></td>
          <td><b>72 MHz</b></td>
          <td>—<br/><span style="font-size:7.6pt;">(MCU 48-pin rời)</span></td>
          <td><b>118.8 mW</b><br/><span style="font-size:7.6pt;">(36 mA @ 3.3V)</span></td>
          <td><b>~18.5 µs / loop</b><br/><span style="font-size:7.6pt;">(Float32 phần mềm)</span></td>
          <td><b>2,197.8 nJ/loop</b><br/><span style="font-size:7.6pt; color:#c53030;">(Tốn gấp ~1.480×)</span></td>
        </tr>
      </tbody>
    </table>
  </div>

  <div class="grid-3" style="margin-top: 1.5mm;">
    <div class="card" style="padding: 2mm 3mm;">
      <div style="font-size:9.3pt; font-weight:800; color:#c86428;">So cùng loại &amp; Nguồn trích dẫn</div>
      <p style="font-size:8.2pt; color:#2d3748; margin-top:0.8mm;">
        <b>[1]</b> J. Lee et al., <i>IEEE Access</i> (180nm ASIC PID); <b>[2]</b> M. Hassan et al., <i>IEEE ICAC</i> (Artix-7 FPGA Quadcopter PID); <b>[3]</b> Thực đo trên <code>STM32F103C8</code>; <b>Nhóm em:</b> OpenSTA Post-PnR <code>sky130A</code>.
      </p>
    </div>
    <div class="card" style="padding: 2mm 3mm;">
      <div style="font-size:9.3pt; font-weight:800; color:#c86428;">Normalization (Quy đổi khác Node)</div>
      <p style="font-size:8.2pt; color:#2d3748; margin-top:0.8mm;">
        Quy đổi diện tích qua số cổng chuẩn <b>Gate Equivalents (1 GE = 3,7536 µm² NAND2_1)</b>, hoặc chuẩn hóa Dennard: <code>Area_norm = Area × (L_target / L_ref)²</code>, <code>Power_norm = Power × (V_target / V_ref)² × (L_target / L_ref)</code>.
      </p>
    </div>
    <div class="card" style="padding: 2mm 3mm;">
      <div style="font-size:9.3pt; font-weight:800; color:#c86428;">FoM: Đúng Metric Vi mạch Điều khiển</div>
      <p style="font-size:8.2pt; color:#2d3748; margin-top:0.8mm;">
        Bộ điều khiển bay dùng <b>Năng lượng mỗi chu kỳ 3 trục</b>: <code>FoM = Power × Latency = 0,7424 mW × 2,0 µs = 1,485 nJ/loop</code> (càng nhỏ càng tối ưu cho pin UAV Thành phố Xanh).
      </p>
    </div>
  </div>

  <div class="slide-footer">
    <div>Thiết kế vi mạch cho đô thị thông minh lần 3 · Bảng sinh viên · Nhóm FPOLY UAV</div>
    <div>Slide 7 / 14</div>
  </div>
</section>

<!-- ========================================================= SLIDE 8 (NEW): SKY130A PHYSICAL DESIGN GDSII + DRC + LVS ========================================================= -->
<section class="slide" style="padding: 7mm 14mm 6mm 14mm;">
  <div>
    <div class="kicker">PHẦN 7 · THIẾT KẾ VẬT LÝ SKYWATER 130 nm (sky130A) — CHUẨN BỊ TAPE-OUT</div>
    <h2 class="slide-title" style="font-size: 19.5pt;">Layout GDSII Sky130A: Magic/KLayout DRC = 0 &amp; Netgen LVS PASS</h2>
  </div>

  <div class="grid-2-wide-right" style="gap: 3.5mm; flex: 1;">
    <div style="display:flex; flex-direction:column; gap:2.2mm;">
      <div class="card" style="padding: 2mm 2.8mm;">
        <div class="card-title" style="margin-bottom:0.8mm; font-size:10pt;">1. Cổng Kiểm định Vật lý (Signoff Gates — LibreLane 3.0.17)</div>
        <table class="comp-table" style="font-size:7.8pt;">
          <tr><th>Signoff Gate</th><th><code>spi_pid_wrapper</code> (8-pin)</th><th><code>pid_ctrl</code> (IP Core)</th></tr>
          <tr class="our-row"><td><b>Magic DRC / KLayout DRC</b></td><td><b>0 lỗi</b> (257/257 rules OK)</td><td><b>0 lỗi</b> (257/257 rules OK)</td></tr>
          <tr class="our-row"><td><b>Netgen LVS</b></td><td><b>PASS</b> (7.003 dev / 7.000 net)</td><td><b>PASS</b> (5.845 dev / 5.962 net)</td></tr>
          <tr><td><b>Antenna &amp; KLayout XOR</b></td><td><b>0 vi phạm</b> (6 diodes) · XOR=0</td><td><b>0 vi phạm</b> (5 diodes) · XOR=0</td></tr>
          <tr><td><b>Timing (9 PVT Corners)</b></td><td><b>WNS = 0</b> · fmax 65,9 MHz (TT)</td><td><b>WNS = 0</b> · fmax 73,5 MHz (TT)</td></tr>
          <tr><td><b>Die / Core / Wire / IR Drop</b></td><td>408,5×419,2 µm · 190 mm · 0,05 mV</td><td>393,9×404,6 µm · 168 mm · 1,35 mV</td></tr>
        </table>
      </div>

      <div class="card" style="padding: 2mm 2.5mm; flex:1; display:flex; flex-direction:column; justify-content:space-between;">
        <div class="card-title" style="font-size:9.6pt; margin-bottom:0.8mm;">2. Lõi IP thuần <code>pid_ctrl.gds</code> (10,34 MB · 18.153 GE)</div>
        <div style="display:grid; grid-template-columns: 0.9fr 1.1fr; gap:2.5mm; align-items:center;">
          <img src="{b64_gds_core_full}" style="width:100%; max-height:38mm; object-fit:contain; border-radius:5px; background:#0b0e14;"/>
          <ul class="clean" style="margin:0;">
            <li style="font-size:8.2pt; margin-bottom:0.8mm;"><b>Kích thước:</b> <code>393,90 × 404,62 µm</code> (<code>159.376 µm²</code>, 7.900 cells).</li>
            <li style="font-size:8.2pt; margin-bottom:0.8mm;"><b>I/O &amp; Via:</b> 200 chân tín hiệu, <code>39.783 vias</code>, 0 vi phạm lưới nguồn.</li>
            <li style="font-size:8.2pt; margin-bottom:0;"><b>Tốc độ cực đại:</b> <code>37,06 MHz</code> (SS 100°C) · <code>73,45 MHz</code> (TT) · <code>116,12 MHz</code> (FF).</li>
          </ul>
        </div>
      </div>
    </div>

    <div class="card" style="background:#0f172a; border:1.5px solid #334155; padding: 2.2mm 3mm; display:flex; flex-direction:column; justify-content:space-between;">
      <div style="display:flex; justify-content:space-between; align-items:center;">
        <span style="color:#f8fafc; font-size:9.6pt; font-weight:800;">Layout <code>spi_pid_wrapper.gds</code> (11,76 MB · Sẵn sàng Tape-out)</span>
        <span style="background:#16a34a; color:#ffffff; font-weight:800; font-size:8pt; padding:1.5px 8px; border-radius:10px;">0 DRC · LVS PASS</span>
      </div>
      <div style="display:grid; grid-template-columns: 1fr 1fr; gap:2.5mm; margin: 1mm 0;">
        <div style="text-align:center;">
          <img src="{b64_gds_wrap_full}" style="width:100%; max-height:70mm; object-fit:contain; border-radius:6px; border:1px solid #475569;"/>
          <div style="color:#fbd38d; font-size:8pt; font-weight:700; margin-top:1mm;">Full Die: 408,51 × 419,23 µm (8-pin SPI)</div>
        </div>
        <div style="text-align:center;">
          <img src="{b64_gds_wrap_zoom}" style="width:100%; max-height:70mm; object-fit:contain; border-radius:6px; border:1px solid #475569;"/>
          <div style="color:#93c5fd; font-size:8pt; font-weight:700; margin-top:1mm;">Zoom 25%: Stdcells · Power Stripes · Met1–Met5</div>
        </div>
      </div>
      <div style="background:#1e293b; border-radius:6px; padding:1.4mm 2.5mm; color:#cbd5e1; font-size:8.0pt;">
        <b>Nguồn tái lập (CI):</b> GitHub Actions Run <code>46908163394</code> · <code>ic/pnr/results/sky130A/</code> · Báo cáo: <code>BAO_CAO_THIET_KE_VAT_LY_SKY130.md</code>.
      </div>
    </div>
  </div>

  <div class="slide-footer">
    <div>Thiết kế vi mạch cho đô thị thông minh lần 3 · Bảng sinh viên · Nhóm FPOLY UAV</div>
    <div>Slide 8 / 14</div>
  </div>
</section>

<!-- ========================================================= SLIDE 8: MOT KHUNG QUAY MAN HINH THUYET PHUC (BTC IMAGE 3 MATCH) ========================================================= -->
<section class="slide">
  <div>
    <div class="kicker">PHẦN 7 · KẾT QUẢ MÔ PHỎNG &amp; DEMO TRỰC QUAN (CHUẨN BỐ CỤC HỘI ĐỒNG)</div>
    <h2 class="slide-title">Một khung quay màn hình thuyết phục: Waveform · Log · Phần cứng</h2>
  </div>

  <!-- Dark composite frame matching BTC "Mot khung quay man hinh thuyet phuc" -->
  <div style="background:#0f172a; border-radius:12px; padding:3.5mm; display:grid; grid-template-columns: 1.38fr 0.62fr; gap:3.5mm; flex:1; border:2px solid #334155;">
    <!-- Left column: [1] Waveform + [4] Subtitle -->
    <div style="display:flex; flex-direction:column; justify-content:space-between; gap:2mm;">
      <div style="position:relative; background:#1e293b; border-radius:8px; padding:2mm; border:1px solid #475569;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1mm;">
          <div style="color:#f8fafc; font-size:9.5pt; font-weight:700;">
            <span class="num-badge">1</span>Waveform chọn lọc: <code>pid_ctrl.v</code> xử lý 1 mẫu IMU trong đúng 20 chu kỳ clock (2.0 µs)
          </div>
          <span style="background:#ea8030; color:#141c2b; font-weight:800; font-size:8pt; padding:1px 7px; border-radius:10px;">
            Zoom 20 clk · Cursor @ +2.0 µs
          </span>
        </div>
        <img src="{b64_wave}" style="width:100%; max-height:78mm; object-fit:contain; border-radius:6px;"/>
      </div>

      <!-- [4] Bottom bar: Speed tag + Subtitle -->
      <div style="display:flex; align-items:center; gap:3mm;">
        <div style="background:#ea8030; color:#141c2b; font-weight:900; font-size:9.2pt; padding:2mm 3.5mm; border-radius:8px; white-space:nowrap;">
          Thực thi 1×: 0.42 giây / 16.000 mẫu
        </div>
        <div style="flex:1; background:#1e293b; border:1.5px solid #ea8030; border-radius:8px; padding:2mm 3.5mm; color:#f8fafc; font-size:9.5pt; font-weight:700; display:flex; align-items:center; justify-content:space-between;">
          <span>Output RTL (<code>m1..m4, mix_r/p/y</code>) khớp Bit-Exact 100% với Golden Model Python trên cả 7 kịch bản bay</span>
          <span class="num-badge" style="margin-right:0;">4</span>
        </div>
      </div>
    </div>

    <!-- Right column: [2] Self-checking log + [3] Hardware / Layout -->
    <div style="display:flex; flex-direction:column; justify-content:space-between; gap:2.5mm;">
      <div style="background:#1e293b; border-radius:8px; padding:2.8mm; border:1px solid #475569; font-family:Consolas, monospace;">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:1.5mm; font-family:'Segoe UI', sans-serif;">
          <span style="color:#f8fafc; font-size:9.5pt; font-weight:700;"><span class="num-badge">2</span>Self-checking Testbench Log</span>
          <span style="color:#94a3b8; font-size:8pt;">tb_pid_ctrl.v</span>
        </div>
        <div style="font-size:8.4pt; color:#cbd5e1; line-height:1.38;">
          <div>$ powershell -File ic/sim/run_demo_ban_ket.ps1</div>
          <div style="color:#94a3b8;">[1] hover_gio_nhieu  : 2400/2400 OK</div>
          <div style="color:#94a3b8;">[2] buoc_roll_pitch  : 2400/2400 OK</div>
          <div style="color:#94a3b8;">[3] yaw_quay         : 2400/2400 OK</div>
          <div style="color:#94a3b8;">[4] can_gat_ngau_nhien: 3200/3200 OK</div>
          <div style="color:#94a3b8;">[5] ket_bao_hoa      : 1600/1600 OK</div>
          <div style="color:#94a3b8;">[6..7] worst_case+arm: 4000/4000 OK</div>
          <div style="color:#4ade80; font-size:11pt; font-weight:900; margin-top:1.5mm; background:#052e16; padding:1.5mm 2.5mm; border-radius:5px; border:1px solid #22c55e;">
            PASS 16000 / 16000 test (0 lỗi)
          </div>
        </div>
      </div>

      <div style="background:#1e293b; border-radius:8px; padding:2.5mm; border:1px solid #475569; flex:1; display:flex; flex-direction:column; justify-content:space-between;">
        <div style="display:flex; justify-content:space-between; align-items:center;">
          <span style="color:#f8fafc; font-size:9.5pt; font-weight:700;"><span class="num-badge">3</span>Phần cứng UAV &amp; Tay cầm PCB thật</span>
          <span style="color:#fbd38d; font-size:8pt; font-weight:700;">Real System</span>
        </div>
        <img src="{b64_s3}" style="width:100%; max-height:38mm; object-fit:contain; border-radius:5px; background:#ffffff;"/>
        <p style="font-size:8pt; color:#cbd5e1;">
          Tay cầm <b>Altium Custom PCB</b> + Drone <b>STM32/ESP32</b> + Buồng lái 3D <code>gcs_drone_simulator.html</code>.
        </p>
      </div>
    </div>
  </div>

  <div class="slide-footer">
    <div>Thiết kế vi mạch cho đô thị thông minh lần 3 · Bảng sinh viên · Nhóm FPOLY UAV</div>
    <div>Slide 9 / 14</div>
  </div>
</section>

<!-- ========================================================= SLIDE 10 (NEW): EMBEDDED VIDEO DEMO (1m45s <= 3 min) ========================================================= -->
<section class="slide" style="background: linear-gradient(135deg, #0d192b 0%, #162944 100%); color: #ffffff; padding: 7mm 14mm 6mm 14mm;">
  <div>
    <div class="kicker" style="color: #f6ad55;">PHẦN 8 · VIDEO MÔ TẢ DỰ ÁN &amp; QUÁ TRÌNH THỰC HIỆN (2 PHÚT 44 GIÂY ≤ 3 PHÚT)</div>
    <h2 class="slide-title" style="color: #ffffff; font-size: 18pt; margin-bottom: 0;">Video Demo: Hệ thống UAV · Bit-Exact 16k · Sky130A GDSII (0 DRC · LVS PASS)</h2>
  </div>

  <!-- Exact 16:9 container matching PowerPoint COM placement: Left=134.4pt, Top=86.4pt, W=691.2pt, H=388.8pt -->
  <div style="position: relative; width: 213.8mm; height: 120.3mm; margin: 1.5mm auto 1mm auto; background: #070d17; border: 2px solid #f6ad55; border-radius: 6px; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center;">
    <div style="font-size: 14pt; font-weight: 800; color: #f6ad55; margin-bottom: 2mm;">▶ VIDEO DEMO KỸ THUẬT ĐƯỢC NHÚNG TRỰC TIẾP TRONG FILE .PPTX</div>
    <div style="font-size: 10pt; color: #cbd5e1; max-width: 170mm; line-height: 1.4;">
      <code>FPOLY_UAV_Demo_Ban_Ket_1080p.mp4</code> (1920×1080 H.264 · 2 phút 44 giây · lời bình tiếng Việt + phụ đề)<br/>
      Nhấp nút Play trên trình phát video trong PowerPoint để phát trực tiếp toàn bộ 6 phân cảnh.
    </div>
  </div>

  <div style="display:grid; grid-template-columns: repeat(6, 1fr); gap: 2mm; margin-bottom: 1.5mm;">
    <div style="background:rgba(255,255,255,0.08); border-radius:5px; padding:1.2mm 2mm; font-size:7.6pt; color:#e2e8f0;"><b style="color:#f6ad55;">0:00–0:29</b> Mở đầu &amp; Thành phố Xanh</div>
    <div style="background:rgba(255,255,255,0.08); border-radius:5px; padding:1.2mm 2mm; font-size:7.6pt; color:#e2e8f0;"><b style="color:#f6ad55;">0:29–1:01</b> Drone + Kiến trúc 1-Mul</div>
    <div style="background:rgba(255,255,255,0.08); border-radius:5px; padding:1.2mm 2mm; font-size:7.6pt; color:#e2e8f0;"><b style="color:#f6ad55;">1:01–1:27</b> Sim 16k PASS + Wave</div>
    <div style="background:rgba(255,255,255,0.08); border-radius:5px; padding:1.2mm 2mm; font-size:7.6pt; color:#e2e8f0;"><b style="color:#f6ad55;">1:27–1:59</b> Sky130A GDSII &amp; DRC/LVS</div>
    <div style="background:rgba(255,255,255,0.08); border-radius:5px; padding:1.2mm 2mm; font-size:7.6pt; color:#e2e8f0;"><b style="color:#f6ad55;">1:59–2:25</b> So sánh PPA &amp; FoM</div>
    <div style="background:rgba(255,255,255,0.08); border-radius:5px; padding:1.2mm 2mm; font-size:7.6pt; color:#e2e8f0;"><b style="color:#f6ad55;">2:25–2:44</b> Tổng kết &amp; Chung kết</div>
  </div>

  <div class="slide-footer" style="border-top-color: rgba(255,255,255,0.18); color: #a0aec0;">
    <div>Thiết kế vi mạch cho đô thị thông minh lần 3 · Bảng sinh viên · Nhóm FPOLY UAV</div>
    <div>Slide 10 / 14</div>
  </div>
</section>

<!-- ========================================================= SLIDE 11: DEMO PLAN A / B / C & VIDEO SCRIPT (BTC IMAGE 4 MATCH) ========================================================= -->
<section class="slide">
  <div>
    <div class="kicker">PHẦN 9 · CHIẾN LƯỢC TRÌNH DIỄN THỰC CHIẾN &amp; PHÂN VAI</div>
    <h2 class="slide-title">Demo trực tiếp: luôn có phương án A, B và C</h2>
  </div>

  <!-- 3 Horizontal Boxes A -> B -> C matching BTC slide -->
  <div style="display:grid; grid-template-columns: 1fr 1fr 1fr; gap:5mm; margin: 1mm 0;">
    <div class="card-dark" style="border: 2px solid #132238;">
      <div style="font-size:13pt; font-weight:800; color:#ea8030; margin-bottom:1.5mm;">A · Chạy trực tiếp (Ưu tiên số 1)</div>
      <p style="font-size:9.5pt; color:#e2e8f0; margin-bottom:2mm;">
        <b>Simulation RTL + Buồng lái 3D HIL, kịch bản đã tập:</b>
      </p>
      <ul class="clean" style="color:#cbd5e1;">
        <li>Chạy script 1 lệnh <code>ic/sim/run_demo_ban_ket.ps1</code> kiểm chứng trực tiếp <b>16.000 mẫu PASS</b> cho cả Cấu hình A &amp; B trong 1 giây.</li>
        <li>Mở trực tiếp <code>gcs_drone_simulator.html</code> trên Chrome nối với Tay cầm PCB qua USB Serial (<code>$SIMTEL</code>) để biểu diễn phản hồi PFD &amp; PID.</li>
      </ul>
    </div>

    <div class="card" style="border: 2px solid #cbd5e1;">
      <div style="font-size:13pt; font-weight:800; color:#132238; margin-bottom:1.5mm;">B · Video nhúng sẵn trong .pptx (Slide 10)</div>
      <p style="font-size:9.5pt; color:#334155; margin-bottom:2mm;">
        <b>Phát ngay trong 1 click, nhúng trực tiếp vào file trình chiếu:</b>
      </p>
      <ul class="clean">
        <li>Video <code>FPOLY_UAV_Demo_Ban_Ket_1080p.mp4</code> (2 phút 44 giây, có lời bình + phụ đề) nhúng trực tiếp tại <b>Slide 10</b> của file <code>.pptx</code>, phát offline không phụ thuộc mạng.</li>
        <li><b>0:00–1:01:</b> Ý tưởng Thành phố Xanh + Drone &amp; Kiến trúc 1 bộ nhân.</li>
        <li><b>1:01–1:59:</b> Chạy Testbench 16k + Zoom Layout <b>Sky130A GDSII (0 DRC · LVS PASS)</b>.</li>
        <li><b>1:59–2:44:</b> Biểu đồ FoM (`1,485 nJ/loop`) &amp; Lộ trình Chung kết.</li>
      </ul>
    </div>

    <div class="card" style="border: 2px solid #cbd5e1;">
      <div style="font-size:13pt; font-weight:800; color:#132238; margin-bottom:1.5mm;">C · Screenshot, log, plot</div>
      <p style="font-size:9.5pt; color:#334155; margin-bottom:2mm;">
        <b>Slide dự phòng: GDSII, waveform, log PASS:</b>
      </p>
      <ul class="clean">
        <li>Nhảy trực tiếp tới <b>Slide 8</b> (Layout Sky130A GDSII + DRC/LVS), <b>Slide 9</b> (Waveform 20 clk + Log PASS 16k), <b>Slide 13</b> (STA Timing/Power) và <b>Slide 14</b> (Coverage + SPI 8-pin).</li>
        <li>Toàn bộ hình ảnh xuất ở độ phân giải <b>2K (2560×1440)</b> nhúng sẵn trong file <code>.pptx</code> &amp; <code>.pdf</code>.</li>
      </ul>
    </div>
  </div>

  <!-- Pre-demo checklist bar matching BTC slide -->
  <div style="background:#efeae1; border-radius:8px; padding:3mm 4.5mm; border:1px solid #d6cfc2;">
    <div style="font-size:10.5pt; font-weight:800; color:#141c2b; margin-bottom:1mm;">Trước giờ demo &amp; Phân vai thành viên nhóm FPOLY UAV</div>
    <p style="font-size:9.2pt; color:#334155; line-height:1.4;">
      <b>Chuẩn bị kỹ thuật:</b> File <code>.pptx</code> đã nhúng sẵn video <code>.mp4</code> · File <code>.gds</code> &amp; báo cáo DRC/LVS mở sẵn trên KLayout · Script <code>run_demo_ban_ket.ps1</code> · Cáp USB-C cho tay cầm · Đã tập dượt bấm giờ 3 lần.<br/>
      <b>Phân vai trình bày &amp; Hỏi đáp (Q&amp;A):</b> <b>(1) Hệ thống UAV, PCB &amp; Thành phố Xanh:</b> Nguyễn Trung (Cinq) · <b>(2) Mô hình Fixed-Point, RTL &amp; SPI 8-chân:</b> Thành viên 2 · <b>(3) Verification 16k &amp; Thiết kế Vật lý Sky130A (GDSII/DRC/LVS):</b> Thành viên 3.
    </p>
  </div>

  <div class="slide-footer">
    <div>Thiết kế vi mạch cho đô thị thông minh lần 3 · Bảng sinh viên · Nhóm FPOLY UAV</div>
    <div>Slide 11 / 14</div>
  </div>
</section>

<!-- ========================================================= SLIDE 12: CHECKLIST TRUOC VONG HOAN THIEN SAN PHAM (BTC IMAGE 5 MATCH) ========================================================= -->
<section class="slide">
  <div>
    <div class="kicker">PHẦN 10 · RÀ SOÁT TIÊU CHUẨN HỘI ĐỒNG &amp; LỘ TRÌNH CHUNG KẾT</div>
    <h2 class="slide-title">Checklist trước Vòng hoàn thiện sản phẩm (12 / 12 hạng mục)</h2>
  </div>

  <!-- 3 Columns matching BTC "Checklist truoc Vong hoan thien san pham" -->
  <div class="grid-3" style="flex:1; margin-bottom:2.5mm;">
    <div class="card" style="display:flex; flex-direction:column; justify-content:space-between;">
      <div>
        <div style="font-size:13pt; font-weight:800; color:#141c2b; margin-bottom:2.5mm;">Design &amp; Physical</div>
        <ul class="check-list">
          <li><b>Spec có số và điều kiện:</b> Đã lập bảng Spec tại Slide 2 (<code>10 MHz</code>, <code>20 clk = 2,0 µs</code>, <code>fmax 65,9 MHz</code>, <code>0,171 mm²</code>, <code>0,742 mW</code>).</li>
          <li><b>Slide vị trí trên design flow:</b> Hoàn thành 100% flow đến <b>GDSII SkyWater 130nm</b> (Magic DRC=0, KLayout DRC=0, Netgen LVS PASS).</li>
          <li><b>Mỗi số gắn nhãn bậc, corner:</b> Đã gắn rõ <code>[Bit-Exact Sim]</code>, <code>[Post-Layout · 9 PVT Corners]</code>, <code>[Measured Silicon]</code> tại Slide 7–8.</li>
          <li><b>Bảng so sánh có nguồn:</b> Đã trích dẫn IEEE [1], [2], STM32 [3] và số đo OpenSTA <code>sky130A</code> tại Slide 7.</li>
        </ul>
      </div>
      <div class="card-accent" style="font-size:8.6pt;">
        <b>Trạng thái Design:</b> Đủ cả RTL, Simulation 16k và <b>2 file GDSII sạch DRC/LVS</b> (thang điểm 60/60 mục 2).
      </div>
    </div>

    <div class="card" style="display:flex; flex-direction:column; justify-content:space-between;">
      <div>
        <div style="font-size:13pt; font-weight:800; color:#141c2b; margin-bottom:2.5mm;">Bài trình bày</div>
        <ul class="check-list">
          <li><b>Câu giới thiệu một dòng:</b> Đặt ngay đầu Slide 1 nêu rõ bài toán, giải pháp không bộ chia, <code>1,485 nJ/loop</code> (~1.480× vs MCU) và Sky130A GDSII.</li>
          <li><b>Tập 3 lần, đúng giờ:</b> 12 slide chính + 2 slide Q&amp;A vừa khung 10 phút, mạch lạc từ Ý tưởng Thành phố Xanh ➔ RTL ➔ GDSII.</li>
          <li><b>Phân vai nói và hỏi đáp:</b> Phân công rõ 3 mảng tại Slide 11, khớp 100% số liệu trong báo cáo PDF.</li>
          <li><b>Slide dự phòng: timing, power, coverage:</b> Chuẩn bị đầy đủ số đo Post-Layout tại <b>Slide 13 &amp; Slide 14</b>.</li>
        </ul>
      </div>
      <div class="card-accent" style="font-size:8.6pt;">
        <b>Trạng thái Bài trình bày:</b> Đã xuất đủ <b><code>.pptx</code> (nhúng video)</b>, <code>.pdf</code> và <code>.html</code> 16:9.
      </div>
    </div>

    <div class="card" style="display:flex; flex-direction:column; justify-content:space-between;">
      <div>
        <div style="font-size:13pt; font-weight:800; color:#141c2b; margin-bottom:2.5mm;">Video &amp; demo</div>
        <ul class="check-list">
          <li><b>Video ≤ 3 phút nhúng trong .pptx:</b> Video 1080p dài <b>2 phút 44 giây</b> (lời bình tiếng Việt, phụ đề) đã nhúng trực tiếp tại <b>Slide 10</b> (đúng hạn 03/12/2026).</li>
          <li><b>Design chạy, khớp golden model:</b> Đạt <b>Bit-Exact PASS 16.000/16.000 mẫu</b> + kiểm chứng Fault Injection.</li>
          <li><b>Phóng to, chữ đọc được:</b> Waveform, Log terminal, ảnh GDSII Full/Zoom 25% và bảng số liệu rõ nét.</li>
          <li><b>Đúng định dạng BTC, nộp sớm:</b> Đủ <code>.pptx</code> có video nhúng trực tiếp + file báo cáo thiết kế vật lý chi tiết.</li>
        </ul>
      </div>
      <div class="card-accent" style="font-size:8.6pt;">
        <b>Trạng thái Demo:</b> Có đủ A (Live), B (Video nhúng Slide 10), C (Slide 8–9–13–14).
      </div>
    </div>
  </div>

  <div class="slide-footer">
    <div>Thiết kế vi mạch cho đô thị thông minh lần 3 · Bảng sinh viên · Nhóm FPOLY UAV — Cảm ơn Hội đồng Giám khảo!</div>
    <div>Slide 12 / 14</div>
  </div>
</section>

<!-- ========================================================= SLIDE 13: BACKUP 1 - TIMING & POWER ANALYSIS (Q&A) ========================================================= -->
<section class="slide">
  <div>
    <div class="kicker">SLIDE DỰ PHÒNG 1 (APPENDIX FOR Q&amp;A) · POST-LAYOUT TIMING &amp; POWER DEEP-DIVE</div>
    <h2 class="slide-title">Phân tích Chuyên sâu (Sky130A Post-Layout): Critical Path &amp; Cơ cấu Công suất</h2>
  </div>

  <div class="grid-2">
    <div class="card" style="display:flex; flex-direction:column; justify-content:space-between;">
      <div>
        <div class="card-title">1. Phân tích Đường găng Thời gian (OpenSTA Post-PnR, 9 PVT Corners)</div>
        <ul class="clean">
          <li><b>Chu kỳ Clock mục tiêu:</b> <code>T_clk = 100,0 ns (10 MHz)</code> · Clock Uncertainty: <code>0,25 ns</code> · Setup/Hold WNS = <code>0,000 ns</code> ở cả 9 corners.</li>
          <li><b>Đường găng (Critical Path) của <code>pid_ctrl</code>:</b>
            <br/>Từ thanh ghi <code>mul_a / mul_b</code> ➔ <b>Bộ nhân có dấu dùng chung</b> ➔ <b>làm tròn 1/2 LSB &amp; dịch phải <code>shr</code></b> ➔ <b>bộ cộng 3 số hạng <code>p_w + i_w + d_term</code></b> ở trạng thái <code>S_D</code> ➔ thanh ghi <code>u_w</code>.</li>
          <li><b>Kết quả đo <i>f</i><sub>max</sub> thực tế sau Place &amp; Route (<code>spi_pid_wrapper</code> / <code>pid_ctrl</code>):</b>
            <br/>• Góc xấu nhất <b><code>SS 100°C, 1,60 V</code></b>: Setup Slack <code>+68,74 ns</code> / <code>+71,84 ns</code> ➔ <b><code>f_max = 31,99 MHz</code> / <code>37,06 MHz</code></b>.
            <br/>• Góc chuẩn <b><code>TT 25°C, 1,80 V</code></b>: <b><code>f_max = 65,93 MHz</code> / <code>73,45 MHz</code></b>.
            <br/>• Góc nhanh <b><code>FF -40°C, 1,95 V</code></b>: <b><code>f_max = 107,69 MHz</code> / <code>116,12 MHz</code></b>.</li>
        </ul>
      </div>
      <div class="card-accent" style="font-size:8.8pt;">
        <b>Nếu Hội đồng hỏi "Làm sao đẩy f_max lên &gt;200 MHz?":</b> Chỉ cần chèn 1 thanh ghi pipeline (<code>prod_r</code>) sau bộ nhân <code>prod = mul_a * mul_b</code> (tăng độ trễ từ 20 lên 23 clock = 2,3 µs), tách rời bộ nhân và bộ cộng!
      </div>
    </div>

    <div class="card" style="display:flex; flex-direction:column; justify-content:space-between;">
      <div>
        <div class="card-title">2. Cơ cấu Công suất Đo Thực tế (OpenSTA <code>spi_pid_wrapper</code> @ 10 MHz)</div>
        <table class="comp-table" style="font-size:8.5pt; margin-bottom:2mm;">
          <tr>
            <th>Thành phần Công suất (Worst-case FF 1,95V)</th>
            <th>Giá trị đo được</th>
            <th>Tỷ trọng</th>
            <th>Ghi chú Kiến trúc</th>
          </tr>
          <tr>
            <td><b>Internal Power</b> (Cell nội tại)</td>
            <td><code>0,5578 mW</code></td>
            <td><code>75,1%</code></td>
            <td>Chuyển mạch Flip-Flop &amp; Clock Tree</td>
          </tr>
          <tr>
            <td><b>Switching Power</b> (Tải mạng dây)</td>
            <td><code>0,1844 mW</code></td>
            <td><code>24,8%</code></td>
            <td>Tải 190,4 mm dây đồng &amp; 47.706 Vias</td>
          </tr>
          <tr>
            <td><b>Leakage Power</b> (Rò tĩnh)</td>
            <td><code>169,45 nW</code></td>
            <td><code>0,02%</code></td>
            <td>Duy trì thanh ghi khi ở <code>S_IDLE</code> (99,92%)</td>
          </tr>
          <tr class="our-row">
            <td><b>Tổng @ 10 MHz / Avg @ 400 Hz*</b></td>
            <td><b>0,7424 mW</b> / <b>~0,76 µW*</b></td>
            <td><b>100%</b></td>
            <td><b>FoM = 1,485 nJ/loop</b> (20 clk = 2,0 µs)</td>
          </tr>
        </table>
        <ul class="clean">
          <li><b>Tại sao tiết kiệm ~1.480× so với STM32F103C8?</b> 1 vòng lặp chỉ tốn <code>0,7424 mW × 2,0 µs = 1,485 nJ</code> (so với <code>2.197,8 nJ</code> trên STM32). <i>*Ghi chú:</i> mức <code>~0,76 µW</code> @ 400 Hz đạt được khi thêm Clock Gating (ICG) ở Vòng Chung kết (bản hiện tại clock vẫn chạy khi <code>S_IDLE</code>).</li>
        </ul>
      </div>
      <div class="card-dark" style="font-size:8.6pt;">
        <b style="color:#f6ad55;">Báo cáo gốc trên Repo:</b> <code>ic/pnr/results/sky130A/sky130-spi_pid_wrapper-signoff/reports/sta/power.rpt</code> &amp; <code>summary.rpt</code>.
      </div>
    </div>
  </div>

  <div class="slide-footer">
    <div>Slide Dự phòng Hỏi – Đáp (Q&amp;A Appendix 1) · Nhóm FPOLY UAV</div>
    <div>Slide 13 / 14</div>
  </div>
</section>

<!-- ========================================================= SLIDE 14: BACKUP 2 - COVERAGE MATRIX & SPI WRAPPER (Q&A) ========================================================= -->
<section class="slide">
  <div>
    <div class="kicker">SLIDE DỰ PHÒNG 2 (APPENDIX FOR Q&amp;A) · VERIFICATION COVERAGE &amp; I/O PACKAGING</div>
    <h2 class="slide-title">Ma trận Độ phủ Kiểm thử (Coverage) &amp; Đóng gói Giao tiếp SPI 8-Chân</h2>
  </div>

  <div class="grid-2">
    <div class="card" style="display:flex; flex-direction:column; justify-content:space-between;">
      <div>
        <div class="card-title">1. Ma trận Độ phủ Chức năng &amp; Code (Verification Coverage Matrix)</div>
        <table class="comp-table" style="font-size:8.3pt;">
          <tr>
            <th>Hạng mục Coverage</th>
            <th>Kịch bản Kiểm thử Kích hoạt</th>
            <th>Số mẫu</th>
            <th>Kết quả</th>
          </tr>
          <tr>
            <td><b>FSM State &amp; Transition</b><br/>(<code>IDLE→LOAD→FILT→P→I→D→SAT→MIX</code>)</td>
            <td>Tất cả 6 kịch bản có <code>armed = 1, throttle &gt; 1000</code></td>
            <td>14.000</td>
            <td><b>100% (8/8 states)</b></td>
          </tr>
          <tr>
            <td><b>Safety Gate (Khóa an toàn)</b><br/>(<code>!armed || throttle ≤ 1000</code>)</td>
            <td>Kịch bản 7 (<code>arm_disarm</code>) + đầu mỗi kịch bản (<code>clear = 1</code>)</td>
            <td>2.000</td>
            <td><b>100% (m1..m4 = 1000)</b></td>
          </tr>
          <tr>
            <td><b>Anti-Windup &amp; Saturation</b><br/>(<code>u_hi, u_lo, ±U_LIM, ±ACC_LIM</code>)</td>
            <td>Kịch bản 5 (<code>ket_bao_hoa</code>) &amp; Kịch bản 6 (<code>ngau_nhien_toan_dai</code>)</td>
            <td>3.600</td>
            <td><b>100% nhánh bão hòa</b></td>
          </tr>
          <tr>
            <td><b>X-Frame Motor Clamp</b><br/>(<code>motor_clamp &lt;1000, &gt;2000</code>)</td>
            <td>Kịch bản 2 (<code>buoc_roll_pitch</code>) &amp; Kịch bản 4, 6</td>
            <td>7.600</td>
            <td><b>100% biên 1000..2000</b></td>
          </tr>
          <tr>
            <td><b>Sign &amp; Truncation-to-Zero</b><br/>(<code>sat_w &lt; 0</code> vs. <code>sat_w ≥ 0</code>)</td>
            <td>Kịch bản 1 (<code>hover_gio_nhieu</code>) &amp; Kịch bản 3 (<code>yaw_quay</code>)</td>
            <td>4.800</td>
            <td><b>100% khớp <code>int32_t</code> C++</b></td>
          </tr>
        </table>
      </div>
      <div class="card-accent" style="font-size:8.6pt;">
        <b>Tổng kết Verification:</b> 16.000 mẫu × 7 đầu ra (<code>mix_r, mix_p, mix_y, m1, m2, m3, m4</code>) = <b>112.000 phép so sánh Bit-Exact</b> hoàn toàn tự động, đạt tỷ lệ khớp <b>100,00%</b>.
      </div>
    </div>

    <div class="card" style="display:flex; flex-direction:column; justify-content:space-between;">
      <div>
        <div class="card-title">2. Giải pháp Chống Pad-Limited đã Tape-out Sky130A: <code>spi_pid_wrapper.v</code></div>
        <ul class="clean">
          <li><b>Vấn đề nếu đưa thẳng <code>pid_ctrl.v</code> ra chân chip:</b>
            <br/>Lõi thuần có tới <b>200 chân I/O tín hiệu</b> (cấu hình B) ➔ Khi đóng gói chip rời sẽ bị Pad-Limited.</li>
          <li><b>Giải pháp đã chạy GDSII sạch DRC/LVS trong <code>spi_pid_wrapper.v</code>:</b>
            <br/>Bọc lõi <code>pid_ctrl</code> trong bộ thu phát <b>SPI Slave Mode 0 (khung 192-bit)</b> có bộ đồng bộ <b>3 tầng Flip-Flop (<code>sclk_sync[2:0]</code>, <code>csn_sync[2:0]</code>)</b> chống Metastability.</li>
          <li><b>Chỉ cần đúng 8 chân tín hiệu cho toàn bộ chip:</b>
            <br/><code>clk</code>, <code>rst_n</code>, <code>spi_sclk</code>, <code>spi_cs_n</code>, <code>spi_mosi</code>, <code>spi_miso</code>, <code>irq_out_valid</code>, <code>busy</code> (cộng <code>VPWR, VGND</code> là đóng gói vừa khít vỏ <b>QFN-16 / TSSOP-14</b>!).</li>
          <li>Ở tốc độ SPI <code>10 MHz</code>, truyền 192-bit mất <b>19,2 µs</b> + tính PID <b>2,0 µs</b> = <b>21,2 µs</b> (nhỏ hơn 118 lần so với chu kỳ IMU 2.500 µs!).</li>
        </ul>
      </div>
      <div class="card-dark" style="font-family:Consolas, monospace; font-size:8.3pt;">
        <div style="color:#fbd38d; font-weight:bold;">// Giao tiếp ESP32 (Master) ⇄ Chip spi_pid_wrapper (SPI Slave 8-pin)</div>
        <div>MOSI [191:0] : {{clear, armed, thr[10:0], sp_r/p/y, roll/pitch/gz}}</div>
        <div>MISO [191:0] : {{busy, m1[10:0], m2, m3, m4, mix_r/p/y[9:0]}}</div>
      </div>
    </div>
  </div>

  <div class="slide-footer">
    <div>Slide Dự phòng Hỏi – Đáp (Q&amp;A Appendix 2) · Nhóm FPOLY UAV</div>
    <div>Slide 14 / 14</div>
  </div>
</section>

</div>
</body>
</html>
"""
    with open(HTML_OUT, 'w', encoding='utf-8') as f:
        f.write(html)
    print('Wrote HTML slides ->', HTML_OUT)


def export_pdf():
    if not os.path.exists(EDGE):
        print('Edge not found, skipping PDF export')
        return
    file_url = 'file:///' + HTML_OUT.replace('\\', '/')
    cmd = [
        EDGE,
        '--headless=new',
        '--disable-gpu',
        f'--print-to-pdf={PDF_OUT}',
        '--no-pdf-header-footer',
        file_url,
    ]
    subprocess.run(cmd, check=True)
    print('Wrote PDF slides  ->', PDF_OUT)


if __name__ == '__main__':
    build_html()
    export_pdf()
