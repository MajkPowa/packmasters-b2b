# HighPack — reference motion study and implementation

Target: public homepage https://www.eloqwnt.com/ (05 December 2026).
Destination: existing HighPack B2B static HTML/CSS/JS catalogue (GitHub Pages).
Fidelity: mixed / motion-faithful to measured hero, section layout inspired by the observed reference, with original HighPack copy, catalogue and motion footage. No reference code, video, images, client logos or testimonials shipped.

## Reference and rebuild

Reanimate (NiazMorshed2007/reanimate) captured 105 frames at 25 fps, 1440×900, 4 seconds plus 200 ms preroll. A second independent reference tracking run and 17 scroll screenshots were inspected. Two HighPack captures used the same viewport, trigger, fps and duration; public observed geometry and opacity only. Original reference video playback was partial/unavailable, so media was rebuilt as original product motion rather than claimed identical.

| Ref visual role | HighPack section / implementation |
|---|---|
| Full-screen grain / aurora hero, overlay nav, two underlined links | Full-screen original mint optical film, calibrated word opacity stagger, desktop navigation contracts on scroll, catalogue CTA |
| Large uppercase manifesto, explanatory text on right | Product value proposition, 2-column intro and links |
| Large cinematic showreel moving/scaling into view | Original 12s four-chapter packaging film; scroll stage scale 0.84→1 |
| Three-column touchpoint gallery | Six independent 4s packaging films in staggered gallery; direct category buttons |
| Brand/logo marquee | Genuine category/type typographic strip, no invented customers |
| Selected work 2×2 visual cards | Four featured product families and flexible formats (catalogue links) |
| Testimonial cards | Eight buyer industries; no invented reviews |
| Dark method section | HighPack workflow, animated dotted pattern, direct collaboration link |
| About team | HighPack explanation and floating original product visuals / real SKU count |
| Two engagement cards | Two ways to buy: KUMO catalogue vs flexible enquiry |
| Large closing proposition | HighPack sales statement and quote CTA |
| Article cards | Three product selection guides and actual catalogue entry links |
| Dark footer | Navigation, verified catalogue source/limitations, large HighPack identity |
| Required addition | Searchable 148-item B2B catalogue, original SKU and 3D/RFQ interactions preserved |

## Measured hero

Reference actual font Zalando Sans 400/500. Independent OFL Fontsource distribution included locally with Czech latin-ext subset and license.
Observed ambient periods 9 s, 6.5 s and 11 s, ease-in-out alternation; ticker 200 s linear. Original gradients and packaging footage. The reference has no vertical movement on the first hero word; primarily opacity.

At equal 1440×900 viewport, final matched header height 96px and headline block x40/y422/w800/h176px (reference x40/y421.59/w800/h176). Text obviously differs as requested.
The reference first word reached opacity thresholds 0.05/0.5/0.9/0.99 at 1475.9/1524.1/1749.5/2007.2ms.
First HighPack iteration 1261.5/1354.8/1542.5/1768ms: too early.
Second HighPack iteration 1468.3/1514.4/1712.8/1932.1ms: deviations −7.6/−9.7/−36.7/−75.1ms, within 80ms target for tracked milestone samples. Reference cold-load timing itself varied by 140ms between separate runs.
Reanimate easing comparison after time normalization reported maximum opacity difference 0.05; final visible duration 553ms; no overshoot. This validates the tracked first hero word, not every animation on the reference site.
Full-frame pixel mismatch is expected and is not a pass criterion for this mixed-fidelity design (original copy, green palette, new brand, video and absence of cookie popup). First iteration full-frame comparison reported 67.78% different. No assertion of pixel-identical site or original media timing.

## Media

Original assets in assets/motion; source scripts in tools/generate-motion.py and tools/generate-motion-tiles.py. Hero 8s 1280×720 24fps, product reel 12s 1280×720 24fps, six 4s 720×480 24fps tile loops. MP4 H.264, mute, posters, viewport-controlled playback and pause controls. Reduced-motion falls back to static posters. 1.1MB total motion assets. All eight complete decode verified.
Visual product concepts remain labelled as illustrative and do not confer technical specifications/certifications.

## Validation

Run python tools/test.py <url>. Three viewports 1440/390/320, 148 SKU, all twelve flexible reference photos, GLB verification, cart persistence and HighPack RFQ export. Additional visual playback tests verify six tile videos, autoplay/pause/resume, reduced motion and no horizontal overflow; reference captures and side-by-side diagnostics stay local under ignored .reanimate/highpack/.
Public preview intentionally noindex. Existing GitHub Pages URL is retained to avoid breaking shared links. No supplier outreach or actual order submission.
### Third iteration and whole text sequence

Measured all six original title words and supporting nodes; their relative stagger is ~45 ms, kicker begins alongside the first word, paragraph +92 ms and CTA +180 ms; supporting elements rise 24 px. Third implementation uses 45/90/180 ms, 24 px slide, and reference type metrics (80 px/88 px, 1.6 px negative tracking, 21 px/31.2 px body). Final headline x40.03/y421.56/w800/h176; original x40/y421.59/w800/h176. Supporting text positions match to <0.1 px except content-dependent widths, and CTA block height differs by 6.75 px.

Final first-word thresholds 1452.1/1542.3/1724.3/1942.1 ms; versus filmed reference −23.8/+18.2/−25.2/−65.1 ms. Final stagger relative to first: 0/48/90/133/175 ms compared to reference 0/45/92/138/180 ms (fifth-word deviation 5 ms). Final paragraph +90.2 ms, CTA +175.3 ms. Reanimate normalized easing comparison mean opacity error 0.01, max 0.16. Second 105/105 full-frame comparison returned 64.19% pixel mismatch and failed aggregate activity timing: reference cookie notice, original colors/copy and background footage differ. The local reference showreel could not be fully played, so original product video sequence is not a frame-exact match.
### Fourth iteration: intro and navigation reveal

Frame contact sheets showed the reference opens with a centered logo scene before the header appears; the third comparison's aggregate activity therefore failed despite matching individual text opacity. The fourth HighPack iteration adds an original centered H intro, 1.95-second maximum, an independently generated gradient, and staggered header/nav fade. It is non-blocking, once per tab session, skipped for anchor links and reduced motion, and dismissed if the visitor scrolls or clicks. The third run's full-frame mismatch was 63.98%; the remaining differences are brand palette, own footage, typography string lengths, and no artificial blank loading or cookie prompt. Fourth 105-frame capture was inspected (intro, transition, headline and settled state). Reference video could not be reproduced frame-for-frame.