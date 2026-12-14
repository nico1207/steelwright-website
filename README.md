# Steelwright website

The marketing website for **Steelwright**, a first-person co-op factory building game. It is a plain static site (HTML, CSS and a little JavaScript, no build step), made to be served by GitHub Pages.

## Publish on GitHub Pages

1. Create an empty repository on GitHub (for example `steelwright`) and push this folder to its `main` branch:

   ```powershell
   git add .
   git commit -m "Steelwright website"
   git remote add origin https://github.com/<your-account>/<repository>.git
   git push -u origin main
   ```

2. On GitHub, open the repository's **Settings → Pages**. Under **Build and deployment**, choose **Deploy from a branch**, then branch `main` and folder `/ (root)`, and save.
3. After a minute the site is live at `https://<your-account>.github.io/<repository>/`. All links in the site are relative, so it works at that address or on a custom domain.

The `.nojekyll` file tells GitHub Pages to serve the files as they are.

The site is live at <https://nico1207.github.io/steelwright-website/>.

### Moving to another address

Social networks need an absolute address for the preview image, so the `og:url` and `og:image` lines in `index.html` hold the full live URL. Update both if the site moves, for example to a custom domain.

## Preview locally

```powershell
python -m http.server 8000
```

Then open <http://localhost:8000>.

## What's where

| Path | Contents |
| --- | --- |
| `index.html` | The whole page: hero, features, eras, co-op, world, trailer, gallery, FAQ |
| `css/style.css` | All styles; colours and fonts are the variables at the top |
| `js/main.js` | Menu, scroll reveals, clips that play only on screen, era carousel, trailer modal, screenshot lightbox |
| `assets/img/` | Screenshots as WebP at 1920 and 960 px wide, logo, icons, `og-image.jpg` (social preview) |
| `assets/video/` | Short silent 60 fps loops (hero, features, closing) and `trailer.mp4` (1080p60, about 45 MB) |
| `assets/fonts/` | Big Shoulders Stencil, Barlow, Barlow Semi Condensed and IBM Plex Mono, with their SIL Open Font License texts |
| `tools/build_media.py` | Rebuilds `assets/` from the 60 fps takes the trailer is cut from, the finished trailer and the game's fonts (needs Pillow and ffmpeg; paths at the top) |

All footage and screenshots are captured in the game. GitHub refuses files over 100 MB and warns above 50 MB, so keep any new trailer under 50 MB (the build script encodes it at about 45 MB).

## Common edits

- **Release date:** search `index.html` for `2028` (hero chip, FAQ, closing section).
- **Store or community links:** add an `<a class="btn btn-primary" href="…">Wishlist on Steam</a>` next to the trailer buttons in the hero and closing sections once the store page exists.
- **Screenshots:** drop new WebP files into `assets/img/` and add a `<button class="shot">` to the gallery grid, following the existing ones.
