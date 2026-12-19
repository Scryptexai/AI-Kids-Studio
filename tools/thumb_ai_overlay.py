"""Title overlay for an AI-illustrated Shorts thumbnail (`tools/thumb_ai_overlay.py BASE.png OUT.jpg`)."""
import sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

base = Image.open(sys.argv[1]).convert("RGB").resize((1080, 1920), Image.LANCZOS)
W, H = base.size
F = "assets/fonts/"
black = ImageFont.truetype(F + "Montserrat_900Black.ttf", 124)
mid = ImageFont.truetype(F + "Montserrat_800ExtraBold.ttf", 44)
hook = ImageFont.truetype(F + "Montserrat_900Black.ttf", 46)

shade = Image.new("L", (W, H), 0)                                   # soft dark band behind the title
ImageDraw.Draw(shade).rectangle((0, 0, W, 430), fill=150)
shade = shade.filter(ImageFilter.GaussianBlur(70))
base = Image.composite(Image.new("RGB", (W, H), (20, 14, 10)), base, shade)
d = ImageDraw.Draw(base)


def centered(y, txt, font, fill, stroke=10, sfill=(20, 14, 10)):
    w = d.textlength(txt, font=font)
    d.text(((W - w) / 2 + 6, y + 8), txt, font=font, fill=(0, 0, 0), stroke_width=stroke, stroke_fill=(0, 0, 0))   # drop shadow
    d.text(((W - w) / 2, y), txt, font=font, fill=fill, stroke_width=stroke, stroke_fill=sfill)


pill = "BIMA ANAK KOS  ·  EP 1"                                   # series pill
pw = d.textlength(pill, font=mid)
d.rounded_rectangle(((W - pw) / 2 - 34, 44, (W + pw) / 2 + 34, 118), 37, fill=(250, 196, 40), outline=(20, 14, 10), width=6)
d.text(((W - pw) / 2, 56), pill, font=mid, fill=(20, 14, 10))
centered(140, "RENDANG", black, (255, 255, 255))
centered(272, "PERTAMA BIMA", ImageFont.truetype(F + "Montserrat_900Black.ttf", 100), (255, 214, 60))

tag = "IBU DATANG 2 JAM LEBIH CEPET!"                              # hook strip, tilted
tw = d.textlength(tag, font=hook)
strip = Image.new("RGBA", (int(tw) + 70, 84), (0, 0, 0, 0))
sd = ImageDraw.Draw(strip)
sd.rounded_rectangle((0, 0, strip.width - 1, 83), 18, fill=(222, 40, 40), outline=(20, 14, 10), width=7)
sd.text((35, 14), tag, font=hook, fill=(255, 255, 255))
strip = strip.rotate(-2.5, expand=True, resample=Image.BICUBIC)
base.paste(strip, ((W - strip.width) // 2, 392), strip)
base.save(sys.argv[2], quality=92)
