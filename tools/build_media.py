"""Build the Steelwright website's media from the trailer footage.

Reads the 60 fps 4K takes the trailer is cut from (TAKES) and the finished trailer (TRAILER), and writes
assets/img, assets/video and assets/fonts. Needs Pillow and ffmpeg. Run: python tools/build_media.py
"""
import io, os, shutil, subprocess
from PIL import Image, ImageDraw, ImageFont

GAME = r'G:\Steelwright'
TAKES = os.path.join(GAME, r'Temp\agent\trailer2\takes')
TRAILER = os.path.join(GAME, r'Artifacts\Trailer\Steelwright-Publisher-4K60.mp4')
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets')
FFMPEG = 'ffmpeg'
for d in ('img', 'video', 'fonts'):
    os.makedirs(os.path.join(OUT, d), exist_ok=True)

# The takes are HEVC, BT.709, limited range. Convert colours explicitly so stills and clips match the trailer.
TO_RGB = 'in_color_matrix=bt709:in_range=tv:out_range=pc'
TO_709 = 'in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv'
TAGS = ['-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']


def take(name):
    fixed = os.path.join(TAKES, f'{name}_fixed.mkv')
    return fixed if os.path.exists(fixed) else os.path.join(TAKES, f'{name}.mkv')


def frame(name, k):
    """Frame k (60 fps index) of a take as a PIL image."""
    png = subprocess.run([FFMPEG, '-v', 'error', '-i', take(name), '-vf',
                          f'trim=start_frame={k}:end_frame={k + 1},scale=iw:ih:{TO_RGB},format=rgb24',
                          '-frames:v', '1', '-f', 'image2pipe', '-c:v', 'png', '-'], check=True, capture_output=True).stdout
    return Image.open(io.BytesIO(png)).convert('RGB')


def run(*a):
    subprocess.run([FFMPEG, '-hide_banner', '-loglevel', 'error', '-y', *map(str, a)], check=True)


# Screenshots: (take, frame at 60 fps)
stills = {
    'hero': ('dusk', 40), 'refinery-night': ('dusk_night', 480), 'crew': ('crew', 72), 'crew-plant': ('crew', 214),
    'river': ('river', 140), 'vista': ('vista', 92), 'falls': ('falls', 92), 'fell': ('fell', 144), 'saw': ('saw', 60),
    'mine': ('mine', 136), 'casting': ('copper', 78), 'ingots': ('copper', 156), 'steam-engine': ('engine', 160),
    'flywheel': ('engine', 320), 'workshop-smoke': ('engine', 630), 'placement': ('build', 52), 'plant': ('expand', 450),
    'powerhouse': ('late', 90), 'columns': ('late', 272), 'tower': ('late', 362), 'buggy': ('drive', 96),
    'boat': ('boat', 100), 'blast': ('blast', 46), 'oil-rig': ('ocean', 0), 'sea': ('sea', 32),
}
for name, (src, k) in stills.items():
    im = frame(src, k)
    for w, q in ((1920, 80), (960, 76)):
        im.resize((w, w * 9 // 16), Image.LANCZOS).save(os.path.join(OUT, 'img', f'{name}-{w}.webp'), quality=q, method=6)
    if name == 'hero':
        im.resize((1920, 1080), Image.LANCZOS).save(os.path.join(OUT, 'img', 'hero-1920.jpg'), quality=82, optimize=True, progressive=True)
        hero = im

# social preview 1200x630
og = hero.resize((1200, 675), Image.LANCZOS).crop((0, 22, 1200, 652))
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

# Short silent 60 fps loops: (take, first frame, end frame or None, width, crf).
# crew stops before its last frames (a black frame at 273); refinery starts after dusk_night's sun-to-moon
# lighting cut (frames 210 and 223).
# The seam is a cross-dissolve, never black: the clip plays frames [a + X, b) and its last X frames dissolve
# into frames [a, a + X), so its last frame leads straight into its first.
X = 30
loops = {
    'hero': ('expand', 0, None, 1920, 26), 'casting': ('copper', 0, None, 1280, 27), 'steam': ('engine', 0, None, 1280, 27),
    'blast': ('blast', 0, None, 1280, 27), 'boat': ('boat', 0, None, 1280, 27), 'crew': ('crew', 0, 270, 1280, 27),
    'refinery': ('dusk_night', 240, None, 1280, 27),
}
for name, (src, a, b, w, crf) in loops.items():
    b = b or int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v:0', '-show_entries',
                                  'stream=nb_read_packets', '-of', 'csv=p=0', take(src)], capture_output=True, text=True).stdout)
    body = (b - a - X) / 60
    graph = (f'[0:v]scale={w}:-2:flags=lanczos:{TO_709},format=yuv420p,split[s1][s2];'
             f'[s1]trim=start_frame={a + X}:end_frame={b},setpts=PTS-STARTPTS[body];'
             f'[s2]trim=start_frame={a}:end_frame={a + X},setpts=PTS-STARTPTS[head];'
             f'[body][head]xfade=transition=fade:duration={X / 60}:offset={body - X / 60:.4f},format=yuv420p[v]')
    run('-i', take(src), '-filter_complex', graph, '-map', '[v]', '-r', 60, '-c:v', 'libx264', '-preset', 'slow',
        '-crf', crf, '-an', *TAGS, '-movflags', '+faststart', os.path.join(OUT, 'video', f'{name}.mp4'))

# the trailer, 1080p60 for the web
run('-i', TRAILER, '-vf', f'scale=1920:-2:flags=lanczos:{TO_709},format=yuv420p', '-c:v', 'libx264', '-preset', 'slow',
    '-crf', '24', *TAGS, '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart', os.path.join(OUT, 'video', 'trailer.mp4'))
print('done')
