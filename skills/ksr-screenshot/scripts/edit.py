"""Annotate, redact and crop an image, or overlay a coordinate grid on it.

Usage:
  edit.py <in> <out> - < edits.json
  edit.py <in> <out> --grid [STEP]
"""
import json
import math
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

COLORS = {'red': '#E63946', 'orange': '#F77F00', 'green': '#2A9D8F', 'blue': '#1D70B8'}


def die(msg):
    sys.exit(f'edit: {msg}')


def load_font(size):
    """The system sans-serif font, for text beyond ASCII; Pillow's built-in font if there is none."""
    paths = ['/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 'C:/Windows/Fonts/segoeui.ttf']
    if shutil.which('fc-match'):
        found = subprocess.run(['fc-match', '-f', '%{file}', 'sans-serif'], capture_output=True, text=True).stdout
        paths.insert(0, found)
    for path in paths:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            pass
    return ImageFont.load_default(size)


class Painter:
    def __init__(self, img):
        self.img = img
        self.draw = ImageDraw.Draw(img)
        s = max(img.width / 1280, 0.6)  # scale strokes and text with the image
        self.stroke = max(2, round(4 * s))
        self.pad = round(8 * s)
        self.font = load_font(round(22 * s))
        self.marks = []  # bounds of everything drawn, so a crop can keep it

    def clamp(self, x1, y1, x2, y2):
        return [max(x1, 0), max(y1, 0), min(x2, self.img.width - 1), min(y2, self.img.height - 1)]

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
        self.marks.append((x, y, x + w, y + h))

    def box(self, x1, y1, x2, y2, color, label=None):
        p = self.pad
        rect = self.clamp(x1 - p, y1 - p, x2 + p, y2 + p)
        self.draw.rounded_rectangle(rect, radius=2 * p, outline=color, width=self.stroke)
        self.marks.append(rect)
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
        self.marks.append((min(fx, tx) - head, min(fy, ty) - head, max(fx, tx) + head, max(fy, ty) + head))
        if label:
            # Centre the pill beyond the tail, so its edge meets the tail and it never covers the arrow.
            _, w, h, _, _ = self.fit(label)
            ux, uy = -math.cos(angle), -math.sin(angle)
            d = min(w / 2 / abs(ux) if abs(ux) > 1e-9 else math.inf, h / 2 / abs(uy) if abs(uy) > 1e-9 else math.inf)
            self.pill(label, fx + ux * d, fy + uy * d, color, anchor='mm')

    def step(self, x, y, color, label):
        r = self.font.size * 0.75 + self.pad / 2
        self.draw.ellipse([x - r, y - r, x + r, y + r], fill=color, outline='white', width=max(1, self.stroke // 2))
        self.draw.text((x, y), label, fill='white', font=self.font, anchor='mm')
        self.marks.append((x - r, y - r, x + r, y + r))

    def redact(self, x1, y1, x2, y2):
        self.draw.rectangle([x1, y1, x2, y2], fill='#202020')


def grid(img, step):
    overlay = Image.new('RGBA', img.size)
    draw = ImageDraw.Draw(overlay)
    font = load_font(max(12, img.width // 100))
    for x in range(0, img.width, step):
        draw.line([(x, 0), (x, img.height)], fill=(255, 0, 255, 140))
        draw.text((x + 3, 3), str(x), fill=(255, 0, 255, 255), font=font, stroke_width=2, stroke_fill='white')
    for y in range(step, img.height, step):
        draw.line([(0, y), (img.width, y)], fill=(255, 0, 255, 140))
        draw.text((3, y + 3), str(y), fill=(255, 0, 255, 255), font=font, stroke_width=2, stroke_fill='white')
    return Image.alpha_composite(img.convert('RGBA'), overlay).convert('RGB')


def needs_label(e):
    if 'label' not in e:
        die(f'{json.dumps(e)} needs a label')
    return str(e['label'])


def edit(img, edits):
    if not isinstance(edits, list) or not all(isinstance(e, dict) for e in edits):
        die('edits must be a JSON list of objects')
    paint = Painter(img)
    crop = None
    for e in edits:
        name = str(e.get('color', 'red'))
        color = COLORS.get(name.lower(), name)
        label = str(e['label']) if e.get('label') is not None else None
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
    if not crop:
        return img
    x1, y1, x2, y2 = crop
    for mx1, my1, mx2, my2 in paint.marks:  # grow the crop so no mark is cut off
        x1, y1, x2, y2 = min(x1, mx1), min(y1, my1), max(x2, mx2 + 1), max(y2, my2 + 1)
    return img.crop([round(max(x1, 0)), round(max(y1, 0)), round(min(x2, img.width)), round(min(y2, img.height))])


def main():
    mode = sys.argv[3] if len(sys.argv) > 3 else None
    if not (mode == '-' and len(sys.argv) == 4 or mode == '--grid' and len(sys.argv) in (4, 5)):
        die(__doc__.strip())
    src, out = sys.argv[1:3]
    try:
        img = ImageOps.exif_transpose(Image.open(src)).convert('RGBA')
    except OSError as err:
        die(err)
    img = Image.alpha_composite(Image.new('RGBA', img.size, 'white'), img).convert('RGB')
    if mode == '--grid':
        step = sys.argv[4] if len(sys.argv) > 4 else '100'
        if not step.isdigit() or int(step) < 1:
            die(f'grid step must be a whole number of pixels, at least 1, not {step}')
        img = grid(img, int(step))
    else:
        try:
            img = edit(img, json.load(sys.stdin))
        except (ValueError, TypeError, KeyError) as err:
            die(f'bad edits: {err}')
    try:
        img.save(out)
    except (OSError, ValueError) as err:
        die(f'cannot save {out}: {err}')
    print(f'{out} ({img.width}x{img.height})')


main()
