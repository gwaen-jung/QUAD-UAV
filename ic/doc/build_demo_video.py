"""Tao Video Demo ky thuat 1080p H.264/AAC co loi binh tieng Viet (edge-tts), nhac nen va phu de (<= 2 phut 45 giay).

Su dung Pillow + TrueType fonts (Segoe UI, Consolas) de hien thi tieng Viet sac net
va imageio-ffmpeg (libx264 + aac + faststart) de dam bao phat muot trong PowerPoint.

Chay:
  python build_demo_video.py [--real-drone-clip clip.mp4] [--save-samples thu_muc]
"""
import argparse
import os
import subprocess
import sys

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PNG_DIR = os.path.join(HERE, "png")
PNR_DIR = os.path.abspath(os.path.join(HERE, "..", "pnr", "results", "sky130A"))
# Goi ban giao: anh layout nam o 03_THIET_KE_VAT_LY_SKY130A_GDSII/<design>/
GDS_PKG_DIR = os.path.abspath(os.path.join(HERE, "..", "..", "03_THIET_KE_VAT_LY_SKY130A_GDSII"))


def layout_png(design: str, name: str) -> str:
    repo = os.path.join(PNR_DIR, f"sky130-{design}-signoff", "images", name)
    return repo if os.path.exists(repo) else os.path.join(GDS_PKG_DIR, design, name)
OUT_MP4 = os.path.join(HERE, "FPOLY_UAV_Demo_Ban_Ket_1080p.mp4")

W, H = 1920, 1080
FPS = 24

FONT_B = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_SB = r"C:\Windows\Fonts\seguisb.ttf"
FONT_R = r"C:\Windows\Fonts\segoeui.ttf"
FONT_MONO_B = r"C:\Windows\Fonts\consolab.ttf"
FONT_MONO_R = r"C:\Windows\Fonts\consola.ttf"
if not os.path.exists(FONT_SB):
    FONT_SB = r"C:\Windows\Fonts\segoeuisl.ttf"


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


FONTS = {
    "kicker": load_font(FONT_B, 22),
    "h1": load_font(FONT_B, 46),
    "h2": load_font(FONT_B, 34),
    "h3": load_font(FONT_B, 26),
    "body_b": load_font(FONT_B, 23),
    "body": load_font(FONT_R, 22),
    "small_b": load_font(FONT_B, 19),
    "small": load_font(FONT_R, 19),
    "mono_b": load_font(FONT_MONO_B, 21),
    "mono": load_font(FONT_MONO_R, 20),
    "big_num": load_font(FONT_B, 40),
}


def ease_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def make_gradient_bg(top_rgb=(12, 23, 40), bot_rgb=(20, 38, 64)) -> Image.Image:
    base = Image.new("RGB", (W, H), top_rgb)
    draw = ImageDraw.Draw(base)
    for y in range(H):
        t = y / (H - 1)
        r = int(lerp(top_rgb[0], bot_rgb[0], t))
        g = int(lerp(top_rgb[1], bot_rgb[1], t))
        b = int(lerp(top_rgb[2], bot_rgb[2], t))
        draw.line([(0, y), (W, y)], fill=(r, g, b))
    return base


BG_DARK = make_gradient_bg((11, 20, 35), (20, 38, 64))


def load_img(path: str) -> Image.Image:
    im = Image.open(path).convert("RGBA")
    return im


ASSETS = {
    "wiring_drone": load_img(os.path.join(PNG_DIR, "wiring_drone.png")),
    "wiring_s3": load_img(os.path.join(PNG_DIR, "wiring_s3.png")),
    "block": load_img(os.path.join(PNG_DIR, "block_diagram.png")),
    "fsm": load_img(os.path.join(PNG_DIR, "fsm_timeline.png")),
    "step_roll": load_img(os.path.join(PNG_DIR, "step_roll.png")),
    "waveform": load_img(os.path.join(PNG_DIR, "waveform_zoom.png")),
    "gds_wrap_full": load_img(layout_png("spi_pid_wrapper", "spi_pid_wrapper_layout_full.png")),
    "gds_wrap_zoom": load_img(layout_png("spi_pid_wrapper", "spi_pid_wrapper_layout_zoom.png")),
    "gds_core_full": load_img(layout_png("pid_ctrl", "pid_ctrl_layout_full.png")),
}


_FIT_CACHE: dict[tuple[int, int, int, int, int], Image.Image] = {}


def paste_fit(canvas: Image.Image, img: Image.Image, box: tuple[int, int, int, int], bg=(255, 255, 255), pad=12, radius=14, cache=True):
    x0, y0, x1, y1 = box
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=radius, fill=bg, outline=(56, 75, 102), width=2)
    avail_w = (x1 - x0) - 2 * pad
    avail_h = (y1 - y0) - 2 * pad
    key = (id(img), avail_w, avail_h)
    resized = _FIT_CACHE.get(key) if cache else None
    if resized is None:
        iw, ih = img.size
        scale = min(avail_w / iw, avail_h / ih)
        nw, nh = max(1, int(iw * scale)), max(1, int(ih * scale))
        method = Image.Resampling.LANCZOS if cache else Image.Resampling.BILINEAR
        resized = img.resize((nw, nh), method)
        if cache:
            _FIT_CACHE[key] = resized
    nw, nh = resized.size
    px = x0 + (x1 - x0 - nw) // 2
    py = y0 + (y1 - y0 - nh) // 2
    canvas.paste(resized, (px, py), resized)


def draw_header_footer(draw: ImageDraw.ImageDraw, kicker: str, title: str, step_str: str, global_t: float, total_dur: float):
    draw.text((70, 38), kicker, font=FONTS["kicker"], fill=(246, 173, 85))
    draw.text((70, 68), title, font=FONTS["h2"], fill=(248, 250, 252))
    draw.line([(70, 122), (W - 70, 122)], fill=(45, 65, 95), width=2)
    # Footer bar + progress bar
    draw.line([(70, H - 58), (W - 70, H - 58)], fill=(45, 65, 95), width=2)
    draw.text((70, H - 46), "Nhóm FPOLY UAV · ReShape Lab · FPT Polytechnic Đà Nẵng — Cuộc thi Thiết kế Vi mạch Đô thị Thông minh lần 3", font=FONTS["small"], fill=(160, 174, 192))
    draw.text((W - 70, H - 46), step_str, font=FONTS["small_b"], fill=(246, 173, 85), anchor="ra")
    prog_w = int((W - 140) * max(0.0, min(1.0, global_t / total_dur)))
    draw.rectangle([70, H - 61, 70 + prog_w, H - 57], fill=(234, 128, 48))


