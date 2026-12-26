# Third party sources

All files in this folder are copied unchanged from their public GitHub projects (or the npm builds of them).

| File | Project | Source | License |
|---|---|---|---|
| `tsparticles.slim.bundle.min.js` | tsParticles | https://github.com/tsparticles/tsparticles | MIT |
| `gsap.min.js`, `ScrollTrigger.min.js` | GSAP (GreenSock) | https://github.com/greensock/GSAP | GreenSock standard "no charge" license |
| `fonts/Anton-Regular.woff2` | Anton | https://github.com/google/fonts/tree/main/ofl/anton | SIL Open Font License |
| `fonts/BricolageGrotesque.woff2` | Bricolage Grotesque | https://github.com/google/fonts/tree/main/ofl/bricolagegrotesque | SIL Open Font License |

The fonts are subset to Latin characters and converted to WOFF2 to keep the page light.
The libraries are bundled in the repository instead of loaded from a CDN, so the Home page does not depend on external scripts.
