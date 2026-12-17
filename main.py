# -*- coding: utf-8 -*-
import os
import struct
import zlib

W, H = 1024, 1024
OUT_DIR = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
OS_PATH = OUT_DIR + os.sep + 'entry.png'

PAL = {
    'BG': (16, 30, 60),
    'CREAM': (245, 240, 230),
    'ORANGE': (235, 110, 50),
    'TEAL': (40, 160, 150),
    'MUSTARD': (240, 185, 60),
    'NAVY': (26, 48, 88),
    'WHITE': (255, 255, 255)
}

FONT_5X7 = {
    'A': [0x7C,0x12,0x11,0x12,0x7C], 'B': [0x7F,0x49,0x49,0x49,0x36], 'C': [0x3E,0x41,0x41,0x41,0x22],
    'D': [0x7F,0x41,0x41,0x22,0x1C], 'E': [0x7F,0x49,0x49,0x49,0x41], 'F': [0x7F,0x09,0x09,0x09,0x01],
    'G': [0x3E,0x41,0x49,0x49,0x7A], 'H': [0x7F,0x08,0x08,0x08,0x7F], 'I': [0x41,0x7F,0x41],
    'J': [0x20,0x40,0x41,0x3F,0x01], 'K': [0x7F,0x08,0x14,0x22,0x41], 'L': [0x7F,0x40,0x40,0x40,0x40],
    'M': [0x7F,0x02,0x0C,0x02,0x7F], 'N': [0x7F,0x04,0x08,0x10,0x7F], 'O': [0x3E,0x41,0x41,0x41,0x3E],
    'P': [0x7F,0x09,0x09,0x09,0x06], 'Q': [0x3E,0x41,0x51,0x21,0x5E], 'R': [0x7F,0x09,0x19,0x29,0x46],
    'S': [0x46,0x49,0x49,0x49,0x32], 'T': [0x01,0x01,0x7F,0x01,0x01], 'U': [0x3F,0x40,0x40,0x40,0x3F],
    'V': [0x1F,0x20,0x40,0x20,0x1F], 'W': [0x3F,0x40,0x30,0x40,0x3F], 'X': [0x41,0x22,0x1C,0x22,0x41],
    'Y': [0x03,0x04,0x78,0x04,0x03], 'Z': [0x61,0x51,0x49,0x45,0x43], '0': [0x3E,0x51,0x49,0x45,0x3E],
    '1': [0x42,0x7F,0x40], '2': [0x42,0x61,0x51,0x49,0x46], '3': [0x21,0x41,0x49,0x49,0x36],
    '4': [0x18,0x14,0x12,0x7F,0x10], '5': [0x27,0x45,0x45,0x45,0x39], '6': [0x3E,0x49,0x49,0x49,0x30],
    '7': [0x01,0x71,0x09,0x05,0x03], '8': [0x36,0x49,0x49,0x49,0x36], '9': [0x06,0x49,0x49,0x49,0x3E],
    ' ': [0x00], '-': [0x08,0x08,0x08,0x08,0x08], '.': [0x60,0x60]
}

def create_image():
    return bytearray([PAL['BG'][0], PAL['BG'][1], PAL['BG'][2]] * (W * H))

def set_pixel(img, x, y, col):
    if 0 <= x < W and 0 <= y < H:
        idx = (y * W + x) * 3
        img[idx:idx+3] = col

def fill_circle(img, cx, cy, r, col):
    r2 = r * r
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx)**2 + (y - cy)**2 <= r2:
                set_pixel(img, x, y, col)

def draw_circle_outline(img, cx, cy, r, col, thick=1):
    for t in range(thick):
        cur_r = r - t
        if cur_r < 0: continue
        x, y = cur_r, 0
        err = 1 - x
        while x >= y:
            for px, py in [
                (cx + x, cy + y), (cx + y, cy + x), (cx - y, cy + x), (cx - x, cy + y),
                (cx - x, cy - y), (cx - y, cy - x), (cx + y, cy - x), (cx + x, cy - y)
            ]:
                set_pixel(img, px, py, col)
            y += 1
            if err < 0:
                err += 2 * y + 1
            else:
                x -= 1
                err += 2 * (y - x) + 1