def draw_wrapped(draw: ImageDraw.ImageDraw, pos: tuple[int, int], text: str, font, fill, max_w: int, line_gap=8) -> int:
    x, y = pos
    words = text.split(" ")
    line = ""
    cy = y
    for w in words:
        cand = w if not line else f"{line} {w}"
        bbox = draw.textbbox((0, 0), cand, font=font)
        if bbox[2] - bbox[0] <= max_w:
            line = cand
        else:
            draw.text((x, cy), line, font=font, fill=fill)
            cy += (bbox[3] - bbox[1]) + line_gap
            line = w
    if line:
        bbox = draw.textbbox((0, 0), line, font=font)
        draw.text((x, cy), line, font=font, fill=fill)
        cy += (bbox[3] - bbox[1]) + line_gap
    return cy


def render_scene_1(local_t: float, dur: float, global_t: float, total_dur: float) -> Image.Image:
    im = BG_DARK.copy()
    d = ImageDraw.Draw(im)

    d.text((80, 70), "CUỘC THI THIẾT KẾ VI MẠCH CHO ĐÔ THỊ THÔNG MINH LẦN 3 · BẢNG SINH VIÊN", font=FONTS["kicker"], fill=(246, 173, 85))
    d.text((80, 118), "VI MẠCH ĐIỀU KHIỂN BAY PID 3 TRỤC (spi_pid_wrapper / pid_ctrl)", font=FONTS["h1"], fill=(255, 255, 255))
    d.text((80, 180), "Giải pháp Silicon tiết kiệm năng lượng cho UAV tuần tra Thành phố Xanh", font=FONTS["h2"], fill=(147, 197, 253))

    # One-line pitch banner
    d.rounded_rectangle([80, 245, W - 80, 355], radius=14, fill=(23, 42, 69), outline=(234, 128, 48), width=3)
    draw_wrapped(
        d,
        (108, 266),
        "Chuyển hóa toàn bộ thuật toán điều khiển bay PID 3 trục + Mixer X-frame từ STM32 sang lõi vi mạch số cố định (không bộ chia, dùng chung 1 bộ nhân): hoàn thành 1 vòng lặp trong 2,0 µs (@ 10 MHz) với năng lượng 1,485 nJ/loop (~1.480 lần tiết kiệm hơn MCU), đã hoàn tất thiết kế vật lý SkyWater 130 nm GDSII.",
        FONTS["body"],
        (254, 243, 199),
        W - 216,
        line_gap=10,
    )

    # 4 KPI cards
    kpis = [
        ("THỜI GIAN TÍNH", "2,0 µs", "20 clock @ 10 MHz (nhanh hơn 9,2×)"),
        ("NĂNG LƯỢNG / VÒNG", "1,485 nJ", "0,742 mW @ 10 MHz (~1.480× vs STM32)"),
        ("DIỆN TÍCH SKY130A", "0,171 mm²", "9.219 cells · 22.459 GE · 8 chân SPI"),
        ("KIỂM ĐỊNH SIGNOFF", "0 DRC · LVS OK", "Magic 0 · KLayout 0 · Netgen Match"),
    ]
    cw = (W - 160 - 60) // 4
    for idx, (lbl, val, sub) in enumerate(kpis):
        alpha_t = ease_out((local_t - idx * 0.25) / 0.8)
        cx = 80 + idx * (cw + 20)
        cy = int(lerp(420, 390, alpha_t))
        d.rounded_rectangle([cx, cy, cx + cw, cy + 190], radius=14, fill=(19, 34, 56), outline=(59, 130, 246) if idx < 3 else (34, 197, 94), width=2)
        d.text((cx + 22, cy + 20), lbl, font=FONTS["small_b"], fill=(246, 173, 85))
        d.text((cx + 22, cy + 56), val, font=FONTS["big_num"], fill=(255, 255, 255) if idx < 3 else (74, 222, 128))
        draw_wrapped(d, (cx + 22, cy + 118), sub, FONTS["small"], (203, 213, 225), cw - 44, line_gap=4)

    # Green city + Team panel at bottom
    d.rounded_rectangle([80, 620, 1140, 960], radius=14, fill=(16, 42, 46), outline=(16, 185, 129), width=2)
    d.text((108, 642), "ỨNG DỤNG TRỌNG TÂM CHO ĐÔ THỊ THÔNG MINH & THÀNH PHỐ XANH", font=FONTS["h3"], fill=(52, 211, 153))
    green_pts = [
        "• Giảm tải năng lượng điều khiển giúp kéo dài thời gian bay, giảm tần suất sạc & rác thải pin LiPo.",
        "• Giám sát chất lượng không khí, mật độ cây xanh, phát hiện sớm điểm cháy & tuần tra lưới điện sạch.",
        "• Tách tầng tính toán biên (ESP32 + AI giọng nói) khỏi tầng phản xạ cứng 400 Hz trên Silicon.",
    ]
    gy = 695
    for pt in green_pts:
        gy = draw_wrapped(d, (108, gy), pt, FONTS["body"], (226, 232, 240), 1000, line_gap=8) + 6

    d.rounded_rectangle([1170, 620, W - 80, 960], radius=14, fill=(19, 34, 56), outline=(71, 85, 105), width=2)
    d.text((1198, 642), "NHÓM FPOLY UAV — RESHAPE LAB", font=FONTS["h3"], fill=(246, 173, 85))
    team_pts = [
        "Đơn vị: Bộ môn Điện – Cơ khí, FPT Polytechnic Đà Nẵng",
        "• System & UAV/PCB Lead: Nguyễn Trung (Cinq)",
        "• RTL & Physical Design Lead: Kiến trúc FSM & Sky130A PnR",
        "• Verification & Demo Lead: Golden Model & Bit-Exact Sim",
    ]
    ty = 698
    for pt in team_pts:
        ty = draw_wrapped(d, (1198, ty), pt, FONTS["body"], (226, 232, 240), 620, line_gap=8) + 6

    draw_header_footer(d, "", "", "Cảnh 1 / 6 · Mở đầu & Thành phố Xanh", global_t, total_dur)
    return im


