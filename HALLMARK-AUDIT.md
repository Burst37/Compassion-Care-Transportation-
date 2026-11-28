# Hallmark audit (Nutlope/hallmark v2.0.0, `audit`)

Run on 2026-11-28 with `sloplint.mjs --genre editorial`. The browser-render step didn't run because there's no headless Chromium driver for the linter here, so this covers static checks only.

## Fixed in this pass (new pages)
- Removed the tracked-capital "eyebrow" labels from the city, facility, service-area and Spanish pages. The county now sits in the lead sentence.
- Replaced the middle-dot link strings (`A · B · C`) with line breaks on the home page and the facilities page.

## Left as is: the owner's existing design (fixing these needs a restyle)
| Gate | Where | What Hallmark flags |
| --- | --- | --- |
| 2a purple-to-blue gradient | `style.css` body, `#reception-panel`, `.area-section`, section `::before` | The most recognisable "AI site" tell. Use one anchor hue instead. |
| 48 colour literals (183) | `style.css` lines 15–170 | Hex colours sit outside the `:root` tokens. Lift them into tokens. |
| 67 / 54 tracked capitals | `.eyebrow`, `.service-name`, `.recap-number`, `.service-index a`, buttons | Labels are letter-spaced capitals ("OUR SERVICE AREA", "UNDERSTAND YOUR RIDE"). |
| 37 seven font families | `style.css:61` | Vollkorn, Hanken Grotesk, Clash Display, Satoshi and more. Three is the ceiling. |
| 29 glass header | `.site-header` | Backdrop blur over translucent navy. |
| 11 hover lift on everything | `.button`, `.menu-toggle`, `.reception-launcher` | The same translateY plus shadow on every element. |
| 40/41 contrast | `.button:hover` | 1.04:1. The label disappears on hover. |
| 58 word count | `index.html` | About 2,500 visible words, against Hallmark's ceiling of 450 per page. |
| 24a/24b spacing | `style.css` | 53 raw paddings off the 4px scale (10px, 14px, 22px…). |
| 19 dashes | copy | The "Dallas–Fort Worth" en dash is the region's real name, so it's kept on purpose. |
| F15 | page | Two container widths and five different column gaps. |

## Recommendation
For the "looks designed, not generated" finish, the next step is `/hallmark redesign dist/ (restyle)`: keep the layout and content, and replace the gradient, colours, fonts and labels with one tokenised system. It touches every page, so it needs the owner's approval first.
