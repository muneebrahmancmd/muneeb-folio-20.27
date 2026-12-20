# Read before this repo leaves private

This tree is a byte-verified static mirror of **https://propagande.studio/**, a site
built by Propagande Studio. It is kept as reference material.

Owned by Propagande Studio, not by whoever holds this repo:

- all design, layout, copy and section structure
- `static/images/` (161 Prismic images) and `static/content/` (10 videos)
- the compiled application in `_nuxt/`
- `Lay Grotesk` webfonts in `static/fonts/` and the derived MSDF atlas in
  `static/msdf/` — licensed by Due Studio per use, not redistributable

Practical consequences:

1. No `LICENSE` file is present, deliberately. There is nothing here to license MIT.
2. Do not flip this repository public, deploy it to a domain, or use its media in a
   portfolio piece or client demo without a written licence from Propagande Studio.
3. If you want a publishable project from this work, publish the analysis, not the
   archive: your own explanation and reimplementations of the techniques (WebGPU +
   MSDF text, KTX2 GPU textures with a basis transcoder, pinned Lenis scroll rig),
   with your own assets. See `asset-license-audit.md` in the launch kit.

Technical state of the mirror, verified 2026-12-20:

- 335 files, 133,229,138 bytes; largest single file 31,470,444 bytes
- 56 of 60 `_nuxt` files md5-identical to live; 3 differ by three documented
  one-line localisation patches; 1 entry is the `builds/` directory
- 0 external asset requests at runtime; 0 secrets or tokens anywhere in the tree
- run it with `python3 serve.py`

## Data found by the 2026-12-20 scan (why this stays private)

Credential scan over 85 text files, 14 patterns (AWS, GitHub, Slack, Stripe, OpenAI,
Google, private keys, JWT, Bearer, access_token, password, Prismic token, generic
secret, .env files): **0 hits.** No `.env`, no git config, no keychain, no lockfiles.

Personal-data scan: **none of the repo owner's** email, phone, name or national ID
appears anywhere. **Zero** `/home/user` or `/tmp` path leakage.

What the tree does contain is third-party data copied from the original site:

- staff contact addresses present in `index.html`, `preview/index.html` and
  `_nuxt/DR1I8ST8.js`, identical to the live page:
  `contact@propagande.studio`, `henri@propagande.studio`,
  `namhai@propagande.studio`, `benjamin@propagande.studio`
- named individuals in `static/msdf/team-sdf.9e8e96847251.json`,
  `static/textures/team-sdf.png` and the team portraits in `static/images/prismic/`:
  Henri Heymans, Nam Hai, Benjamin Robinet
- 161 client project images and 10 client videos (Rjouice, Menu XL, Terminal
  Industries, Yard, Inkwell, Ocean X)
