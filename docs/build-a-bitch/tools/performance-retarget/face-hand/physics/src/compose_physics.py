#!/usr/bin/env python3
"""compose_proof.py — side-by-side proof plates: source frame (left) vs Adri
render (right) at matched timestamps, with a measurement band. Face-mechanics
study presentation (CLINICAL-PRESENTATION RULE).
Usage: python3 compose_proof.py <spec.json>  spec: [{src, adri, out, title, lines[]}]
"""
import json, sys
from PIL import Image, ImageDraw, ImageFont

H = 1000
BAND = 185


def font(sz):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
        try:
            return ImageFont.truetype(p, sz)
        except Exception:
            continue
    return ImageFont.load_default()


def main():
    spec = json.load(open(sys.argv[1]))
    for item in spec:
        a = Image.open(item['src']).convert('RGB')
        b = Image.open(item['adri']).convert('RGB')
        a = a.resize((round(a.width * H / a.height), H))
        b = b.resize((round(b.width * H / b.height), H))
        W = a.width + b.width + 12
        plate = Image.new('RGB', (W, H + BAND), (16, 16, 20))
        plate.paste(a, (0, 0))
        plate.paste(b, (a.width + 12, 0))
        d = ImageDraw.Draw(plate)
        d.text((10, H + 8), item['title'], font=font(30), fill=(255, 255, 255))
        y = H + 52
        for ln in item['lines']:
            d.text((10, y), ln, font=font(23), fill=(200, 205, 215))
            y += 30
        d.text((10, 4), 'SOURCE', font=font(26), fill=(255, 220, 120))
        d.text((a.width + 22, 4), 'ADRI — physics pass', font=font(26), fill=(140, 220, 255))
        plate.save(item['out'])
        print('wrote', item['out'], plate.size)


if __name__ == '__main__':
    main()
