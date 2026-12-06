# PhySim · Physics Simulations

Interactive physics simulations for HKDSE Physics and Junior Science at Sing Yin Secondary School.
Served by GitHub Pages at **https://syssch.github.io/physim/**.

The simulations used to be embedded on the school's Google Site
(`sites.google.com/singyin.edu.hk/physim`). Each one is now a standalone page that works on
computers, tablets and phones. The URLs use the same paths as the Google Site, for example:

| Google Site | GitHub Pages |
|---|---|
| `…/physim/physics/force-and-motion/free-fall-motion` | `syssch.github.io/physim/physics/force-and-motion/free-fall-motion/` |

## Folder layout

```
index.html                 Home page (search, topic chips, cards)
404.html                   "Page not found" page
favicon.svg
physics/<topic>/<sim>/index.html
junior-science/<sim>/index.html
physics/index.html, physics/<topic>/index.html   Redirects to the matching part of the home page
assets/
  sim.css, sim.js          Shared helpers: "All sims" button, collapsible control panels on phones
  sim-early.js             Stops sims resetting when a phone's address bar hides/shows; adds touch pan/pinch helper
  img/                     Earth textures (self-hosted)
  thumbs/                  Card thumbnails for the home page
  vendor/                  Local copies of Tailwind (compiled), Three.js, Chart.js, MathJax, Font Awesome, fonts
.nojekyll                  Tells GitHub Pages to serve files as-is
_dev/                      Sim sources, build scripts and tests (see AGENTS.md)
AGENTS.md, CLAUDE.md       Maintainer and agent guide
```

No page loads anything from a CDN, so the site also works on networks that block CDNs.

## Mobile-friendly changes

* Every sim has a phone layout. Below 900 px wide, the sim area stacks above its controls, and
  canvases get sensible heights instead of a fixed 16:9 box. The desktop layout is unchanged.
* Full-screen 3D sims (Cavendish, Orbits at Different Heights, Periscope) put their control panel in
  a bottom sheet with a **Hide/Show** button.
* Touch input: drag to pan and pinch to zoom on the projectile canvases. Taps work wherever clicks did.
* Fixes that also affected the old Google Site:
  * Orbits at Different Heights: its Earth texture links were dead, so it now uses self-hosted textures.
  * Interference Pattern: MathJax was being called before it had loaded.
  * Monkey & Hunter: the slider labels showed raw `$H$` / `$V_0$`.
  * Normal Reaction: the W and N labels overlapped.
  * Orbits under Gravity: its Earth image now comes from this site instead of freesvg.org.

## Editing or adding a simulation

The pages in this folder are **built output**. The sources and build tools are in `_dev/`:

* `_dev/work/<section>/<topic>/<slug>.html` holds the source of each sim.
* `_dev/build/sims.json` lists every sim with its topic and title.
* `_dev/build/release.sh` rebuilds the site and copies it to the repo root.

The full workflow is in **[AGENTS.md](AGENTS.md)**, written for maintainers and AI agents. It covers adding a sim, the
phone-layout conventions, testing and per-sim notes.

To make a quick fix without the build tools, you can edit `…/<sim>/index.html` directly. Make the same change in
the matching `_dev/work/…` source as well, or the next rebuild will undo it.
