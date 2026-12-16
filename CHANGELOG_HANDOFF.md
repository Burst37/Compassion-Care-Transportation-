# CHANGELOG / HANDOFF — Remediation Plan Pass (2026-12-16)

Live site audited: https://www.compassioncaretransport.com (Firecrawl live fetch, `maxAge: 0`, plus Playwright at 375×812, 768×1024 and 1440×900).

> Note: the remediation plan assumes a Next.js app. The real site is a static build (`build.py` + `scripts/*.py` → `dist/`) with Vercel serverless functions in `dist/api/`. The plan's tasks were mapped onto that stack. Much of the plan had already been done in PRs #2 and #3, so the plan was likely written from an older crawl.
>
> The Firecrawl web search for "Compassion Care Transport" returns **compassion-care-medtrans.com**. That is a different business: a Lovable site, Florida 850 number, nationwide long-distance transport. It is not this client.

## Status against the plan

| Task | Status | Evidence / change |
|---|---|---|
| 1.1 Blank subpages after navigation | ✅ Already fixed (PR #2) | Playwright: 0 hidden headings or paragraphs above the fold on `/services/dialysis-transportation/` at all 3 viewports |
| 1.2 Production build | ✅ | Static output; `node --test` passes on all 4 test files (16 tests) |
| 1.3 Overlapping widgets | ✅ Already fixed (PR #2) | Pamela launcher overlaps no footer link at any of the 3 viewports; 0 JS errors |
| 2.1 Hero CTA contrast | ✅ Already fixed (PR #2) | — |
| 2.2 Footer spacing | ✅ Fixed earlier (PR #2/#3) | Footer is still `<a>` stacks, not `<ul>`; works visually; optional follow-up |
| 2.3 Webmail address | ⛔ **Blocked on owner** | `compassioncaretransport.com` has **no MX records**. Switching to `dispatch@…` now would bounce every email. Steps: create the mailboxes (Google Workspace or Microsoft 365), then set `RIDE_REQUEST_TO` and run a find/replace of `Compassioncaretransport@yahoo.com` (260 occurrences) |
| 2.4 Service card visuals | ✅ | 7 cards share one 16:9 webp pipeline with descriptive alt text. Footer already discloses "Illustrative AI-created service scenes" |
| 3.1 Fare estimator | ◐ Partial | `/api/drive-time/` returns miles and minutes (OSM/OSRM, no key). **No fare shown on purpose**: the owner rule is to never publish or invent prices. Add once the owner supplies a rate card |
| 3.2 Booking intake | ✅ **Improved** | `/api/ride-request/` already had validation, honeypot, rate limit and Resend. **Added `CCT-XXXXXX` reference ID**, returned to the visitor and put in the email subject. Test added |
| 3.3 Facility referral portal | ✅ Exists | `/for-facilities/` (EN + ES) with facility and role fields and a recurring-schedule option |
| 3.4 Spanish parity | ✅ Exists | `/es/` mirrors every page: 7 services, 45 cities, facilities, privacy, accessibility |
| 4.1 HIPAA / PHI hygiene | ✅ **Improved** | No ad pixels or session recorders on any page. Form is POST/JSON, not query strings. **Added a privacy-notice link next to all 90 submit buttons (EN + ES)**. Remaining: Resend is not a HIPAA BAA vendor, so if PHI volume grows, move intake to a BAA-covered provider |
| 4.2 Local SEO / schema | ✅ **Improved** | Unique title, description, canonical and hreflang on every page; sitemap, video sitemap and robots return 200. **Schema `@type` changed from `Organization`/`LocalBusiness` to `["MedicalBusiness","LocalBusiness"]`** across 104 pages and the generators. **`/services` (was 404) now redirects to `/#services`** |
| 4.3 Final pass | ✅ | This file |

## Files changed this pass
- `dist/api/ride-request.js`: reference ID
- `dist/app.js`: shows the reference to the visitor (EN/ES)
- `tests/ride-request.test.cjs`: asserts the reference format and that it appears in the subject
- `dist/**/*.html` (104 files): privacy link at submit, MedicalBusiness schema
- `build.py`, `scripts/pages.py`: same schema type, so a rebuild doesn't revert it
- `dist/vercel.json`: `/services` redirect
- `.env.example`: env contract

## Environment variables
`GEMINI_API_KEY`, `RESEND_API_KEY`, `RIDE_REQUEST_TO`, `RIDE_REQUEST_FROM`. See `.env.example`.

## Pass 2: ride receipts and content gaps

**Ride receipts (client + owner).** The branded receipt template (`dist/server/email-templates.cjs`, `rideReceived`) already existed but nothing called it. Now:
- Every request form (90 EN/ES pages) has an optional "Email for your receipt" field.
- `dist/api/ride-request.js` sends the owner the branded receipt with an **Office copy** block on top (phone, access needs, facility), plus the plain-text record; reply-to is the rider.
- If the rider gave an email, they get the same branded receipt (reference number, tracker, trip details, call button). Reply-to is the business inbox. Access needs are left off the rider copy. A failed receipt never fails the request.
- The form's success line says when a receipt went out. Privacy notice (EN/ES) now mentions the email field.
- Tests: `tests/ride-request.test.cjs` covers both payloads, a bad email, and a receipt failure.

**Content gaps (SEO/AEO).** Competitor NEMT pages answer cost, insurance, booking notice, vehicles, power chairs and companions; this site didn't. Added:
- `/faq/` and `/es/faq/`: 13 questions each with FAQPage JSON-LD, generated by `scripts/faq.py`. Answers use only owner-confirmed facts (from the Pamela prompt): no prices, hours or plan-specific coverage promises. Includes the Texas Medicaid Medical Transportation Program line (877-633-8747) from Texas HHS.
- "Questions" / "Preguntas" link in the footer/nav of 107 pages, a link under the home-page questions, and both pages in `sitemap.xml`.
- `/llms.txt`: business summary, confirmed facts and page index for AI answer engines.

## Not done / needs the owner
0. **Rider receipts need a verified sending domain.** With the default `onboarding@resend.dev` sender, Resend only delivers to the Resend account owner. Verify compassioncaretransport.com in Resend (DNS records only, no mailbox), then set `RIDE_REQUEST_FROM`. Until then the owner copy still works and riders just don't get one.
1. Business email on the domain (MX + mailboxes), then swap the addresses.
2. A rate card, before any fare is shown.
3. A BAA-covered intake/email provider if the business takes Medicaid/broker trips with PHI.
4. Deploy: this branch is not deployed. Merge, then deploy `dist/` (see HANDOFF.md: don't use the dashboard Redeploy).