def render_scene_2(local_t: float, dur: float, global_t: float, total_dur: float) -> Image.Image:
    im = BG_DARK.copy()
    d = ImageDraw.Draw(im)
    draw_header_footer(d, "CẢNH 2 · HỆ SINH THÁI THỰC TẾ & KIẾN TRÚC RTL", "Từ Drone Nguyên mẫu Thực tế đến Lõi Vi mạch 1 Bộ nhân (20 Chu kỳ)", "Cảnh 2 / 6 · Kiến trúc Hệ thống", global_t, total_dur)

    if local_t < 8.5:
        paste_fit(im, ASSETS["wiring_drone"], (70, 145, 940, 760), bg=(255, 255, 255))
        paste_fit(im, ASSETS["wiring_s3"], (980, 145, W - 70, 760), bg=(255, 255, 255))
        d.rounded_rectangle([70, 785, W - 70, 990], radius=12, fill=(19, 34, 56), outline=(234, 128, 48), width=2)
        d.text((100, 805), "Nguyên mẫu Drone + Altium Custom PCB + Tay cầm RF + AI Voice Copilot (Gemini Live)", font=FONTS["h3"], fill=(246, 173, 85))
        draw_wrapped(d, (100, 848), "Thay thế khối xử lý PID phần mềm trên STM32F103C8 (tốn 18,5 µs & 118,8 mW) bằng lõi vi mạch chuyên dụng pid_ctrl + vỏ bọc SPI Slave 8 chân (spi_pid_wrapper.v), giải phóng hoàn toàn MCU cho GPS, Telemetry và AI.", FONTS["body"], (226, 232, 240), W - 200, line_gap=6)
    else:
        paste_fit(im, ASSETS["block"], (70, 145, 1110, 990), bg=(255, 255, 255))
        paste_fit(im, ASSETS["fsm"], (1140, 145, W - 70, 560), bg=(255, 255, 255))
        d.rounded_rectangle([1140, 585, W - 70, 990], radius=12, fill=(19, 34, 56), outline=(59, 130, 246), width=2)
        d.text((1170, 610), "Điểm nhấn Kiến trúc RTL (Verilog-2001)", font=FONTS["h3"], fill=(246, 173, 85))
        pts = [
            "• Gộp hằng số dt = 2,5 ms vào hệ số tĩnh ➔ Không cần bộ chia phần cứng.",
            "• Chia sẻ duy nhất 1 bộ nhân có dấu (11×23b ở Cấu hình B, 14×29b ở Cấu hình A) chạy tuần tự Roll → Pitch → Yaw.",
            "• Tổng thời gian tính 3 trục + Mixer X-frame: đúng 20 chu kỳ clock (2,0 µs @ 10 MHz).",
            "• Xử lý chính xác Anti-windup trong pha S_SAT & đồng bộ CDC 3-FF trên giao tiếp SPI.",
        ]
        py = 658
        for p in pts:
            py = draw_wrapped(d, (1170, py), p, FONTS["body"], (226, 232, 240), W - 1270, line_gap=6) + 8
    return im


def render_scene_3(local_t: float, dur: float, global_t: float, total_dur: float) -> Image.Image:
    im = BG_DARK.copy()
    d = ImageDraw.Draw(im)
    draw_header_footer(d, "CẢNH 3 · KIỂM THỬ MÔ PHỎNG BIT-EXACT 16.000 MẪU", "So sánh Vòng kín Float32 vs. Fixed-Point & Giản đồ sóng 20 Chu kỳ", "Cảnh 3 / 6 · Verification", global_t, total_dur)

    # Left terminal
    d.rounded_rectangle([70, 145, 860, 990], radius=14, fill=(15, 23, 42), outline=(71, 85, 105), width=2)
    d.text((100, 170), "$ powershell -File ic/sim/run_demo_ban_ket.ps1", font=FONTS["mono_b"], fill=(74, 222, 128))
    logs = [
        ("Bien dich Verilog (-Wall): pid_ctrl.v + tb_pid_ctrl.v ... 0 warning", (148, 163, 184)),
        ("Nap 16.000 vector tu Golden Model Python (7 kich ban bay):", (226, 232, 240)),
        ("  [1] hover_gio_nhieu       : 2400 / 2400 mau PASS", (203, 213, 225)),
        ("  [2] buoc_roll_pitch       : 2400 / 2400 mau PASS", (203, 213, 225)),
        ("  [3] yaw_quay              : 2400 / 2400 mau PASS", (203, 213, 225)),
        ("  [4] can_gat_ngau_nhien    : 3200 / 3200 mau PASS", (203, 213, 225)),
        ("  [5] ket_bao_hoa (Windup)  : 1600 / 1600 mau PASS", (203, 213, 225)),
        ("  [6] ngau_nhien_toan_dai   : 2000 / 2000 mau PASS", (203, 213, 225)),
        ("  [7] arm_disarm (Safety)   : 2000 / 2000 mau PASS", (203, 213, 225)),
        ("----------------------------------------------------------", (100, 116, 139)),
        ("Fault Injection (sua 1 LSB): Bat dung FAIL 1/16000 -> Tin cay 100%", (251, 191, 36)),
    ]
    n_show = min(len(logs), int(local_t / 0.85) + 2)
    ly = 225
    for txt, col in logs[:n_show]:
        d.text((100, ly), txt, font=FONTS["mono"], fill=col)
        ly += 44

    if local_t > 7.5:
        d.rounded_rectangle([100, 740, 830, 830], radius=10, fill=(5, 46, 22), outline=(34, 197, 94), width=3)
        d.text((125, 764), "PASS: 16000 / 16000 mau khop bit-exact (0 loi)", font=FONTS["h3"], fill=(74, 222, 128))
        d.rounded_rectangle([100, 855, 830, 955], radius=10, fill=(30, 41, 59), outline=(234, 128, 48), width=2)
        draw_wrapped(d, (122, 872), "112.000 phép so sánh bit-exact trên 7 đầu ra (m1..m4, mix_r/p/y) · Sai lệch góc vòng kín chỉ 0,013° (Cấu hình A) & 0,110° (Cấu hình B, < nhiễu IMU 0,3°).", FONTS["small"], (248, 250, 252), 680, line_gap=5)

    # Right side: step_roll then waveform_zoom
    if local_t < 8.5:
        paste_fit(im, ASSETS["step_roll"], (890, 145, W - 70, 820), bg=(255, 255, 255))
        d.rounded_rectangle([890, 845, W - 70, 990], radius=12, fill=(19, 34, 56), outline=(59, 130, 246), width=2)
        d.text((920, 868), "Đáp ứng bước góc Roll (0° → 20° → −10°)", font=FONTS["h3"], fill=(147, 197, 253))
        draw_wrapped(d, (920, 912), "Đường đáp ứng Fixed-Point trùng khít với Float32 của STM32 nhưng không cần FPU hay bộ chia.", FONTS["body"], (226, 232, 240), 890, line_gap=5)
    else:
        paste_fit(im, ASSETS["waveform"], (890, 145, W - 70, 820), bg=(255, 255, 255))
        d.rounded_rectangle([890, 845, W - 70, 990], radius=12, fill=(19, 34, 56), outline=(234, 128, 48), width=2)
        d.text((920, 868), "Giản đồ sóng RTL: Xử lý trọn 3 trục trong đúng 20 chu kỳ (2,0 µs)", font=FONTS["h3"], fill=(246, 173, 85))
        draw_wrapped(d, (920, 912), "Từ xung sample_valid đến out_valid mất đúng 20 nhịp clock @ 10 MHz, sẵn sàng cho mẫu IMU tiếp theo sau 2.498 µs.", FONTS["body"], (226, 232, 240), 890, line_gap=5)
    return im


