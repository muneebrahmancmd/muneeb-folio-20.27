# Propagande Studio — Full Static Mirror

A complete, offline-capable mirror of **https://propagande.studio/** — the Nuxt 4 /
Three.js (WebGPU) site of the Propagande creative development studio — captured and
rebuilt so every byte it loads is served locally.

- **Not original work.** Design, copy, imagery, video and the compiled application
  belong to Propagande Studio; the typeface belongs to Due Studio. Read
  [REPO-SAFETY.md](REPO-SAFETY.md) before changing this repository's visibility.
- **Live URL:** none. This project has no public deployment; it runs from your own
  machine (see [Run it](#run-it)). The sandbox preview used during verification was
  a local dev server only.
- **Verified on:** 2026-12-20, against the live production host.

## What it contains

```
index.html                  server-rendered Nuxt 4 home page
preview/index.html          the /preview route (Prismic draft-preview stub)
_payload.json               Prismic content payload, 553 devalue entries
_nuxt/                      60 runtime files — JS + CSS chunks, builds/meta/<buildId>.json
static/
  content/                  10 videos: showreel (HEVC), preview-opti (HEVC), 8 case clips (H.264)
  images/prismic/           161 Prismic images (incl. both social-card crops)
  images/                   hero blur, logo mark, b/h/n card images, bw-blur-highlight
  fonts/                    Lay Grotesk Bold + Semibold (.woff, .woff2)
  msdf/                     MSDF glyph atlas + kerned metrics for the WebGPU headline shader
  textures/                 KTX2 GPU textures, basis transcoder, paper-grain SVGs, team SDF
  prismic-api/              the 8 Prismic relationship documents the payload links to
_ipx/                       57 pre-rendered @nuxt/image variants
_measure/client.js          Cloudflare Web Analytics beacon script (inert, see below)
serve.py                    dev server: HTTP Range, CORS, and the live site's 302 fallback
```

## Run it

```bash
python3 serve.py            # -> http://localhost:8080/
# or
python3 -m http.server 8080
```

Serve it over HTTP — the page uses absolute paths (`/static/…`, `/_nuxt/…`,
`/_payload.json`) and ES module imports, so opening `index.html` with `file://` fails.

`serve.py` adds what a plain static server lacks: byte-range responses (needed for
video seeking), permissive CORS (the worker/WebGPU code needs it), 204 for analytics
POSTs, and live's `302 → /` behaviour for every unknown route, with the same 87-byte
meta-refresh body the production server sends.

## Features reproduced

- WebGPU renderer with WebGL2 fallback (`three.js r186`; headless runs log
  "WebGPU is not available, running under WebGL2 backend" — same as production)
- MSDF-rendered 3D headline text driven by `static/msdf/`
- KTX2 GPU textures with a basis transcoder from `static/textures/gpu/`
- Pinned/lenis scroll rig across hero, studio, focus, cases, services, team, contact
- Six case studies (Rjouice, Menu XL, Terminal Industries, Yard, Inkwell, Ocean X),
  each with scroll-driven H.264 video previews composited into the WebGL canvas
- Fullscreen showreel overlay
- Perforated/mobile/desktop responsive layouts, 11,875px mobile page height
- SSR hydration from `/_payload.json?_b=edc9a56a-612c-4291-9364-c0afbb3ddec4`

## Tech stack

| Layer | Used | Licence |
| --- | --- | --- |
| Framework | Nuxt 4, Vue 3, Vite | MIT |
| 3D / GPU | three.js r186, WebGPU/WebGL2 | MIT |
| Motion | GSAP 3.11.0, Lenis | GreenSock Standard "no charge" (not MIT), Lenis MIT |
| CMS | Prismic via @prismicio/client, @prismicio/vue | Apache-2.0 |
| Images | @nuxt/image (ipx), KTX2 + basis transcoder | MIT |
| Payload codec | devalue | MIT |
| Typefaces | Lay Grotesk (Due Studio) | commercial, per-use |
| Hosting (original) | Cloudflare Pages + Cloudflare Web Analytics | n/a |

## Verification record (measured, not assumed)

| Check | Result |
| --- | --- |
| `_nuxt/` vs live | 56 of 60 files byte-identical; 3 differ only by the patches below; 1 entry is a directory |
| Videos | all 10 md5-identical to `cdn-folio-25.propagande.studio` |
| Prismic images | all 161 md5-identical to their source URLs |
| Fonts / MSDF / textures / icons / manifest | md5-identical to live |
| Route matrix | `/` 200, `/preview` 200, every other path 302 with byte-identical body — matches live exactly |
| DOM parity, `/` | identical element counts (267 div, 48 img, 6 video, 3 canvas, 52 source, 34 a, 17 li, 8 svg, 5 button), identical `id` list, identical link set, identical heading set, 27,813 visible characters matching at all 11 scroll positions |
| DOM parity, `/preview` | identical on all of the above, 27,691 characters |
| Head parity | 18 meta tags, name list identical to live; link rels identical |
| Pixels, desktop | scroll steps 1–2: zero pixels differing beyond 30/255. Hero is a live shader: measured 15–46 mean units of self-change per 1.2s on both, 0.42 when aligned to the same animation phase |
| Pixels, mobile 390×844 | mean diff 0.121 at 2s, 0.062 at 5s vs live; no horizontal overflow |
| Runtime network | 124 requests, **all to localhost, zero external hosts**, zero responses ≥400, zero console errors |
| Secrets | 83 text files scanned against 14 credential patterns — 0 hits |
| Team section order | deliberately randomised on every load, on the live site too — not a defect |

Only two failed requests appear, identical on live and clone: `preview-opti.mp4` and
`showreel-hevc.mp4`. Both are HEVC (`hvc1`), which headless Chromium cannot decode; all
eight H.264 case clips play.

## Deliberate differences from the production site

1. **Asset URLs rewritten to local paths** — `images.prismic.io` →
   `static/images/prismic/`, `cdn-folio-25.propagande.studio/videos` →
   `static/content/`, and the 8 Prismic relationship URLs → `static/prismic-api/`.
2. **Three one-line bundle patches** so local paths are recognised:
   - `_nuxt/CQZa9aUQ.js` — `PrismicMedia` also matches `/static/images/prismic/…`
   - `_nuxt/WayilX1Q.js` — image provider returns `/static/…` unchanged instead of
     prefixing `https://images.prismic.io/`
   - `_nuxt/BLicoNzA.js` — media-type detector accepts site-relative `.mp4`, so case
     video previews still register as videos (without this the WebGL case canvas
     rendered blank)
   No other JavaScript was touched.
3. **Cloudflare Web Analytics disabled** — the inline `__CF$cv$params` bootstrap was
   removed from both pages, so nothing phones home. `/_measure/client.js` is kept,
   byte-identical, and is inert without the bootstrap. This accounts for the 3
   Cloudflare challenge/redirect requests the live site makes and the clone does not.
4. **`og:image` / `twitter:image` are host-relative.** For a public deployment, prefix
   them with your own origin. Both were verified md5-identical to the source crops
   (1200×630 and 1200×600 — the two are different crops, not one image).
5. Image query strings (`?w=280&fm=webp`) are ignored by `serve.py`; the
   original-resolution file is served, so you get a sharper version of the same image.
   For byte-exact resized WebP, rebuild the source project with its ipx provider.

## Repository layout notes

- Folder structure is preserved as delivered — nothing is flattened to root.
- `.gitignore` excludes `node_modules/`, `.env*` (keeps `.env.example`), `.nuxt/`,
  `.output/`, `dist/`, caches, logs, OS junk.
- `.env.example` holds dummy placeholders only; variable names verified against
  `nuxt-modules/prismic` source (`NUXT_PUBLIC_PRISMIC_ENDPOINT`) and Prismic's Nuxt
  guide (`NUXT_PUBLIC_PRISMIC_ACCESS_TOKEN`). No real secret exists in this tree.
- **No `LICENSE` file, on purpose.** There is nothing here that this repo's owner may
  license. See [REPO-SAFETY.md](REPO-SAFETY.md).

## Credit

https://propagande.studio/ — Propagande Studio. Typeface *Lay Grotesk* © Due Studio
(designer Massimiliano Vitti, kerning Igino D. Marini). Bundled libraries remain under
their own licences: three.js and Vue/Nuxt MIT, Prismic SDK Apache-2.0, GSAP under the
GreenSock Standard licence.
