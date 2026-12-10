#!/usr/bin/env python3
# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this file,
# You can obtain one at https://mozilla.org/MPL/2.0/.
"""Generates placeholder Android branding for the TV fork.

Replace the output with real artwork once the app name is chosen.
Usage: python3 tv/branding/make_placeholders.py
"""

import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'android')
BG = (38, 50, 72, 255)  # slate
FG = (255, 255, 255, 255)
DENSITIES = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}
LABEL = 'TV'

CHANNELS = {
    'res_tvfork_default': 'TVFork - Debug',
    'res_tvfork': 'TVFork',
}

VECTOR = """<?xml version="1.0" encoding="utf-8"?>
<!-- Placeholder themed icon for the TV fork: a TV outline. -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
  <path
      android:pathData="M34,38h40a4,4 0,0 1,4 4v24a4,4 0,0 1,-4 4h-40a4,4 0,0 1,-4 -4v-24a4,4 0,0 1,4 -4zM38,42v24h32v-24zM44,74h20v3h-20z"
      android:fillColor="#000000"
      android:fillType="evenOdd"/>
</vector>
"""

CONSTANTS = """<?xml version="1.0" encoding="utf-8"?>
<!-- Placeholder app name for the TV fork. Replace when the name is chosen. -->
<resources>
    <string name="app_name" translatable="false">{name}</string>
    <string name="bookmark_widget_title" translatable="false">{base} bookmarks</string>
    <string name="search_widget_title" translatable="false">{base} search</string>
    <string name="quick_action_search_widget_title" translatable="false">{base} quick action search</string>
</resources>
"""


def font(px):
    for path in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
                 '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(path):
            return ImageFont.truetype(path, px)
    return ImageFont.load_default(px)


def label(img, box, size):
    d = ImageDraw.Draw(img)
    f = font(size)
    l, t, r, b = d.textbbox((0, 0), LABEL, font=f)
    x0, y0, x1, y1 = box
    d.text((x0 + (x1 - x0 - (r - l)) / 2 - l, y0 + (y1 - y0 - (b - t)) / 2 - t),
           LABEL, font=f, fill=FG)


def save(img, *parts):
    path = os.path.join(OUT, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path, optimize=True)


def legacy_icon(px):
    img = Image.new('RGBA', (px, px), (0, 0, 0, 0))
    m = px // 12
    ImageDraw.Draw(img).rounded_rectangle((m, m, px - m, px - m), px // 5, BG)
    label(img, (0, 0, px, px), int(px * 0.42))
    return img


def main():
    for channel, name in CHANNELS.items():
        base = channel + '_base'
        for dens, scale in DENSITIES.items():
            # Launcher icon (48dp) and first-run logo (96dp).
            save(legacy_icon(round(48 * scale)), base, f'mipmap-{dens}',
                 'app_icon.png')
            save(legacy_icon(round(96 * scale)), channel, f'drawable-{dens}',
                 'fre_product_logo.png')
            # Adaptive icon layers (108dp; keep content in the 66dp safe zone).
            px = round(108 * scale)
            save(Image.new('RGBA', (px, px), BG), base, f'mipmap-{dens}',
                 'layered_app_icon_background.png')
            # Chromium's ic_launcher.xml draws this layer over a white
            # background, so it must be opaque (full-bleed slate).
            fg = Image.new('RGBA', (px, px), BG)
            safe = round(21 * scale)
            label(fg, (safe, safe, px - safe, px - safe), int(px * 0.26))
            save(fg, base, f'mipmap-{dens}', 'layered_app_icon.png')
        for d in ('drawable', 'drawable-night'):
            os.makedirs(os.path.join(OUT, base, d), exist_ok=True)
            with open(os.path.join(OUT, base, d, 'themed_app_icon.xml'), 'w') as f:
                f.write(VECTOR)
        os.makedirs(os.path.join(OUT, base, 'values'), exist_ok=True)
        with open(os.path.join(OUT, base, 'values', 'channel_constants.xml'),
                  'w') as f:
            f.write(CONSTANTS.format(name=name, base='TVFork'))


if __name__ == '__main__':
    main()