def render_scene_4(local_t: float, dur: float, global_t: float, total_dur: float) -> Image.Image:
    im = BG_DARK.copy()
    d = ImageDraw.Draw(im)
    draw_header_footer(d, "CẢNH 4 · THIẾT KẾ VẬT LÝ SKYWATER 130 nm (sky130A) — CHUẨN BỊ TAPE-OUT", "Layout GDSII Thực tế, Magic/KLayout DRC = 0 & Netgen LVS Match 100%", "Cảnh 4 / 6 · GDSII & DRC/LVS", global_t, total_dur)

    # Left: animated GDSII view (full -> smooth zoom crop -> zoom image)
    box_l = (70, 145, 1020, 990)
    if local_t < 13.0:
        src = ASSETS["gds_wrap_full"]
        sw, sh = src.size
        zt = ease_out(max(0.0, (local_t - 2.0) / 10.0))
        scale = lerp(1.0, 0.55, zt)
        cw, ch = int(sw * scale), int(sh * scale)
        cx, cy = sw // 2, sh // 2
        cropped = src.crop((cx - cw // 2, cy - ch // 2, cx + cw // 2, cy + ch // 2))
        paste_fit(im, cropped, box_l, bg=(11, 14, 20), pad=6, cache=False)
        d.rounded_rectangle([90, 930, 1000, 976], radius=8, fill=(15, 23, 42))
        d.text((108, 940), "spi_pid_wrapper.gds — Die 408,51 × 419,23 µm (171.260 µm² · 9.219 cells · 8 chân I/O)", font=FONTS["small_b"], fill=(246, 173, 85))
    else:
        paste_fit(im, ASSETS["gds_wrap_zoom"], box_l, bg=(11, 14, 20), pad=6)
        d.rounded_rectangle([90, 930, 1000, 976], radius=8, fill=(15, 23, 42))
        d.text((108, 940), "Cận cảnh 25% trung tâm: Standard-cell rows, Power grid Met4/Met5 & 47.706 Vias", font=FONTS["small_b"], fill=(147, 197, 253))

    # Right top: Signoff gates scorecard
    d.rounded_rectangle([1050, 145, W - 70, 650], radius=14, fill=(19, 34, 56), outline=(34, 197, 94), width=2)
    d.text((1080, 168), "KẾT QUẢ KIỂM ĐỊNH VẬT LÝ (SIGNOFF GATES)", font=FONTS["h3"], fill=(74, 222, 128))
    gates = [
        ("Magic DRC (sky130A)", "0 lỗi  ([INFO] COUNT: 0)"),
        ("KLayout DRC (257 quy tắc)", "0 lỗi  (\"total\": 0)"),
        ("Netgen LVS (spi_pid_wrapper)", "PASS · 7.003 devices / 7.000 nets"),
        ("Netgen LVS (pid_ctrl IP)", "PASS · 5.845 devices / 5.962 nets"),
        ("Antenna Check & KLayout XOR", "0 vi phạm · 0 khác biệt"),
        ("Multi-Corner STA (9 PVT)", "WNS = 0 · fmax 65,9 MHz (TT)"),
        ("IR Drop Rail 1,80 V", "0,051 mV (0,003%) — 0 vi phạm"),
    ]
    gy = 220
    for idx, (k, v) in enumerate(gates):
        if local_t >= idx * 0.7:
            d.rounded_rectangle([1080, gy, W - 100, gy + 50], radius=8, fill=(15, 45, 36), outline=(22, 163, 74), width=1)
            d.text((1098, gy + 11), f"[OK]  {k}", font=FONTS["small_b"], fill=(248, 250, 252))
            d.text((1485, gy + 11), v, font=FONTS["small_b"], fill=(74, 222, 128))
        gy += 58

    # Right bottom: pid_ctrl core preview + stats
    paste_fit(im, ASSETS["gds_core_full"], (1050, 675, 1380, 990), bg=(11, 14, 20), pad=6)
    d.rounded_rectangle([1400, 675, W - 70, 990], radius=14, fill=(19, 34, 56), outline=(71, 85, 105), width=2)
    d.text((1425, 698), "Song song 2 bản GDSII:", font=FONTS["h3"], fill=(246, 173, 85))
    draw_wrapped(d, (1425, 742), "1. spi_pid_wrapper.gds (11,76 MB): Chip hoàn chỉnh 8 chân tín hiệu (22.459 GE).\n2. pid_ctrl.gds (10,34 MB): Lõi IP thuần nhúng SoC (18.153 GE, 393,9 × 404,6 µm, fmax 73,5 MHz TT / 116,1 MHz FF).", FONTS["small"], (226, 232, 240), W - 1495, line_gap=8)
    return im


def render_scene_5(local_t: float, dur: float, global_t: float, total_dur: float) -> Image.Image:
    im = BG_DARK.copy()
    d = ImageDraw.Draw(im)
    draw_header_footer(d, "CẢNH 5 · SO SÁNH PPA & FOM POST-LAYOUT THỰC TẾ", "Năng lượng mỗi vòng lặp 3 trục (nJ/loop) — Số đo OpenSTA trên Sky130A", "Cảnh 5 / 6 · So sánh PPA & FoM", global_t, total_dur)

    d.rounded_rectangle([70, 145, W - 70, 680], radius=14, fill=(19, 34, 56), outline=(71, 85, 105), width=2)
    d.text((100, 168), "So sánh Chỉ số FoM = Power × Latency (nJ / vòng lặp 3 trục — Càng thấp càng tốt)", font=FONTS["h3"], fill=(246, 173, 85))

    bars = [
        ("STM32F103C8 (72 MHz, Float32 — Drone thực tế)", 2197.8, "2.197,8 nJ/loop  (118,8 mW · 18,5 µs)", (239, 68, 68), 1.0),
        ("Hassan et al., IEEE 2020 (Artix-7 28nm FPGA)", 10.50, "10,50 nJ/loop  (42,0 mW · 0,25 µs)", (148, 163, 184), 0.34),
        ("Lee et al., IEEE Access 2021 (CMOS 180nm ASIC)", 3.36, "3,36 nJ/loop  (4,20 mW · 0,80 µs)", (96, 165, 250), 0.22),
        ("FPOLY UAV spi_pid_wrapper (Sky130A Post-Layout)", 1.485, "1,485 nJ/loop  (0,742 mW · 2,0 µs · ~1.480× vs MCU)", (34, 197, 94), 0.14),
    ]
    anim = ease_out(min(1.0, local_t / 2.2))
    by = 235
    max_bar_w = 1040
    for idx, (label, _val, val_txt, col, ratio) in enumerate(bars):
        d.text((100, by), label, font=FONTS["body_b"], fill=(248, 250, 252) if idx == 3 else (203, 213, 225))
        bw = max(16, int(max_bar_w * ratio * anim))
        d.rounded_rectangle([100, by + 36, 100 + max_bar_w, by + 76], radius=8, fill=(15, 23, 42))
        d.rounded_rectangle([100, by + 36, 100 + bw, by + 76], radius=8, fill=col)
        d.text((100 + bw + 18, by + 42), val_txt, font=FONTS["body_b"], fill=(74, 222, 128) if idx == 3 else (226, 232, 240))
        by += 105

    # Bottom 3 cards
    cw = (W - 140 - 40) // 3
    cards = [
        ("Công suất Active @ 10 MHz", "Internal: 0,558 mW · Switching: 0,184 mW\nLeakage: 169,4 nW · Tổng: 0,742 mW", (59, 130, 246)),
        ("Công suất Trung bình @ 400 Hz", "Chỉ tính 2 µs trong mỗi 2.500 µs (0,08%)\nThêm clock gating (Chung kết): P_avg ≈ 0,76 µW", (16, 185, 129)),
        ("Biên Độ Thời Gian (Timing Margin)", "SS 100°C 1,6V: fmax = 31,99 MHz (>3×)\nTT 25°C 1,8V: fmax = 65,93 MHz (>6,5×)", (234, 128, 48)),
    ]
    for i, (t, body, col) in enumerate(cards):
        cx = 70 + i * (cw + 20)
        d.rounded_rectangle([cx, 710, cx + cw, 990], radius=14, fill=(19, 34, 56), outline=col, width=2)
        d.text((cx + 24, 738), t, font=FONTS["h3"], fill=(246, 173, 85))
        draw_wrapped(d, (cx + 24, 792), body.replace("\n", " · "), FONTS["body"], (226, 232, 240), cw - 48, line_gap=10)
    return im


def render_scene_6(local_t: float, dur: float, global_t: float, total_dur: float) -> Image.Image:
    im = BG_DARK.copy()
    d = ImageDraw.Draw(im)
    draw_header_footer(d, "CẢNH 6 · TỔNG KẾT & LỘ TRÌNH CHUNG KẾT", "Sẵn sàng Tape-out SkyWater 130 nm & Demo Hardware-in-the-Loop", "Cảnh 6 / 6 · Tổng kết", global_t, total_dur)

    d.rounded_rectangle([120, 175, W - 120, 565], radius=16, fill=(19, 34, 56), outline=(34, 197, 94), width=3)
    d.text((160, 208), "TRẠNG THÁI HOÀN THIỆN TẠI VÒNG BÁN KẾT", font=FONTS["h2"], fill=(74, 222, 128))
    items = [
        "[OK]  Hoàn chỉnh RTL Verilog-2001 (pid_ctrl.v + spi_pid_wrapper.v 8 chân chống Pad-limited).",
        "[OK]  PASS Bit-Exact 16.000 / 16.000 mẫu trên 7 kịch bản bay + Fault Injection kiểm chứng.",
        "[OK]  Hoàn tất Thiết kế Vật lý SkyWater 130nm (sky130A): GDSII thật, Magic DRC = 0, KLayout DRC = 0, Netgen LVS PASS.",
        "[OK]  Tiết kiệm ~1.480× năng lượng/vòng so với STM32F103C8 (1,485 nJ/loop), phục vụ UAV Thành phố Xanh.",
    ]
    iy = 278
    for it in items:
        d.text((160, iy), it, font=FONTS["body_b"], fill=(248, 250, 252))
        iy += 62

    d.rounded_rectangle([120, 605, W - 120, 945], radius=16, fill=(23, 42, 69), outline=(234, 128, 48), width=2)
    d.text((160, 638), "MỤC TIÊU VÒNG CHUNG KẾT & LỜI CẢM ƠN", font=FONTS["h2"], fill=(246, 173, 85))
    draw_wrapped(
        d,
        (160, 702),
        "Nạp bitstream lõi pid_ctrl + spi_pid_wrapper lên FPGA kết nối trực tiếp qua bus SPI 4 dây với Drone QUAD-UAV và Trợ lý AI giọng nói tiếng Việt để trình diễn bay Hardware-in-the-Loop trực tiếp trước Hội đồng Giám khảo.",
        FONTS["body"],
        (226, 232, 240),
        W - 320,
        line_gap=10,
    )
    d.text((160, 865), "Nhóm FPOLY UAV — FPT Polytechnic Đà Nẵng xin trân trọng cảm ơn Quý Ban Giám khảo!", font=FONTS["h3"], fill=(254, 243, 199))
    return im


# ------------------------------------------------------------------------------------------------
# Thoi luong co so cua tung canh (giay). Canh thuc te = max(co so, do dai loi binh + dem 0,8 s);
# hoat anh trong canh duoc keo gian theo ti le de van khop voi loi binh.
SCENES = [
    (15.0, render_scene_1),
    (17.0, render_scene_2),
    (18.0, render_scene_3),
    (25.0, render_scene_4),
    (18.0, render_scene_5),
    (12.0, render_scene_6),
]

def apply_fade(img: Image.Image, local_t: float, dur: float, fade_sec=0.45) -> Image.Image:
    # Keep frame 0 full brightness so PowerPoint uses a crisp non-black poster frame
    if local_t < 0.05:
        return img
    factor = 1.0
    if local_t < fade_sec:
        factor = local_t / fade_sec
    elif local_t > dur - fade_sec:
        factor = max(0.0, (dur - local_t) / fade_sec)
    if factor >= 0.995:
        return img
    return Image.blend(Image.new("RGB", img.size, (11, 20, 35)), img, factor)


VOICE = "vi-VN-HoaiMyNeural"
VOICE_RATE = "+15%"
SR = 44100
LEAD_SEC, GAP_SEC, TAIL_SEC = 0.5, 0.3, 0.8
MUSIC_DB_BELOW_VOICE = 22.0
MAX_TOTAL_SEC = 165.0
INTRO_MAX_SEC = 20.0

# Moi cau: (phu de hien tren man hinh, cau doc cho TTS). None = doc dung nhu phu de.
NARRATION = [
    [  # Canh 1 - Mo dau & Thanh pho Xanh
        ("Xin chào Ban Giám khảo. Chúng em là nhóm FPOLY UAV, FPT Polytechnic Đà Nẵng.", None),
        ("Drone của nhóm phục vụ Thành phố Xanh: giám sát không khí, lập bản đồ cây xanh, phát hiện sớm cháy rừng Sơn Trà và kiểm tra điện mặt trời.", None),
        ("Chúng em biến bộ điều khiển bay PID 3 trục đang chạy trên STM32 thành một vi mạch chuyên dụng.",
         "Chúng em biến bộ điều khiển bay PID ba trục đang chạy trên STM32 thành một vi mạch chuyên dụng."),
        ("Mỗi vòng điều khiển chỉ mất 2,0 µs và 1,485 nJ — tiết kiệm khoảng 1.480 lần năng lượng so với vi điều khiển.",
         "Mỗi vòng điều khiển chỉ mất hai micro giây và một phẩy bốn tám lăm nano jun, tiết kiệm khoảng một nghìn bốn trăm tám mươi lần năng lượng so với vi điều khiển."),
    ],
    [  # Canh 2 - Kien truc
        ("Nguyên mẫu hiện tại: ESP32 lo cảm biến và AI, STM32 tính PID mất 18,5 µs và 118,8 mW.",
         "Hiện nay ESP32 lo cảm biến và AI, còn STM32 tính PID mất mười tám micro giây rưỡi và gần một trăm hai mươi mi li oát."),
        ("Chip của nhóm thay phần PID đó, giải phóng vi điều khiển cho GPS, telemetry và trợ lý AI.", None),
        ("Hằng số dt = 2,5 ms được gộp sẵn vào hệ số, nên mạch không cần bộ chia.",
         "Hằng số thời gian hai phẩy năm mi li giây được gộp sẵn vào hệ số, nên mạch không cần bộ chia."),
        ("Một bộ nhân 11×23 bit dùng chung, tính lần lượt roll, pitch, yaw; FSM 8 trạng thái điều phối.",
         "Một bộ nhân mười một nhân hai mươi ba bit dùng chung cho cả ba trục, do máy trạng thái tám bước điều phối."),
        ("Cả 3 trục và bộ trộn X-frame xong trong đúng 20 chu kỳ clock.",
         "Cả ba trục và bộ trộn động cơ xong trong đúng hai mươi chu kỳ xung nhịp."),
    ],
    [  # Canh 3 - Kiem thu
        ("Golden model Python sinh 16.000 mẫu kiểm thử từ 7 kịch bản bay.",
         "Mô hình Python sinh mười sáu nghìn mẫu kiểm thử từ bảy kịch bản bay."),
        ("Testbench so từng bit cả 7 đầu ra: PASS 16.000/16.000 mẫu, không lệch một bit.",
         "Testbench so từng bit cả bảy đầu ra: đạt mười sáu nghìn trên mười sáu nghìn mẫu, không lệch một bit nào."),
        ("Cố ý sửa sai 1 đáp án: testbench bắt đúng FAIL 1/16000.",
         "Khi cố ý sửa sai một đáp án, testbench bắt đúng một lỗi."),
        ("Cấu hình B lệch góc tối đa 0,110°, nhỏ hơn nhiễu cảm biến IMU 0,3°.",
         "Cấu hình B lệch góc bay tối đa không phẩy một một độ, nhỏ hơn nhiễu cảm biến không phẩy ba độ."),
        ("Giản đồ sóng: từ sample_valid đến out_valid đúng 20 nhịp — 2,0 µs tại 10 MHz.",
         "Từ lúc nhận mẫu đến lúc có kết quả là đúng hai mươi nhịp, tức hai micro giây ở mười mê ga héc."),
    ],
    [  # Canh 4 - Thiet ke vat ly
        ("Thiết kế vật lý chạy bằng LibreLane 3.0.17 trên công nghệ SkyWater 130 nm.",
         "Thiết kế vật lý được chạy bằng LibreLane trên công nghệ SkyWater một trăm ba mươi nanomet."),
        ("Chip spi_pid_wrapper rộng 0,171 mm², gồm 9.219 cell (22.459 GE) và chỉ 8 chân tín hiệu.",
         "Chip hoàn chỉnh rộng không phẩy một bảy một mi li mét vuông, gồm chín nghìn hai trăm mười chín cell, và chỉ tám chân tín hiệu."),
        ("Magic DRC và KLayout DRC đều bằng 0; Netgen LVS: Circuits match uniquely.",
         "Kiểm tra luật vẽ bằng Magic và KLayout đều không có lỗi; kiểm tra LVS bằng Netgen khớp hoàn toàn."),
        ("Antenna 0 vi phạm; timing đạt trên cả 9 góc PVT, fmax 65,93 MHz ở điều kiện thường.",
         "Không vi phạm antenna, timing đạt ở cả chín góc PVT, tần số tối đa gần sáu mươi sáu mê ga héc ở điều kiện thường."),
        ("Cận cảnh: các hàng standard cell, lưới nguồn Met4/Met5 và 47.706 via.",
         "Cận cảnh là các hàng cell chuẩn, lưới nguồn kim loại bốn và năm, cùng gần bốn mươi tám nghìn via."),
    ],
    [  # Canh 5 - So sanh PPA
        ("So sánh năng lượng mỗi vòng 3 trục: STM32 tốn 2.197,8 nJ.",
         "So sánh năng lượng cho mỗi vòng ba trục: STM32 tốn hai nghìn một trăm chín mươi tám nano jun."),
        ("FPGA Artix-7 của Hassan và cộng sự: 10,50 nJ; ASIC 180 nm của Lee và cộng sự: 3,36 nJ.",
         "FPGA của Hassan tốn mười phẩy năm nano jun, chip một trăm tám mươi nanomet của Lee tốn ba phẩy ba sáu."),
        ("Chip của nhóm: 1,485 nJ/loop, công suất 0,742 mW tại 10 MHz.",
         "Chip của nhóm chỉ tốn một phẩy bốn tám lăm nano jun, công suất không phẩy bảy bốn hai mi li oát ở mười mê ga héc."),
        ("Biên thời gian rộng: góc chậm nhất vẫn chạy 31,99 MHz, gấp hơn 3 lần yêu cầu.",
         "Biên thời gian rất rộng: ở góc chậm nhất chip vẫn chạy được ba mươi hai mê ga héc, gấp hơn ba lần yêu cầu."),
    ],
    [  # Canh 6 - Tong ket
        ("Tóm lại: RTL hoàn chỉnh, PASS bit-exact, có GDSII sạch DRC và LVS.",
         "Tóm lại, nhóm đã có mạch RTL hoàn chỉnh, kiểm thử khớp từng bit, và file GDSII sạch lỗi DRC và LVS."),
        ("Vòng Chung kết: nạp lõi lên FPGA, nối SPI với drone thật để bay Hardware-in-the-Loop.",
         "Ở vòng Chung kết, nhóm sẽ nạp lõi lên FPGA và nối SPI với drone thật để bay thử phần cứng trong vòng lặp."),
        ("Xin cảm ơn Ban Giám khảo!", None),
    ],
]
INTRO_NARRATION = [
    ("Nhóm FPOLY UAV cùng drone nguyên mẫu đã bay thử thuật toán PID.", None),
]

FONT_SUB = load_font(FONT_SB, 30)


# --------------------------------------------------------------------------------- am thanh ----
def tts_all(sentences, tmp_dir):
    """Sinh mp3 cho tung cau bang edge-tts (thu lai 3 lan neu loi mang)."""
    import asyncio
    import edge_tts

    async def one(idx, text):
        out = os.path.join(tmp_dir, f"vo_{idx:03d}.mp3")
        for attempt in range(3):
            try:
                await edge_tts.Communicate(text, VOICE, rate=VOICE_RATE).save(out)
                if os.path.getsize(out) > 1000:
                    return out
            except Exception as e:  # noqa: BLE001
                print(f"  TTS loi cau {idx} (lan {attempt + 1}): {e}")
            await asyncio.sleep(1.5)
        raise RuntimeError(f"edge-tts that bai o cau {idx}: {text}")

    async def run():
        sem = asyncio.Semaphore(4)

        async def guarded(i, t):
            async with sem:
                return await one(i, t)
        return await asyncio.gather(*(guarded(i, t) for i, t in enumerate(sentences)))

    return asyncio.run(run())


def decode_audio(path, max_sec=None):
    import numpy as np
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", path]
    if max_sec:
        cmd += ["-t", f"{max_sec:.3f}"]
    cmd += ["-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0 or not r.stdout:
        return np.zeros((0, 2), dtype=np.float32)
    return np.frombuffer(r.stdout, dtype=np.float32).reshape(-1, 2).copy()


def synth_music(n, seed=7):
    """Nen ambient: hop am pad sine em (Am-F-C-G), doi hop am moi 8 s, fade vao/ra."""
    import numpy as np
    t = np.arange(n) / SR
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 261.63, 329.63), (196.0, 246.94, 293.66)]
    seg = 8.0
    out = np.zeros((n, 2), dtype=np.float64)
    rng = np.random.default_rng(seed)
    for k in range(int(n / SR / seg) + 2):
        center = k * seg + seg / 2
        env = np.clip(1 - np.abs((t - center) / (seg / 2 + 1.5)), 0, 1) ** 1.5
        if not env.any():
            continue
        for f in chords[k % 4]:
            ph = rng.uniform(0, 2 * np.pi)
            for ch, det in ((0, 0.998), (1, 1.002)):
                out[:, ch] += env * (np.sin(2 * np.pi * f * det * t + ph) + 0.25 * np.sin(4 * np.pi * f * det * t + ph))
    out += 0.4 * (np.sin(2 * np.pi * 110.0 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t)))[:, None]
    fade_in, fade_out = int(2.0 * SR), int(3.0 * SR)
    out[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    out[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
    return out.astype(np.float32)


def write_wav(path, data):
    import wave
    import numpy as np
    pcm = (np.clip(data, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


# ------------------------------------------------------------------------------------ phu de ----
def draw_subtitle(img: Image.Image, text: str) -> Image.Image:
    base = img.convert("RGBA")
    overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    max_w = 1560
    words, lines, line = text.split(" "), [], ""
    for w in words:
        cand = w if not line else f"{line} {w}"
        if d.textlength(cand, font=FONT_SUB) <= max_w:
            line = cand
        else:
            lines.append(line)
            line = w
    if line:
        lines.append(line)
    lines = lines[:2]
    lh = 42
    box_h = 26 + lh * len(lines)
    y1 = H - 72
    y0 = y1 - box_h
    bw = int(max(d.textlength(l_, font=FONT_SUB) for l_ in lines)) + 64
    x0 = (W - bw) // 2
    d.rounded_rectangle([x0, y0, x0 + bw, y1], radius=12, fill=(8, 12, 22, 190))
    for i, l_ in enumerate(lines):
        d.text((W // 2, y0 + 13 + i * lh + lh // 2), l_, font=FONT_SUB, fill=(255, 255, 255, 255), anchor="mm")
    return Image.alpha_composite(base, overlay).convert("RGB")


def draw_intro_overlay() -> Image.Image:
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle([60, 60, 1240, 210], radius=16, fill=(11, 20, 35, 200), outline=(234, 128, 48, 255), width=3)
    d.text((92, 80), "NHÓM FPOLY UAV — RESHAPE LAB", font=FONTS["h2"], fill=(246, 173, 85, 255))
    d.text((92, 136), "FPT Polytechnic Đà Nẵng · Drone nguyên mẫu & vi mạch PID spi_pid_wrapper (Sky130A)", font=FONTS["body"], fill=(226, 232, 240, 255))
    return ov


def iter_clip_frames(path, dur):
    """Doc clip that, scale/pad ve 1920x1080 @ FPS; het clip thi giu khung cuoi."""
    cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-i", path, "-t", f"{dur:.3f}", "-vf",
           f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x0b1423,fps={FPS}",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    n = int(round(dur * FPS))
    last = Image.new("RGB", (W, H), (11, 20, 35))
    for _ in range(n):
        buf = proc.stdout.read(W * H * 3)
        if buf and len(buf) == W * H * 3:
            last = Image.frombytes("RGB", (W, H), buf)
        yield last
    proc.stdout.close()
    proc.wait()


# ------------------------------------------------------------------------------------ dung ----
def build_video(out_mp4: str, save_samples_dir: str | None = None, real_clip: str | None = None, crf: int = 23) -> None:
    import shutil
    import tempfile
    import numpy as np

    ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
    tmp = tempfile.mkdtemp(prefix="fpoly_vo_")
    try:
        groups = ([INTRO_NARRATION] if real_clip else []) + NARRATION
        flat = [(gi, sub, spoken or sub) for gi, g in enumerate(groups) for sub, spoken in g]
        print(f"edge-tts ({VOICE}): {len(flat)} cau ...")
        mp3s = tts_all([sp for _, _, sp in flat], tmp)
        clips = [decode_audio(p) for p in mp3s]

        # ---- timeline: (ten, dur, base_dur, fn) + phu de (start, end, text) tuyet doi
        timeline, cues, voice_parts = [], [], []
        t_scene = 0.0
        ci = 0
        intro_len = 0.0
        if real_clip:
            _, clip_secs = imageio_ffmpeg.count_frames_and_secs(real_clip)
            intro_len = min(INTRO_MAX_SEC, clip_secs)
        bases = ([("intro", intro_len, None)] if real_clip else []) + [(f"s{i + 1}", d_, fn) for i, (d_, fn) in enumerate(SCENES)]
        for gi, (name, base, fn) in enumerate(bases):
            t = LEAD_SEC
            while ci < len(flat) and flat[ci][0] == gi:
                a = clips[ci]
                start = t_scene + t
                cues.append((start, start + len(a) / SR, flat[ci][1]))
                voice_parts.append((start, a))
                t += len(a) / SR + GAP_SEC
                ci += 1
            dur = max(base, t - GAP_SEC + TAIL_SEC)
            dur = int(np.ceil(dur * FPS)) / FPS
            timeline.append((name, dur, base if base else dur, fn))
            t_scene += dur
        total_dur = t_scene
        print("Thoi luong canh: " + ", ".join(f"{n}={d_:.1f}s" for n, d_, _, _ in timeline) + f" | tong {total_dur:.1f}s")
        if total_dur > MAX_TOTAL_SEC:
            print(f"CANH BAO: tong {total_dur:.1f}s vuot {MAX_TOTAL_SEC:.0f}s")

        # ---- am thanh: giong doc + nhac nen (-22 dB so voi giong) [+ tieng clip that]
        n_tot = int(round(total_dur * SR))
        voice = np.zeros((n_tot, 2), dtype=np.float32)
        for start, a in voice_parts:
            s0 = int(start * SR)
            e0 = min(n_tot, s0 + len(a))
            voice[s0:e0] += a[: e0 - s0]
        if real_clip:
            ca = decode_audio(real_clip, intro_len)
            m = min(len(ca), n_tot)
            voice[:m] += 0.35 * ca[:m]
        active = voice[np.abs(voice).max(axis=1) > 1e-3]
        v_rms = float(np.sqrt(np.mean(active ** 2))) if len(active) else 0.1
        music = synth_music(n_tot)
        m_rms = float(np.sqrt(np.mean(music ** 2))) or 1.0
        music *= (v_rms * 10 ** (-MUSIC_DB_BELOW_VOICE / 20)) / m_rms
        voice_wav, music_wav = os.path.join(tmp, "voice.wav"), os.path.join(tmp, "music.wav")
        write_wav(voice_wav, voice)
        write_wav(music_wav, music)

        cmd = [
            ffmpeg_exe, "-y", "-v", "warning",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
            "-i", voice_wav, "-i", music_wav,
            "-filter_complex",
            "[1:a][2:a]amix=inputs=2:duration=first:dropout_transition=0:normalize=0,"
            "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100[a]",
            "-map", "0:v", "-map", "[a]",
            "-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-ar", "44100",
            "-movflags", "+faststart", out_mp4,
        ]
        print(f"Encoding {total_dur:.1f}s ({int(round(total_dur * FPS))} frames) -> {out_mp4}")
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        assert proc.stdin is not None
        if save_samples_dir:
            os.makedirs(save_samples_dir, exist_ok=True)

        def cue_at(gt):
            for k, (a, b, _) in enumerate(cues):
                if a - 0.05 <= gt <= b + 0.25:
                    return k
            return -1

        global_frame = 0
        for s_idx, (name, dur, base, fn) in enumerate(timeline):
            n_frames = int(round(dur * FPS))
            scale = base / dur
            cached_key, cached_frame = None, None
            if name == "intro":
                ov = draw_intro_overlay()
                frames = iter_clip_frames(real_clip, dur)
            for f_idx in range(n_frames):
                local_t = f_idx / FPS
                global_t = global_frame / FPS
                cue = cue_at(global_t)
                if name == "intro":
                    fr = Image.alpha_composite(next(frames).convert("RGBA"), ov).convert("RGB")
                    frame = draw_subtitle(fr, cues[cue][2]) if cue >= 0 else fr
                else:
                    vt = local_t * scale          # thoi gian hoat anh (keo gian theo loi binh)
                    sn = int(name[1:])
                    if sn == 1:
                        key = ("s1", round(vt, 2) if vt < 1.65 else "static")
                    elif sn == 2:
                        key = ("s2", 0 if vt < 8.5 else 1)
                    elif sn == 3:
                        key = ("s3", min(11, int(vt / 0.85) + 2), 0 if vt < 8.5 else 1, vt > 7.5)
                    elif sn == 4:
                        key = ("s4", round(vt, 2) if 2.0 <= vt < 13.0 else ("pre" if vt < 2.0 else "zoom"), min(7, int(vt / 0.7)))
                    elif sn == 5:
                        key = ("s5", round(vt, 2) if vt < 2.25 else "static")
                    else:
                        key = ("s6",)
                    key = key + (f_idx // 6, cue)
                    if key != cached_key or cached_frame is None:
                        fr = fn(vt, base, global_t, total_dur)
                        cached_frame = draw_subtitle(fr, cues[cue][2]) if cue >= 0 else fr
                        cached_key = key
                    frame = cached_frame
                if (s_idx > 0 or f_idx > 0) and (local_t < 0.35 or local_t > dur - 0.35):
                    frame = apply_fade(frame, local_t, dur, fade_sec=0.35)
                if save_samples_dir and f_idx == n_frames // 2:
                    frame.save(os.path.join(save_samples_dir, f"video_{name}.png"))
                proc.stdin.write(frame.tobytes())
                global_frame += 1

        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"ffmpeg exited with code {ret}")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    size_mb = os.path.getsize(out_mp4) / (1024 * 1024)
    print(f"Done! Wrote {out_mp4} ({size_mb:.2f} MB)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=OUT_MP4)
    parser.add_argument("--save-samples", default=None)
    parser.add_argument("--real-drone-clip", default=None,
                        help="clip .mp4 quay doi thi + drone that (15-20 s), chen lam canh mo dau truoc Canh 1")
    parser.add_argument("--crf", type=int, default=23)
    args = parser.parse_args()
    if args.real_drone_clip and not os.path.isfile(args.real_drone_clip):
        sys.exit(f"Khong tim thay clip: {args.real_drone_clip}")
    build_video(args.out, args.save_samples, args.real_drone_clip, args.crf)


if __name__ == "__main__":
    main()
