import tkinter as tk
import tkinter.font as tkfont
from PIL import Image, ImageDraw, ImageTk, ImageFilter
import math
import os
import time
import random

W, H = 960, 640

CLAWD_GRID = [
    [0,0,1,1,1,1,1,1,1,1,1,1,1,0,0],
    [0,0,1,1,1,1,1,1,1,1,1,1,1,0,0],
    [0,0,1,1,2,1,1,1,1,1,2,1,1,0,0],
    [0,0,1,1,2,1,1,1,1,1,2,1,1,0,0],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [0,0,1,1,1,1,1,1,1,1,1,1,1,0,0],
    [0,0,1,1,1,1,1,1,1,1,1,1,1,0,0],
    [0,0,0,1,0,1,0,0,0,1,0,1,0,0,0],
    [0,0,0,1,0,1,0,0,0,1,0,1,0,0,0],
]
CLAWD_W = len(CLAWD_GRID[0])
CLAWD_H = len(CLAWD_GRID)
BODY_COLOR = (0xDE, 0x88, 0x6D, 255)
EYE_COLOR = (0x15, 0x15, 0x15, 255)

PAINTING_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'painting')
PAINTING_COUNT = 7


def _sy(v):
    return int(round(v * H / 640))


def _sx(v):
    return int(round(v * W / 960))


def _ss(v):
    return int(round(v * min(W / 960, H / 640)))


def _lerp(a, b, t):
    return a + (b - a) * max(0.0, min(1.0, t))


def _grad(stops, t):
    t = max(0.0, min(1.0, t))
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t <= t1:
            f = (t - t0) / (t1 - t0) if t1 > t0 else 0
            return tuple(int(_lerp(a, b, f)) for a, b in zip(c0, c1))
    return stops[-1][1]


def _ease_out(t):
    return 1.0 - (1.0 - max(0.0, min(1.0, t))) ** 3


