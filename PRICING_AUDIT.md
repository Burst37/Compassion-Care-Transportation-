# Pricing Audit — compassioncaretransport.com (December 2026)

What the site includes today, and what a US agency would reasonably charge to build it. These are market estimates for small-business web work in 2026, not quotes. Tiers:
**Freelancer** (solo developer), **Small agency** (2–10 people, the typical local-business buyer), **Mid-market agency** (process, PM, QA, account management).

## 1. Feature inventory (verified live)

| # | Feature | What's there |
|---|---|---|
| 1 | Custom design and brand system | Custom type (Melodrama), tokens, logo treatment, hero with video, editorial layout |
| 2 | Core pages | Home, 7 service guides, facilities, privacy, accessibility, service-area hub |
| 3 | Programmatic local SEO | 45 DFW city pages, unique metadata, canonical, breadcrumbs |
| 4 | Full Spanish site | `/es/` mirror of all ~54 pages, hreflang pairs, translated forms and assistant |
| 5 | Structured data and indexing | MedicalBusiness/LocalBusiness, Service, FAQPage, VideoObject, BreadcrumbList JSON-LD; sitemap and video sitemap; robots |
| 6 | AI video content | 7 service films (10 s each) plus a 15 s company explainer, with posters |
| 7 | AI voice receptionist ("Pamela") | Real-time voice on Gemini Live, custom prompt with guardrails (no prices, no insurance claims, 911 routing), knowledge base, tools (drive time, ride-request prep), EN/ES |
| 8 | Ride request intake | Validated serverless endpoint, Resend email, honeypot, rate limit, mailto fallback, CCT reference ID |
| 9 | Facility referral workflow | B2B form with facility and role fields, recurring schedules |
| 10 | Drive-time lookup API | Miles, minutes and main roads between two DFW addresses (no paid key) |
| 11 | Motion layer | GSAP ScrollTrigger reveals, Lenis smooth scroll, reduced-motion fallback |
| 12 | Accessibility and privacy | Skip link, ARIA dialog, WCAG-minded contrast, accessibility statement, PHI-safe form copy, no ad trackers |
| 13 | QA and deploy | Node test suite (16 tests), Vercel hosting, custom domain, security headers |

Total: 108 HTML pages and 10 video files.

## 2. Build price by feature

| Feature | Freelancer | Small agency | Mid-market |
|---|---|---|---|
| Design and brand system, home page | $1,500–3,000 | $3,000–6,000 | $6,000–12,000 |
| Core pages (7 services, facilities, legal) | $700–1,500 | $1,500–3,000 | $3,000–5,000 |
| 45 programmatic city pages | $900–2,000 | $2,000–4,500 | $4,500–9,000 |
| Full Spanish localization (~54 pages) | $1,000–2,000 | $2,000–4,000 | $4,000–7,000 |
| Schema, sitemaps, technical SEO | $300–700 | $700–1,500 | $1,500–3,000 |
| AI video set (8 clips) | $800–1,500 | $1,500–3,500 | $3,500–7,000 |
| AI voice receptionist (bilingual, guardrailed, tested) | $2,500–5,000 | $5,000–10,000 | $10,000–20,000 |
| Ride intake endpoint and email | $400–900 | $900–2,000 | $2,000–3,500 |
| Facility referral workflow | $300–700 | $700–1,500 | $1,500–3,000 |
| Drive-time API | $200–500 | $500–1,000 | $1,000–2,000 |
| Motion layer (GSAP/Lenis) | $500–1,200 | $1,200–3,000 | $3,000–5,000 |
| Accessibility, privacy, PHI hygiene | $300–700 | $700–1,500 | $1,500–3,500 |
| QA, tests, deploy, domain | $300–700 | $700–1,500 | $1,500–3,000 |
| **Total, as built** | **$9,700–20,400** | **$20,400–43,000** | **$43,000–83,000** |

### Realistic quote

Agencies don't add up line items at full price; they bundle. For what is live today:

- **Freelancer: $8,000–14,000**
- **Small agency: $15,000–25,000** ← the most realistic figure for this client
- **Mid-market agency: $35,000–60,000**

The plan's "$6,500–12,000 production-ready" tier is **freelancer pricing for a brochure site**. This build is past that because of the bilingual voice agent, the 90 local and Spanish pages, and the video set.

## 3. Recurring fees agencies charge

| Item | Typical monthly |
|---|---|
| Hosting, care plan, small edits | $150–400 |
| Voice agent management (prompt tuning, test suite reruns; model usage billed through) | $200–600 + usage |
| Local SEO / GBP management (reviews, posts, citations) | $500–1,500 |
| Content (2–4 blog/landing pages per month, EN + ES) | $600–2,000 |

## 4. Upsells still missing (price if added)

| Add-on | Small-agency price |
|---|---|
| Business email on the domain plus DNS (SPF/DKIM/DMARC), and the address swap | $300–600 setup + ~$7/user/month |
| Fare estimator with the owner's rate card (UI plus pricing module) | $1,200–2,500 |
| Dispatch/CRM integration (webhook into the dispatch system, SMS confirmations via Twilio) | $2,500–6,000 |
| BAA-covered intake (HIPAA-eligible forms and email, audit logging) | $1,500–4,000 + vendor fees |
| Call tracking and analytics dashboard | $500–1,200 |
| Online scheduling / recurring dialysis calendar | $2,000–5,000 |
| Downloadable facility capability PDF | $300–800 |

## 5. Bottom line
- **Sell today's site at $15k–25k** (small-agency rate), plus a **$350–900/month** care and voice plan.
- **Next upsell package (~$6k–12k):** business email, fare estimator, dispatch/SMS integration and BAA intake. Together these make it an operations tool, not just a marketing site.
