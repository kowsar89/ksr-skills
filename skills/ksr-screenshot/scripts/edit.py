"""Annotate, redact and crop an image, or overlay a coordinate grid on it.

Usage:
  edit.py <in> <out> '<json list of edits>'
  edit.py <in> <out> --grid [STEP]
"""
import json
import math
import sys

from PIL import Image, ImageDraw, ImageFont

COLORS = {'red': '#E63946', 'orange': '#F77F00', 'green': '#2A9D8F', 'blue': '#1D70B8'}


def die(msg):
    sys.exit(f'edit: {msg}')


class Painter:
    def __init__(self, img):
        self.img = img
        self.draw = ImageDraw.Draw(img)
        s = max(img.width / 1280, 0.6)  # scale strokes and text with the image
        self.stroke = max(2, round(4 * s))
        self.pad = round(8 * s)
        self.font = ImageFont.load_default(round(22 * s))

    def fit(self, label):
        """Wrap the label to the image width; return it with its pill's width and height."""
        room = self.img.width - 2 * self.pad
        fits = lambda text: self.draw.textlength(text, font=self.font) <= room
        lines = []
        for para in label.split('\n'):
            line = ''
            for word in para.split(' '):
                if fits(f'{line} {word}' if line else word):
                    line = f'{line} {word}' if line else word
                    continue
                if line:
                    lines.append(line)
                while not fits(word):  # break a word wider than the image, such as a URL
                    cut = max(n for n in range(1, len(word) + 1) if n == 1 or fits(word[:n]))
                    lines.append(word[:cut])
                    word = word[cut:]
                line = word
            lines.append(line)
        label = '\n'.join(lines)
        l, t, r, b = self.draw.multiline_textbbox((0, 0), label, font=self.font)
        return label, r - l + 2 * self.pad, b - t + 2 * self.pad, l, t

    def pill(self, label, x, y, color, anchor='lt'):
        """Draw white text on a rounded colour pill; anchor 'lt' puts (x, y) top-left, 'mm' centres it."""
        label, w, h, l, t = self.fit(label)
        if anchor == 'mm':
            x, y = x - w / 2, y - h / 2
        x = min(max(x, 0), self.img.width - w)
        y = min(max(y, 0), self.img.height - h)
        self.draw.rounded_rectangle([x, y, x + w, y + h], radius=self.pad, fill=color)
        self.draw.multiline_text((x + self.pad - l, y + self.pad - t), label, fill='white', font=self.font)

    def box(self, x1, y1, x2, y2, color, label=None):
        p = self.pad
        self.draw.rounded_rectangle([x1 - p, y1 - p, x2 + p, y2 + p], radius=2 * p, outline=color, width=self.stroke)
        if label:
            above = y1 - 2 * p - self.fit(label)[2]
            self.pill(label, x1 - p, above if above >= 0 else y2 + 2 * p, color)

    def arrow(self, fx, fy, tx, ty, color, label=None):
        angle = math.atan2(ty - fy, tx - fx)
        head = 5 * self.stroke
        base = (tx - head * math.cos(angle), ty - head * math.sin(angle))
        self.draw.line([(fx, fy), base], fill=color, width=self.stroke)
        self.draw.polygon([(tx, ty)] + [
            (tx - head * math.cos(angle + d), ty - head * math.sin(angle + d)) for d in (0.45, -0.45)
        ], fill=color)
        if label:
            self.pill(label, fx, fy, color, anchor='mm')

    def step(self, x, y, color, label):
        r = self.font.size * 0.75 + self.pad / 2
        self.draw.ellipse([x - r, y - r, x + r, y + r], fill=color, outline='white', width=max(1, self.stroke // 2))
        self.draw.text((x, y), label, fill='white', font=self.font, anchor='mm')

    def redact(self, x1, y1, x2, y2):
        self.draw.rectangle([x1, y1, x2, y2], fill='#202020')


def grid(img, step):
    overlay = Image.new('RGBA', img.size)
    draw = ImageDraw.Draw(overlay)
    font = ImageFont.load_default(max(12, img.width // 100))
    for x in range(0, img.width, step):
        draw.line([(x, 0), (x, img.height)], fill=(255, 0, 255, 140))
        draw.text((x + 3, 3), str(x), fill=(255, 0, 255, 255), font=font, stroke_width=2, stroke_fill='white')
    for y in range(step, img.height, step):
        draw.line([(0, y), (img.width, y)], fill=(255, 0, 255, 140))
        draw.text((3, y + 3), str(y), fill=(255, 0, 255, 255), font=font, stroke_width=2, stroke_fill='white')
    return Image.alpha_composite(img.convert('RGBA'), overlay)


def needs_label(e):
    if 'label' not in e:
        die(f'{json.dumps(e)} needs a label')
    return str(e['label'])


def edit(img, edits):
    paint = Painter(img)
    crop = None
    for e in edits:
        color = COLORS.get(e.get('color', 'red'), e.get('color'))
        label = e.get('label')
        if 'box' in e:
            paint.box(*e['box'], color, label)
        elif 'arrow' in e:
            paint.arrow(*e['arrow'], color, label)
        elif 'text' in e:
            paint.pill(needs_label(e), *e['text'], color)
        elif 'step' in e:
            paint.step(*e['step'], color, needs_label(e))
        elif 'redact' in e:
            paint.redact(*e['redact'])
        elif 'crop' in e:
            crop = e['crop']
        else:
            die(f'unknown edit {json.dumps(e)}')
    return img.crop(crop) if crop else img


def main():
    if len(sys.argv) < 4:
        die(__doc__.strip())
    src, out, arg = sys.argv[1:4]
    try:
        img = Image.open(src).convert('RGB')
    except OSError as err:
        die(err)
    if arg == '--grid':
        step = sys.argv[4] if len(sys.argv) > 4 else '100'
        if not step.isdigit() or int(step) < 1:
            die(f'grid step must be a whole number of pixels, at least 1, not {step}')
        img = grid(img, int(step))
    else:
        try:
            img = edit(img, json.loads(arg))
        except (ValueError, TypeError, KeyError) as err:
            die(f'bad edits: {err}')
    img.convert('RGB').save(out)
    print(f'{out} ({img.width}x{img.height})')


main()
