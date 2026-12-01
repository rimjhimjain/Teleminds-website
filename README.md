# Teleminds website (2026 redesign)

Static site. No framework, no npm. Needs Python 3.

    python3 build.py                                  # builds dist/
    python3 -m http.server 8080 --directory dist      # preview at http://localhost:8080

Upload `dist/` to any static host (Netlify, Vercel, Cloudflare Pages, cPanel).

## Editing content

| What | Where |
|---|---|
| Offices, phones, addresses, Naukri link, form endpoint | `src/data/site.json` |
| Job openings (each links to its Naukri listing) | `src/data/jobs.json` |
| Blog posts | `src/blog/<slug>.json` |
| Page copy and layout | `build.py` |
| Colours, type, spacing | `assets/css/styles.css` (tokens at the top) |

Rebuild after every edit.

## Before launch

Copy comes from the corporate content pack (30 Nov 2026) and must not be reworded. These items are left out until confirmed:

- Proposal turnaround (five business days) and enquiry response time (one business day)
- Melbourne group paragraph on About
- Night-shift transport on Careers
- Shaila Tower phone and full address, and whether the Delhi number moves to Ganesh Nagar
- Privacy Policy and Terms of Use pages, then their footer links and the consent sentence
- ISO certificate image, alt text, and the list of open items
- `jobsUrl` in `site.json` (jobs.telemindsinfotech.com does not resolve yet; buttons use Naukri)
- Proof that every control on `/technology-security/` is live at all three centres

URLs match the old WordPress site (`/services/`, `/contact-us/`, `/blog/<slug>/`) so existing search rankings carry over. `/technology-security/`, `/quality/`, `/about/`, `/careers/` and `/brand/` (brand guide, noindex) are new. `/contact/` redirects to `/contact-us/`.

Logo: the original Teleminds Infotech logo, unchanged (`assets/img/logo.png`).
3D icons: Microsoft Fluent 3D emoji, MIT licence.
Photos: Pexels (free licence) in `assets/photos/`. Swap in real Teleminds office photos when you have them, keeping the same file names. `illus-*.jpg` are AI-generated and labelled illustrative on the page; remove the labels only when real photos replace them.
Reference-site analysis (REA captures) is in `../tools/rea-out/`.
