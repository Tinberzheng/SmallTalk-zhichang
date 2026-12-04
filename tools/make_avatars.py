# -*- coding: utf-8 -*-
"""生成两张本地头像（不依赖网络图片）。

字体按平台自动查找，也可用环境变量 AVATAR_FONT 指定；找不到时退回 Pillow 默认字体，
不会因为换了操作系统而直接报错。
"""

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parents[1]
OUT = BASE / "assets"
OUT.mkdir(exist_ok=True)

FONT_CANDIDATES = [
    os.getenv("AVATAR_FONT", ""),
    r"C:\Windows\Fonts\msyh.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
]

SCALE = 4
SIZE = 96 * SCALE


def load_font(size: int):
    for path in FONT_CANDIDATES:
        if path and Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def make(name: str, bg: str, ring: str, ink: str, text: str) -> None:
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pad = 4 * SCALE
    d.ellipse((pad, pad, SIZE - pad, SIZE - pad), fill=bg, outline=ring, width=5 * SCALE)
    font = load_font(42 * SCALE)
    box = d.textbbox((0, 0), text, font=font)
    x = (SIZE - (box[2] - box[0])) / 2 - box[0]
    y = (SIZE - (box[3] - box[1])) / 2 - box[1]
    d.text((x, y), text, font=font, fill=ink)
    img = img.resize((96, 96), Image.LANCZOS)
    img.save(OUT / name)


make("avatar-sister.png", "#f8ecd1", "#d9634f", "#d9634f", "姐")
make("avatar-you.png", "#e3f2f7", "#7d8f69", "#557153", "你")
print("written", sorted(p.name for p in OUT.glob("*.png")))