def _render_background(fig_cx, fig_cy):
    counter_path = os.path.join(PAINTING_DIR, '.counter')
    try:
        with open(counter_path, 'r') as f:
            idx = int(f.read().strip())
    except (FileNotFoundError, ValueError):
        idx = 0
    img_path = os.path.join(PAINTING_DIR, f'{(idx % PAINTING_COUNT) + 1}.jpg')
    try:
        with open(counter_path, 'w') as f:
            f.write(str((idx + 1) % PAINTING_COUNT))
    except OSError:
        pass

    painting = Image.open(img_path).convert('RGBA')
    src_w, src_h = painting.size
    scale = max(W / src_w, H / src_h)
    new_w, new_h = int(src_w * scale), int(src_h * scale)
    painting = painting.resize((new_w, new_h), Image.LANCZOS)
    left = (new_w - W) // 2
    top = (new_h - H) // 2
    img = painting.crop((left, top, left + W, top + H))

    text_mist = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    tmd = ImageDraw.Draw(text_mist)
    tm_top, tm_bot = _sy(305), _sy(475)
    tm_mid = (tm_top + tm_bot) // 2
    tm_half = max(1, (tm_bot - tm_top) // 2)
    for y in range(tm_top, tm_bot):
        f = abs(y - tm_mid) / tm_half
        a = int(120 * max(0, 1 - f * f))
        tmd.line([(W // 2 - _sx(240), y), (W // 2 + _sx(240), y)],
                 fill=(255, 252, 245, a))
    text_mist = text_mist.filter(ImageFilter.GaussianBlur(max(1, _ss(22))))
    img = Image.alpha_composite(img, text_mist)

    glow = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gr = _ss(95)
    for r in range(gr, 0, -1):
        a = int(12 * (1 - r / gr) ** 1.8)
        gd.ellipse([fig_cx - r, fig_cy - r, fig_cx + r, fig_cy + r],
                    fill=(255, 240, 210, a))
    img = Image.alpha_composite(img, glow)

    vig = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vb = _ss(80)
    for b in range(vb):
        a = int(30 * ((vb - b) / vb) ** 2.2)
        vd.rectangle([b, b, W - 1 - b, H - 1 - b],
                     outline=(0, 0, 0, a))
    img = Image.alpha_composite(img, vig)

    return img.convert('RGB')


def _render_clawd(size):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    cx, cy = size / 2, size / 2

    for r in range(int(size * 0.44), 0, -1):
        a = int(16 * (1 - r / (size * 0.44)) ** 1.5)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                     fill=(222, 140, 110, a))

    block = size / (CLAWD_W + 2)
    crab_w = CLAWD_W * block
    crab_h = CLAWD_H * block
    ox = (size - crab_w) / 2
    oy = (size - crab_h) / 2

    for r_idx, row in enumerate(CLAWD_GRID):
        for c_idx, val in enumerate(row):
            if val == 0:
                continue
            color = BODY_COLOR if val == 1 else EYE_COLOR
            x1 = ox + c_idx * block
            y1 = oy + r_idx * block
            draw.rectangle([x1, y1, x1 + block - 0.5, y1 + block - 0.5],
                           fill=color)

    shadow_y = oy + crab_h + block * 0.5
    shadow_rx = crab_w * 0.32
    shadow_ry = block * 0.7
    draw.ellipse([cx - shadow_rx, shadow_y - shadow_ry,
                  cx + shadow_rx, shadow_y + shadow_ry],
                 fill=(178, 88, 58, 25))

    return img


class Spark:
    def __init__(self, fcx, fcy):
        self._fcx = fcx
        self._fcy = fcy
        self._reset()

    def _reset(self):
        angle = random.uniform(0, math.tau)
        dist = random.uniform(_ss(15), _ss(65))
        self.x = self._fcx + dist * math.cos(angle)
        self.y = self._fcy + dist * math.sin(angle)
        self.vx = random.uniform(-0.12, 0.12)
        self.vy = random.uniform(0.08, 0.42)
        self.life = random.uniform(0.6, 1.0)
        self.radius = random.uniform(1.2, 3.2)
        self.phase = random.uniform(0, math.tau)

    def tick(self, dt):
        self.x += self.vx + math.sin(self.phase + time.monotonic() * 1.3) * 0.15
        self.y += self.vy
        self.life -= dt * 0.18
        if self.life <= 0 or self.y > self._fcy + _ss(250):
            self._reset()
            self.life = 1.0


class WelcomeApp:
    FADE_IN = 1000
    WALK_START = 1000
    WALK_END = 5500
    SETTLE_END = 6000
    TEXT1_START = 6000
    TEXT1_END = 7400
    TEXT2_START = 7400
    TEXT2_END = 8800
    TEXT3_START = 8800
    TEXT3_END = 9800
    HOLD_END = 13200
    FADE_OUT_END = 14200

    def __init__(self):
        global W, H

        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes('-topmost', True)
        self.root.attributes('-alpha', 0.0)

        W = self.root.winfo_screenwidth()
        H = self.root.winfo_screenheight()
        self.root.geometry(f'{W}x{H}+0+0')

        self._fig_final_cx = W // 2
        self._fig_final_cy = _sy(140)
        self._fig_start_cy = int(H * 0.45)
        self._fig_size = _ss(200)
        self._fig_start_scale = 0.3
        self._click_r = _ss(65)

        self._fig_cx = self._fig_final_cx
        self._fig_cy = self._fig_start_cy

        self.canvas = tk.Canvas(self.root, width=W, height=H,
                                highlightthickness=0, bd=0, bg='black')
        self.canvas.pack()

        self._bg_mountain = _render_background(self._fig_final_cx, self._fig_final_cy)
        self._bg_black = Image.new('RGB', (W, H), (0, 0, 0))
        self._bg_blend_step = -1
        self._bg_photo = ImageTk.PhotoImage(self._bg_black)
        self._bg_id = self.canvas.create_image(0, 0, anchor='nw', image=self._bg_photo)

        self._fig_base = _render_clawd(self._fig_size)
        self._fig_photo = ImageTk.PhotoImage(
            self._fig_base.resize((max(1, int(self._fig_size * self._fig_start_scale)),
                                   max(1, int(self._fig_size * self._fig_start_scale))),
                                  Image.LANCZOS))
        self._fig_id = self.canvas.create_image(
            self._fig_cx, self._fig_cy, anchor='center', image=self._fig_photo)
        self.canvas.itemconfig(self._fig_id, state='hidden')

        self.sparks = [Spark(self._fig_final_cx, self._fig_final_cy) for _ in range(22)]
        self.spark_ids = [
            self.canvas.create_oval(0, 0, 0, 0, fill='', outline='')
            for _ in self.sparks
        ]
        self._sparks_active = False

        self._font_main = tkfont.Font(family='Microsoft YaHei',
                                       size=max(12, _ss(28)))
        self._font_sub = tkfont.Font(family='Microsoft YaHei',
                                     size=max(10, _ss(22)))
        self._font_sig = tkfont.Font(family='Microsoft YaHei',
                                     size=max(8, _ss(13)))

        self._text1_full = '沐白，好久不见。'
        self._text2_full = '让我们开始创造吧！'
        self._text3_full = '—Claude Code · 慕白—'

        def _make_chars(text, y, font):
            total_w = font.measure(text)
            x0 = W // 2 - total_w // 2
            ids = []
            for i, ch in enumerate(text):
                cx = x0 + font.measure(text[:i]) + font.measure(ch) // 2
                cid = self.canvas.create_text(
                    cx, y, text=ch, font=font, fill='', anchor='center')
                ids.append(cid)
            return ids

        self._chars1 = _make_chars(self._text1_full, _sy(330), self._font_main)
        self._chars2 = _make_chars(self._text2_full, _sy(395), self._font_sub)
        self._chars3 = _make_chars(self._text3_full, _sy(455), self._font_sig)

        self._wiggle_t0 = None
        self._fig_dirty = False

        self.root.bind('<Escape>', lambda _: self._close())
        self.canvas.bind('<Button-1>', self._on_click)
        self.canvas.bind('<Motion>', self._on_motion)

        self._t0 = time.monotonic()
        self._alive = True
        self._tick()
        self.root.mainloop()

    def _on_click(self, event):
        dx = event.x - self._fig_cx
        dy = event.y - self._fig_cy
        if dx * dx + dy * dy <= self._click_r ** 2:
            self._wiggle_t0 = time.monotonic()
        else:
            self._close()

    def _on_motion(self, event):
        dx = event.x - self._fig_cx
        dy = event.y - self._fig_cy
        if dx * dx + dy * dy <= self._click_r ** 2:
            self.canvas.config(cursor='hand2')
        else:
            self.canvas.config(cursor='')

    def _update_bg(self, progress):
        step = int(progress * 30)
        if step == self._bg_blend_step:
            return
        self._bg_blend_step = step
        t = step / 30.0
        blended = Image.blend(self._bg_black, self._bg_mountain, t)
        self._bg_photo = ImageTk.PhotoImage(blended)
        self.canvas.itemconfig(self._bg_id, image=self._bg_photo)

    def _update_clawd(self, scale, cx, cy, angle=0):
        sz = max(1, int(self._fig_size * scale))
        resized = self._fig_base.resize((sz, sz), Image.LANCZOS)
        if angle != 0:
            resized = resized.rotate(angle, resample=Image.BICUBIC, expand=False)
        self._fig_photo = ImageTk.PhotoImage(resized)
        self.canvas.itemconfig(self._fig_id, image=self._fig_photo, state='normal')
        self.canvas.coords(self._fig_id, cx, cy)
        self._fig_cx = cx
        self._fig_cy = cy

    def _fade_chars(self, char_ids, progress, ink_rgb, fade_dur=0.35):
        n = len(char_ids)
        if n == 0:
            return
        stagger = (1.0 - fade_dur) / max(1, n - 1)
        for i, cid in enumerate(char_ids):
            t0 = i * stagger
            cp = max(0.0, min(1.0, (progress - t0) / fade_dur))
            if cp <= 0:
                self.canvas.itemconfig(cid, fill='')
            else:
                e = _ease_out(cp)
                r = int(_lerp(220, ink_rgb[0], e))
                g = int(_lerp(218, ink_rgb[1], e))
                b = int(_lerp(212, ink_rgb[2], e))
                self.canvas.itemconfig(cid,
                                       fill=f'#{r:02x}{g:02x}{b:02x}')

    def _tick(self):
        if not self._alive:
            return

        now = time.monotonic()
        ms = (now - self._t0) * 1000

        if ms < self.FADE_IN:
            self.root.attributes('-alpha', ms / self.FADE_IN)
        elif ms < self.HOLD_END:
            self.root.attributes('-alpha', 1.0)
        elif ms < self.FADE_OUT_END:
            fade = 1.0 - (ms - self.HOLD_END) / (self.FADE_OUT_END - self.HOLD_END)
            self.root.attributes('-alpha', max(0, fade))
        else:
            self._close()
            return

        if self.WALK_START <= ms < self.WALK_END:
            walk_t = (ms - self.WALK_START) / (self.WALK_END - self.WALK_START)
            eased = _ease_out(walk_t)

            self._update_bg(eased)

            scale = _lerp(self._fig_start_scale, 1.0, eased)
            cy = _lerp(self._fig_start_cy, self._fig_final_cy, eased)

            bounce_amp = _ss(6) * (1.0 - eased)
            bounce = abs(math.sin(walk_t * math.pi * 8)) * bounce_amp
            cy += bounce

            self._update_clawd(scale, self._fig_final_cx, int(cy))

        elif ms >= self.WALK_END and self._bg_blend_step < 30:
            self._update_bg(1.0)

        if self.SETTLE_END <= ms:
            float_y = math.sin(now * 1.2) * _ss(3)
            final_cy = self._fig_final_cy + float_y

            angle = 0
            if self._wiggle_t0 is not None:
                wt = now - self._wiggle_t0
                if wt < 1.8:
                    angle = 18 * math.sin(13 * wt) * math.exp(-3.5 * wt)
                    self._fig_dirty = True
                else:
                    self._wiggle_t0 = None
                    self._fig_dirty = False

            self._update_clawd(1.0, self._fig_final_cx, int(final_cy), angle)

        elif self.WALK_END <= ms < self.SETTLE_END:
            settle_t = (ms - self.WALK_END) / (self.SETTLE_END - self.WALK_END)
            float_y = math.sin(now * 1.2) * _ss(3) * settle_t
            self._update_clawd(1.0, self._fig_final_cx,
                               int(self._fig_final_cy + float_y))

        if ms >= self.SETTLE_END and not self._sparks_active:
            self._sparks_active = True

        if self.TEXT1_START <= ms < self.TEXT1_END:
            p = (ms - self.TEXT1_START) / (self.TEXT1_END - self.TEXT1_START)
            self._fade_chars(self._chars1, p, (38, 38, 33))
        elif ms >= self.TEXT1_END:
            for cid in self._chars1:
                self.canvas.itemconfig(cid, fill='#262621')

        if self.TEXT2_START <= ms < self.TEXT2_END:
            p = (ms - self.TEXT2_START) / (self.TEXT2_END - self.TEXT2_START)
            self._fade_chars(self._chars2, p, (50, 50, 45))
        elif ms >= self.TEXT2_END:
            for cid in self._chars2:
                self.canvas.itemconfig(cid, fill='#32322d')

        if self.TEXT3_START <= ms < self.TEXT3_END:
            p = (ms - self.TEXT3_START) / (self.TEXT3_END - self.TEXT3_START)
            self._fade_chars(self._chars3, p, (95, 95, 90))
        elif ms >= self.TEXT3_END:
            for cid in self._chars3:
                self.canvas.itemconfig(cid, fill='#5f5f5a')

        if self._sparks_active:
            alpha_factor = 1.0
            if ms > self.HOLD_END:
                alpha_factor = max(0, 1.0 - (ms - self.HOLD_END) /
                                   (self.FADE_OUT_END - self.HOLD_END))
            for i, spark in enumerate(self.sparks):
                spark.tick(0.016)
                sz = spark.radius * spark.life
                opacity = spark.life * alpha_factor
                if opacity > 0.07:
                    inv = 1.0 - opacity
                    r = int(_lerp(165, 232, inv))
                    g = int(_lerp(130, 228, inv))
                    b = int(_lerp(85, 220, inv))
                    c = f'#{r:02x}{g:02x}{b:02x}'
                    self.canvas.coords(self.spark_ids[i],
                                       spark.x - sz, spark.y - sz,
                                       spark.x + sz, spark.y + sz)
                    self.canvas.itemconfig(self.spark_ids[i], fill=c, outline='')
                else:
                    self.canvas.itemconfig(self.spark_ids[i], fill='', outline='')

        self.root.after(16, self._tick)

    def _close(self):
        if self._alive:
            self._alive = False
            try:
                self.root.destroy()
            except Exception:
                pass


if __name__ == '__main__':
    WelcomeApp()