def draw_dashed_circle(img, cx, cy, r, col):
    for deg in range(0, 360, 6):
        if (deg // 6) % 2 == 0:
            rad = deg * 3.14159265 / 180.0
            x = int(cx + r * __import__('math').cos(rad))
            y = int(cy + r * __import__('math').sin(rad))
            set_pixel(img, x, y, col)

def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            set_pixel(img, x, y, col)

def fill_rounded_rect(img, x0, y0, x1, y1, r, col):
    fill_rect(img, x0 + r, y0, x1 - r, y1, col)
    fill_rect(img, x0, y0 + r, x1, y1 - r, col)
    fill_circle(img, x0 + r, y0 + r, r, col)
    fill_circle(img, x1 - r, y0 + r, r, col)
    fill_circle(img, x0 + r, y1 - r, r, col)
    fill_circle(img, x1 - r, y1 - r, r, col)

def draw_rounded_rect(img, x0, y0, x1, y1, r, col, thick=1):
    for t in range(thick):
        rx0, ry0, rx1, ry1 = x0 + t, y0 + t, x1 - t, y1 - t
        rr = max(0, r - t)
        for x in range(rx0 + rr, rx1 - rr + 1):
            set_pixel(img, x, ry0, col)
            set_pixel(img, x, ry1, col)
        for y in range(ry0 + rr, ry1 - rr + 1):
            set_pixel(img, rx0, y, col)
            set_pixel(img, rx1, y, col)
        draw_arc_corner(img, rx0 + rr, ry0 + rr, rr, 2, col)
        draw_arc_corner(img, rx1 - rr, ry0 + rr, rr, 1, col)
        draw_arc_corner(img, rx0 + rr, ry1 - rr, rr, 3, col)
        draw_arc_corner(img, rx1 - rr, ry1 - rr, rr, 4, col)

def draw_arc_corner(img, cx, cy, r, quadrant, col):
    if r <= 0:
        set_pixel(img, cx, cy, col)
        return
    x, y = r, 0
    err = 1 - x
    while x >= y:
        if quadrant == 1:
            set_pixel(img, cx + x, cy - y, col)
            set_pixel(img, cx + y, cy - x, col)
        elif quadrant == 2:
            set_pixel(img, cx - x, cy - y, col)
            set_pixel(img, cx - y, cy - x, col)
        elif quadrant == 3:
            set_pixel(img, cx - x, cy + y, col)
            set_pixel(img, cx - y, cy + x, col)
        elif quadrant == 4:
            set_pixel(img, cx + x, cy + y, col)
            set_pixel(img, cx + y, cy + x, col)
        y += 1
        if err < 0:
            err += 2 * y + 1
        else:
            x -= 1
            err += 2 * (y - x) + 1

def draw_ellipse_arc_band(img, cx, cy, rx, ry, col, ymin, ymax, thick=3):
    import math
    for angle in range(0, 360, 1):
        rad = angle * math.pi / 180.0
        for t in range(thick):
            cur_rx = rx + t
            cur_ry = ry + t
            x = int(cx + cur_rx * math.cos(rad))
            y = int(cy + cur_ry * math.sin(rad))
            if ymin <= y <= ymax:
                set_pixel(img, x, y, col)

def draw_char(img, ch, x, y, scale, col):
    glyph = FONT_5X7.get(ch, FONT_5X7[' '])
    for col_idx, col_data in enumerate(glyph):
        for row_idx in range(7):
            if (col_data >> row_idx) & 1:
                fill_rect(img, x + col_idx * scale, y + row_idx * scale,
                          x + (col_idx + 1) * scale - 1, y + (row_idx + 1) * scale - 1, col)

def draw_string(img, s, x, y, scale, col):
    cur_x = x
    for ch in s:
        glyph = FONT_5X7.get(ch, FONT_5X7[' '])
        w = len(glyph) * scale + scale
        draw_char(img, ch, cur_x, y, scale, col)
        cur_x += w

def draw_star(img, cx, cy, r_outer, col):
    import math
    for i in range(4):
        angle = i * math.pi / 2
        ex = int(cx + r_outer * math.cos(angle))
        ey = int(cy + r_outer * math.sin(angle))
        fill_rect(img, min(cx, ex), min(cy, ey), max(cx, ex), max(cy, ey), col)
    set_pixel(img, cx, cy, col)

def main():
    img = create_image()
    
    # Sparse stars outside patch
    import random
    rng = random.Random(42)
    for _ in range(80):
        sx = rng.randint(20, W - 20)
        sy = rng.randint(20, H - 20)
        if (sx - 512)**2 + (sy - 512)**2 > 480**2:
            set_pixel(img, sx, sy, PAL['CREAM'])
            if rng.random() < 0.2:
                set_pixel(img, sx+1, sy, PAL['CREAM'])
                set_pixel(img, sx, sy+1, PAL['CREAM'])
                
    # Patch base
    fill_circle(img, 512, 512, 470, PAL['CREAM'])
    fill_circle(img, 512, 512, 445, PAL['ORANGE'])
    fill_circle(img, 512, 512, 420, PAL['NAVY'])
    draw_dashed_circle(img, 512, 512, 395, PAL['CREAM'])
    
    # Orbit line drawn FIRST so it goes behind robot & console, confined to y 330-650
    draw_ellipse_arc_band(img, 512, 490, 360, 110, PAL['ORANGE'], 330, 650, thick=3)
    
    # NIGHT SHIFT top text (y ~ 150)
    text_n = "NIGHT SHIFT"
    scale_n = 7
    w_n = len(text_n) * (5 * scale_n + scale_n)
    draw_string(img, text_n, 512 - w_n // 2, 145, scale_n, PAL['CREAM'])
    
    # Robot Head
    fill_rounded_rect(img, 360, 300, 665, 545, 45, PAL['CREAM'])
    fill_rounded_rect(img, 390, 325, 635, 460, 30, PAL['NAVY'])
    
    # Visor & Eyes
    fill_rounded_rect(img, 415, 345, 610, 430, 20, PAL['BG'])
    fill_circle(img, 480, 385, 30, PAL['TEAL'])
    fill_circle(img, 470, 385, 24, PAL['BG'])
    fill_circle(img, 560, 385, 26, PAL['TEAL'])
    
    # Smile
    for dx in range(-45, 46):
        dy = int(410 + (dx * dx) / 90.0)
        set_pixel(img, 512 + dx, dy, PAL['ORANGE'])
        set_pixel(img, 512 + dx, dy + 1, PAL['ORANGE'])
        
    # Ear Dials
    fill_circle(img, 345, 420, 25, PAL['ORANGE'])
    fill_circle(img, 345, 420, 15, PAL['CREAM'])
    fill_circle(img, 680, 420, 25, PAL['ORANGE'])
    fill_circle(img, 680, 420, 15, PAL['CREAM'])
    
    # Mustard Crescent behind head upper-right
    fill_circle(img, 600, 290, 40, PAL['MUSTARD'])
    fill_circle(img, 615, 280, 38, PAL['NAVY'])
    
    # Antenna and Star (staying below y 190, arcs strictly around star at y~230)
    fill_rect(img, 506, 235, 518, 300, PAL['CREAM'])
    draw_star(img, 512, 235, 16, PAL['MUSTARD'])
    draw_circle_outline(img, 512, 235, 26, PAL['TEAL'], thick=2)
    draw_circle_outline(img, 512, 235, 36, PAL['TEAL'], thick=2)
    
    # Console (Teal rect x 335-690, y 585-765)
    fill_rounded_rect(img, 335, 585, 690, 765, 25, PAL['TEAL'])
    fill_rect(img, 335, 585, 690, 615, PAL['ORANGE'])
    
    # Chunky buttons
    fill_circle(img, 420, 675, 28, PAL['ORANGE'])
    fill_circle(img, 512, 675, 28, PAL['MUSTARD'])
    fill_circle(img, 604, 675, 28, PAL['CREAM'])
    
    # Tiny cream mug with steam at right end
    fill_rounded_rect(img, 645, 710, 680, 755, 6, PAL['CREAM'])
    fill_rect(img, 680, 720, 688, 740, PAL['CREAM'])
    set_pixel(img, 655, 700, PAL['CREAM'])
    set_pixel(img, 665, 695, PAL['CREAM'])
    
    # OPERATOR bottom text (y ~ 835)
    text_o = "OPERATOR"
    scale_o = 6
    w_o = len(text_o) * (5 * scale_o + scale_o)
    draw_string(img, text_o, 512 - w_o // 2, 830, scale_o, PAL['CREAM'])
    draw_star(img, 380, 855, 12, PAL['MUSTARD'])
    draw_star(img, 644, 855, 12, PAL['MUSTARD'])
    
    # EST. 2084 (y ~ 895)
    text_e = "EST. 2084"
    scale_e = 3
    w_e = len(text_e) * (5 * scale_e + scale_e)
    draw_string(img, text_e, 512 - w_e // 2, 895, scale_e, PAL['ORANGE'])

    os.makedirs(OUT_DIR, exist_ok=True)
    
    def write_png(path, pixels, w, h):
        def chunk(tag, data):
            return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
        raw = bytearray()
        for y in range(h):
            raw.append(0)
            raw.extend(pixels[y*w*3:(y+1)*w*3])
        compressed = zlib.compress(raw, 9)
        png_data = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + chunk(b'IDAT', compressed) + chunk(b'IEND', b'')
        with open(path, 'wb') as f:
            f.write(png_data)

    write_png(OS_PATH, img, W, H)
    size = os.path.getsize(OS_PATH)
    print(f"{OS_PATH}, {size} bytes, {W}x{H}")

if __name__ == '__main__':
    main()
