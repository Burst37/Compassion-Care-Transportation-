# Pricing Audit — compassioncaretransport.com (sourced, low-end, December 2026)

Every figure below has a source, listed in §6. Where no published price exists, the line is costed as **hours × a published hourly rate**. The hours are our estimate and are marked **(est. hours)**. Sources are public web pages read via Firecrawl on 2026-12-16; several are vendor blogs with an interest in the numbers they publish. Treat these as market benchmarks, not quotes.

## 1. Market anchors

| Benchmark | Figure | Source |
|---|---|---|
| Typical web design project on Clutch | **Under $10,000** for most projects; average $38,105 (pulled up by large projects) | [1] Clutch |
| Small-business buyers' last website spend | 61% spent under $10,000 | [2] theonrep, citing Clutch 2026 |
| US web designer hourly rate | $108 average, **$100 median** | [3] Web Designer Academy 2026 (103 respondents) |
| US custom-code hourly rate | Freelancer median **$135**; agency median **$232** | [4] ProjectCostEstimator 2026 |
| US web design agency listed rate | **$100–149/hr** | [5] Clutch listings, via Haus Advisors |
| 5–15 page business site | Freelancer **$3,650–7,300** (median $5,200); agency **$6,350–12,750** (median $9,100) | [4] |
| NEMT-specialist agency (MedFlow Digital) | Monthly plans at **$499 / $899 / $1,499**, website included (5 / 10 / 25 pages) | [6] medflowdigital.com/pricing (published schema prices) |
| Cheapest NEMT site on the market | Fiverr NEMT WordPress gig, **$100–200** | [7] |

## 2. The site, feature by feature

What's live: about 54 English pages (home, 7 services, facilities, privacy, accessibility, 45 DFW city pages), a full Spanish mirror (108 pages total, about 24,000 English words), 8 AI videos, a bilingual real-time voice receptionist, ride and referral intake API, drive-time API, a GSAP motion layer, schema and sitemaps, and a test suite.

| Feature | Low (freelancer) | High (US agency) | How it's priced |
|---|---|---|---|
| Core site, about 12 pages (design, home, 7 services, facilities, legal) | **$3,650** | **$12,750** | Published business-site range [4] |
| 45 city landing pages | **$2,250** | **$9,000** | Low: 45 × 0.5 h (est. hours) × $100/hr [3]. High: 45 × $200/page, the bottom of the $200–600/page agency rate [8] |
| Spanish translation (~24,000 words) | **$2,170** | **$3,600** | $0.09/word EN→ES [9][10] to $0.15/word US average [11] |
| Spanish site build (mirror, hreflang, translated forms) | **$1,000** | **$3,710** | Low: quoted "2–3 days, $1,000" for adding Spanish [12]. High: 16 h (est. hours) × $232/hr [4] |
| AI voice receptionist (setup) | **$499** | **$10,000** | Low: AgentZap template setup fee [13]. High: agency custom voice agent package, $5,000–10,000 [14] |
| 8 AI video clips (10–15 s) | **$200** | **$4,000** | Low: 8 × $25 (Fiverr AI video, clips under 30 s) [15]. High: 8 × $500 (top of the $100–500 performance-ad range) [16] |
| Intake/referral API, drive-time API, motion layer, schema, tests | **$3,000** | **$11,600** | 30–50 h (est. hours) × $100/hr [3] to $232/hr [4] |
| **Total** | **$12,769** | **$54,660** | |

### Quote (low end, used throughout)

Per the owner's direction, this audit **quotes the low end of every sourced range**.

| Line | Low-end price |
|---|---|
| Core site (~12 pages) | $3,650 |
| 45 city pages | $2,250 |
| Spanish translation | $2,170 |
| Spanish site build | $1,000 |
| AI voice receptionist setup | $499 |
| 8 AI video clips | $200 |
| APIs, motion, schema, tests | $3,000 |
| Branded ride receipts, client + owner copy (added Dec 16) | $600 (6 est. hours × $100/hr [3]) |
| FAQ pages EN/ES + FAQ schema + llms.txt (added Dec 16) | $400 (4 est. hours × $100/hr [3]) |
| **Build total** | **$13,769 → quote ≈ $13,800** |

For reference only: the same work at mid-market small-agency rates comes to about $28.7k, and at top US agency rates about $54.7k.

How this compares:
- **Above typical SMB spend:** most Clutch web projects and 61% of small-business sites cost under $10k [1][2].
- **Below Clutch's average web-design project** ($38,105) [1].
- **About 2–5× a year of a NEMT-specialist plan:** MedFlow's $499–1,499/mo plans come to $6k–18k a year [6]. Those plans don't include a voice agent, a Spanish site or 45 city pages.

## 3. Recurring (monthly)

