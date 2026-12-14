"""Build the Steelwright website's media from the trailer footage."""
import os, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont

SRC = r'G:\Steelwright\Temp\agent\ultra'
GAME = r'G:\Steelwright'
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets')
FFMPEG = 'ffmpeg'
for d in ('img', 'video', 'fonts'):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)

stills = {
    'hero': 'dusk/0020', 'refinery-night': 'dusk/0182', 'crew': 'crew/0036', 'crew-plant': 'crew/0107',
    'river': 'river/0070', 'vista': 'vista/0046', 'falls': 'falls/0046', 'meadow': 'light/0017',
    'fell': 'fell/0072', 'saw': 'saw/0030', 'mine': 'mine/0068', 'anvil': 'forge/0031',
    'casting': 'copper/0039', 'ingots': 'copper/0078', 'crusher': 'hand/0026', 'steam-engine': 'engine/0080',
    'flywheel': 'engine/0160', 'workshop-smoke': 'engine/0319', 'placement': 'build/0026',
    'workshop': 'expand/0000', 'plant-growing': 'expand/0112', 'plant': 'expand/0225',
    'powerhouse': 'late/0045', 'columns': 'late/0136', 'tower': 'late/0181', 'buggy': 'drive/0048',
    'boat': 'boat/0050', 'blast': 'blast/0023', 'blast-cloud': 'blast/0046', 'oil-rig': 'ocean/0000',
    'sea': 'sea/0016', 'refinery-dusk': 'dusk/0122',
}
for name, src in stills.items():
    im = Image.open(os.path.join(SRC, src + '.jpg')).convert('RGB')
    for w, q in ((1920, 80), (960, 76)):
        im.resize((w, w * 9 // 16), Image.LANCZOS).save(os.path.join(OUT, 'img', f'{name}-{w}.webp'), quality=q, method=6)
    if name == 'hero':
        im.resize((1920, 1080), Image.LANCZOS).save(os.path.join(OUT, 'img', 'hero-1920.jpg'), quality=82, optimize=True, progressive=True)

# social preview 1200x630
og = Image.open(os.path.join(SRC, 'dusk/0020.jpg')).convert('RGB')
og = og.resize((1200, 675), Image.LANCZOS).crop((0, 22, 1200, 652))
logo = Image.open(os.path.join(GAME, r'Assets\Steelwright\Art\UI\TitleLogo.png')).convert('RGBA')
shade = Image.new('RGBA', og.size, (0, 0, 0, 0))
dr = ImageDraw.Draw(shade)
for x in range(700):
    dr.line((x, 0, x, 630), fill=(14, 19, 23, int(215 * (1 - x / 700) ** 1.3)))
og = Image.alpha_composite(og.convert('RGBA'), shade)
lg = logo.resize((560, int(560 * logo.height / logo.width)), Image.LANCZOS)
og.alpha_composite(lg, (60, 225))
og.convert('RGB').save(os.path.join(OUT, 'img', 'og-image.jpg'), quality=86)
shutil.copy(os.path.join(GAME, r'Assets\Steelwright\Art\UI\TitleLogo.png'), os.path.join(OUT, 'img', 'logo.png'))
logo.resize((640, int(640 * logo.height / logo.width)), Image.LANCZOS).save(os.path.join(OUT, 'img', 'logo-640.webp'), quality=90)

# favicon: stencil S on charcoal
fontdir = os.path.join(GAME, r'Assets\Steelwright\UI\Fonts')
for size in (32, 180, 512):
    fav = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(fav)
    d.rounded_rectangle((0, 0, size - 1, size - 1), radius=size // 6, fill=(30, 35, 40, 255))
    f = ImageFont.truetype(os.path.join(fontdir, r'BigShouldersStencil\BigShouldersStencil-Bold.ttf'), int(size * .86))
    d.text((size / 2, size / 2 + size * .02), 'S', font=f, anchor='mm', fill=(255, 179, 46, 255))
    fav.save(os.path.join(OUT, 'img', f'icon-{size}.png'))

# fonts (SIL OFL)
for fam, files in {
    'BigShouldersStencil': ['BigShouldersStencil-Bold.ttf'], 'BarlowSemiCondensed': ['BarlowSemiCondensed-SemiBold.ttf'],
    'Barlow': ['Barlow-Regular.ttf', 'Barlow-Medium.ttf'], 'IBMPlexMono': ['IBMPlexMono-Medium.ttf'],
}.items():
    for f in files:
        shutil.copy(os.path.join(fontdir, fam, f), os.path.join(OUT, 'fonts', f))
    shutil.copy(os.path.join(fontdir, fam, 'OFL.txt'), os.path.join(OUT, 'fonts', f'OFL-{fam}.txt'))

def run(*a):
    subprocess.run([FFMPEG, '-hide_banner', '-loglevel', 'error', '-y', *a], check=True)

# short silent loops from frame sequences (fade at the seam)
loops = {'hero': ('expand', 1920, 27), 'casting': ('copper', 1280, 28), 'steam': ('engine', 1280, 28),
         'blast': ('blast', 1280, 28), 'boat': ('boat', 1280, 28), 'crew': ('crew', 1280, 28), 'refinery': ('dusk', 1280, 28)}
for name, (folder, w, crf) in loops.items():
    n = len([f for f in os.listdir(os.path.join(SRC, folder)) if f.endswith('.jpg')])
    dur = n / 30
    vf = f'scale={w}:-2:flags=lanczos,fade=t=in:st=0:d=0.4,fade=t=out:st={dur - 0.5:.2f}:d=0.5,format=yuv420p'
    run('-framerate', '30', '-i', os.path.join(SRC, folder, '%04d.jpg'), '-vf', vf, '-c:v', 'libx264',
        '-preset', 'slow', '-crf', str(crf), '-an', '-movflags', '+faststart', os.path.join(OUT, 'video', f'{name}.mp4'))

# the trailer, 1080p for the web
run('-i', os.path.join(GAME, r'Artifacts\Trailer\Steelwright-Publisher-4K.mp4'), '-vf', 'scale=1920:-2:flags=lanczos,format=yuv420p',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '25', '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart',
    os.path.join(OUT, 'video', 'trailer.mp4'))
print('done')