| Item | Range | Source |
|---|---|---|
| Hosting and maintenance (managed plan with a person) | **$150–350** | [17] GruffyGoat; standard WP care tier $100–199 [18] |
| Voice agent management | **$200–2,000** | [14] |
| Voice receptionist SaaS, for comparison | $24.95 to $1,500+ | [13] TargetDial (13 plans compared) |
| Local SEO, US agencies | **$500–3,000**; single location $600–1,200 | [19] (WebFX survey of 250 marketers); [8] Arc4 |
| NEMT-specialist all-in plan | $499 / $899 / $1,499 | [6] |

**Monthly retainer (low end):** care plan $100 (bottom of the standard tier [18]) + voice management $200 [14] = **$300 a month**. With local SEO at the $500 floor [19]: **$800 a month**.

## 4. Upsells (what this site is missing)

| Add-on | Vendor cost | Build cost (low end) |
|---|---|---|
| Business email on the domain | Google Workspace Starter **$7/user/mo** (annual) or $8.40 flexible [20] | 2 h (est. hours) × $100 = **$200** |
| HIPAA forms with a BAA | Jotform Gold **$99/mo** (annual) or $129 monthly, BAA included [21] | 6 h (est. hours) × $100 = **$600** |
| SMS ride confirmations (Twilio) | **$0.0083 per message** plus carrier fees [22] | 8 h (est. hours) × $100 = **$800** |
| Fare estimator (needs the owner's rate card) | None (drive-time API already exists) | 10 h (est. hours) × $100 = **$1,000** |
| Dispatch/CRM webhook | Depends on their dispatch software | 16 h (est. hours) × $100 = **$1,600** |
| **Upsell package total** | | **$4,200** build + vendor fees |

## 5. Bottom line (low end)
- **Build:** about **$13.8k** (was $12.8k before receipts and FAQ). This is the floor: below it, the build is being priced like a template site.
- **Monthly:** **$300**, or **$800** with local SEO.
- **Next upsell package:** **$4,200** build, plus about $7 per user per month for email, $99 a month for HIPAA forms and Twilio usage.
- **Weakest numbers:**
  - The voice-agent range ($499–10,000) spans template SaaS to custom build. This build is custom: bilingual, guardrailed, with tool calls and a test suite.
  - The "(est. hours)" lines rely on our own hour estimates.
  - Several sources are vendor blogs.

## 6. Sources (read 2026-12-16)
1. Clutch, Web Development Pricing Guide (Dec 2026): https://clutch.co/web-developers/pricing; averages also summarized at https://www.digitalapplied.com/blog/website-development-cost-2026-complete-pricing-data
2. theonrep, "What Small Businesses Actually Pay for Web Design": https://www.theonrep.com/blog/what-small-businesses-actually-pay-for-web-design/
3. Web Designer Academy, State of Web Designer Pricing 2026: https://webdesigneracademy.com/state-of-web-designer-pricing-2026/
4. ProjectCostEstimator, Freelance Web Developer Rates 2026: https://projectcostestimator.com/freelance-website-cost
5. Haus Advisors, Marketing Agency Hourly Rates 2026 (citing Clutch listings): https://www.hausadvisors.com/blog/marketing-agency-pricing
6. MedFlow Digital pricing: https://www.medflowdigital.com/pricing and https://www.medflowdigital.com/nemt
7. Fiverr NEMT website gig: https://www.fiverr.com/patconvenient55/create-mobile-medical-transportation-website
8. Arc4, Local SEO Pricing: https://arc4.com/resources/local-seo-pricing/
9. GTS Translation rates: https://www.gts-translation.com/translation-services-rates/
10. Terratra Translation Rate Index 2026: https://terratra.com/translation-rate-index/
11. Southeast Spanish rates: https://www.sespanish.com/rates/
12. r/webdev thread on multilingual site cost (anecdotal): https://www.reddit.com/r/webdev/comments/16mkwm/
13. TargetDial, AI Receptionist Pricing 2026 (13 plans): https://targetdial.co/blog/ai-receptionist-pricing
14. SuperDupr, AI Automation Agency Pricing 2026: https://superdupr.com/blog/ai-automation-pricing
15. Fiverr, AI video production cost 2026: https://www.fiverr.com/resources/guides/costs/ai-video-production-cost
16. Sovran, Video Ad Production Cost 2026: https://sovran.ai/benchmarks/video-ad-production-cost
17. GruffyGoat, Website Maintenance Cost 2026: https://gruffygoat.com/blog/website-maintenance-cost
18. Eight Hats, WordPress Care Plans 2026: https://eighthats.com/wordpress-care-plans-pricing-tiers/
19. UpBusinessCo, Local SEO Services Cost 2026 (cites WebFX survey): https://upbusinessco.com/blogs/local-seo-services-cost/
20. Google Workspace payment plans: https://knowledge.workspace.google.com/admin/billing/compare-flexible-and-annual-fixed-term-payment-plans
21. Jotform pricing: https://www.jotform.com/pricing/ (HIPAA/BAA on Gold, per https://webflow.com/blog/hipaa-compliant-form-builders)
22. Twilio Messaging pricing: https://www.twilio.com/en-us/pricing/messaging
