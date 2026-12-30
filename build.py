"""Static build for the Teleminds website.

    python3 build.py          # writes dist/
    python3 -m http.server 8080 --directory dist

Content lives in src/data/*.json (site details, offices, jobs) and src/blog/*.json.
Page markup is in this file so every page shares one header, footer and head.
"""
from __future__ import annotations

import re
import html
import math
import hashlib
import json
import os
import shutil
from datetime import date
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).parent
SRC = ROOT / "src"
DIST = ROOT / "dist"

SITE = json.loads((SRC / "data/site.json").read_text())
JOBS = json.loads((SRC / "data/jobs.json").read_text())["jobs"]
POSTS = [json.loads(p.read_text()) for p in sorted((SRC / "blog").glob("*.json"))]
OFFICES = {o["id"]: o for o in SITE["offices"]}
YEAR = date.today().year
SITE["domain"] = os.environ.get("PUBLIC_SITE_URL", "https://www2.telemindsinfotech.com").rstrip("/")
STAGING = SITE["domain"] != "https://www.telemindsinfotech.com" or os.environ.get("SITE_LAUNCH_READY") != "1"

e = html.escape

# Heritage Blue identity: vector wordmark with the registered ™, and the six-dot symbol.
def ver(path: str) -> str:
    """Asset URL with a content hash, so browsers fetch the file again when it changes."""
    return f"/{path}?v={hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:8]}"


LOGO = f'<img src="{ver("assets/brand/logo.svg")}" alt="{e(SITE["legalName"])}" width="140" height="68">'
LOGO_REVERSED = f'<img src="{ver("assets/brand/logo-reversed.svg")}" alt="{e(SITE["legalName"])}" width="140" height="68">'
DOTS = '<span class="dots" aria-hidden="true"><i></i><i></i><i></i></span>'
LIVE_DOTS = '<span class="dots live" aria-hidden="true"><i></i><i></i><i></i></span>'


def icon(name: str, tint: str = "blue", size: str = "", alt: str = "") -> str:
    from enterprise_content import line_icon
    return line_icon(name, size)


def glyph(name: str) -> str:
    """The bare line drawing, without the round well."""
    return re.search(r"<svg.*</svg>", icon(name), re.S)[0]


def img3d(name: str) -> str:
    from enterprise_content import line_icon
    return line_icon(name)


def maps_url(q: str) -> str:
    return f"https://www.google.com/maps/search/?api=1&query={quote(q)}"


def tel(phone: str) -> str:
    # "Ext 2002" dials as a pause then the extension: tel:+913340022418,2002
    return "tel:" + re.sub(r"\s*ext\.?\s*", ",", phone, flags=re.I).replace(" ", "")


NAV = [("Services", "/services/"), ("Industries", "/industries/"), ("About", "/about/"), ("Careers", "/careers/"), ("Contact", "/contact/")]


def layout(path: str, title: str, description: str, body: str, *, noindex: bool = False, jsonld: str = "", preload: str = "") -> str:
    pdf = "/assets/teleminds-capability-statement.pdf"
    body = body.replace(pdf + '"', ver(pdf[1:]) + '"')
    visual = {"/services/": "services", "/about/": "about", "/industries/": "industries", "/contact/": "contact"}.get(path)
    if visual:
        body = body.replace('reference-page-hero ', 'reference-page-hero enterprise-hero ' + visual + '-hero ', 1)
    url = SITE["domain"] + path
    nav_items = []
    for label, href in NAV:
        current = ' aria-current="page"' if path == href else ''
        nav_items.append(f'<li><a href="{href}"{current}>{label}</a></li>')
    nav = "".join(nav_items)
    full_title = title if "Teleminds" in title or " | " in title else f"{title} | {SITE['legalName']}"
    def foot_office(o: dict) -> str:
        """Office name over its number, with any extension set apart so it never wraps alone."""
        num, _, ext = o.get("phone", "").partition(" Ext ")
        ext = f' <span class="foot-ext">Ext {e(ext)}</span>' if ext else ""
        call = f'<a class="foot-tel" href="{tel(o["phone"])}">{e(num)}{ext}</a>' if num else ""
        return f'<li><span class="foot-office">{e(o["name"])}</span>{call}</li>'
    offices_foot = "".join(foot_office(o) for o in SITE["offices"])
    services_foot = "".join(f'<li><a href="/services/#{s_["id"]}">{e(s_["card"])}</a></li>' for s_ in SERVICES if s_["id"] != "ai-coaching")
    return f"""<!doctype html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{url}">
{'<meta name="robots" content="noindex">' if noindex or STAGING else ''}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(SITE['legalName'])}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<meta name="theme-color" content="#0d2a42">
<link rel="icon" href="{ver("assets/brand/favicon.svg")}" type="image/svg+xml">
<link rel="icon" href="{ver("assets/brand/favicon.ico")}" sizes="48x48">
<link rel="apple-touch-icon" href="{ver("assets/brand/apple-touch-icon.png")}">
<link rel="preload" href="/assets/fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin>
{preload}
<link rel="stylesheet" href="/assets/css/styles.css?v={hashlib.sha256((ROOT / "assets/css/styles.css").read_bytes()).hexdigest()[:8]}">
{jsonld}
<link rel="stylesheet" href="/assets/css/enterprise.css?v={hashlib.sha256((ROOT / "assets/css/enterprise.css").read_bytes()).hexdigest()[:8]}">
</head>
<body>
<div class="progress" aria-hidden="true"></div>
<a class="skip" href="#main">Skip to content</a>
<div class="utility"><div class="wrap"><a href="/about/#trust">ISO 9001:2015 Certified</a></div></div>
<header class="site-header">
  <nav class="wrap nav" aria-label="Main">
    <a class="brand" href="/" aria-label="{e(SITE['legalName'])} home">{LOGO}</a>
    <button class="nav-toggle" aria-label="Menu" aria-expanded="false" aria-controls="nav-links"><span></span><span></span><span></span></button>
    <ul class="nav-links" id="nav-links">{nav}<li><a class="btn btn-primary" href="/contact/?enquiry=alliance">Partner With Us</a></li></ul>
  </nav>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="foot">
      <div>
        <a class="brand" href="/">{LOGO}</a>
        <p>{e(SITE['footerBlurb'])}</p>
      </div>
      <div><h4>{icon("layers", size="inline-icon")}Services</h4><ul>{services_foot}</ul></div>
      <div><h4>{icon("office", size="inline-icon")}Company</h4><ul>
        <li><a href="/about/">About</a></li>
        <li><a href="/about/#trust">Trust and Security</a></li>
        <li><a href="/careers/">Careers</a></li>
        <li><a href="/contact/?enquiry=alliance">Partner program</a></li><li><a href="{ver("assets/teleminds-capability-statement.pdf")}">Download Capability Statement</a></li>
      </ul></div>
      <div><h4>{icon("pin", size="inline-icon")}Contact</h4><ul class="foot-offices">{offices_foot}</ul></div>
    </div>
    <div class="legal"><p class="legal-line">&copy; {YEAR} {e(SITE['legalName'])} Private Limited. TELEMINDS&reg; is a registered trademark. ISO 9001:2015 certified.</p><nav class="legal-links" aria-label="Legal"><a href="/privacy/">Privacy Policy</a><a href="/terms/">Terms of Use</a><a href="/disclaimer/">Disclaimer</a></nav></div>
  </div>
</footer>
<script src="/assets/js/main.js?v={hashlib.sha256((ROOT / "assets/js/main.js").read_bytes()).hexdigest()[:8]}" defer></script>
<script src="/assets/js/enterprise.js?v={hashlib.sha256((ROOT / "assets/js/enterprise.js").read_bytes()).hexdigest()[:8]}" defer></script>
</body>
</html>
"""


def office_cards() -> str:
    out = []
    for i, o in enumerate(SITE["offices"]):
        tint = ["blue", "mint", "peach"][i % 3]
        out.append(f"""<article class="office reveal" style="--i:{i}">
  <img class="landmark" src="{ver(f"assets/illustrations/landmark-{i}.svg")}" alt="" width="320" height="140"><p class="local-time">Local time: <time data-ist>IST (UTC+5:30)</time></p>
  <h3>{e(o['name'])}</h3>
  <address>{'<br>'.join(e(l) for l in o['lines'])}</address>
  <div class="row">
    {f'<a class="btn btn-ghost" href="{tel(o["phone"])}">{icon("phone", size="inline-icon")}{e(o["phone"])}</a>' if o.get("phone") else ""}
    <a class="btn btn-ghost" href="{maps_url(o['maps'])}" target="_blank" rel="noopener">{icon("pin", size="inline-icon")}Get Directions</a>
  </div>
</article>""")
    return "\n".join(out)


# ---------------------------------------------------------------- copy helpers
# Copy below comes from "Teleminds Infotech - Corporate Website Content" (30 Nov 2026).
# Lay it out, do not rewrite it. Items marked [CONFIRM] there are left out until confirmed (see README).
CONTACT = "/contact/?enquiry=partner"


def em(text: str) -> str:
    """Escape text, turning *word* into the headline's one emphasised word."""
    parts = e(text, quote=False).split("*")
    return "".join(f"<em>{p}</em>" if i % 2 else p for i, p in enumerate(parts))


def rotate(hero: str, words: list[str], lead: str = "<br>") -> str:
    """Cycle the headline's emphasised first word through words (main.js). It starts a new line unless lead says otherwise."""
    spans = "".join(f'<span aria-hidden="true">{e(w)}</span>' for w in words)
    return hero.replace(f" <em>{e(words[0])}</em>", f'{lead}<em class="rot" aria-label="{e(words[0])}">{spans}</em>', 1)


def btn(label: str, href: str, cls: str = "btn-primary") -> str:
    if "Security Overview" in label:
        href = "/contact/?enquiry=trust"
    ext = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
    return f'<a class="btn {cls}" href="{e(href)}"{ext}>{e(label)}</a>'


def dots_list(items: list[str], cls: str = "ticks") -> str:
    return f'<ul class="{cls}">' + "".join(f"<li>{e(x, quote=False)}</li>" for x in items) + "</ul>"


def page_hero(headline: str, sub: str, buttons: str = "", photo: str = "services-photo") -> str:
    row = f'<div class="cr-btn-row">{buttons}</div>' if buttons else ""
    return f"""<section class="reference-page-hero {photo}"><div class="wrap"><div>
  <h1>{em(headline)}</h1><p class="lede">{e(sub, quote=False)}</p>{row}
</div></div></section>"""


def intro(headline: str, text: str) -> str:
    return f'<section class="statement"><div class="wrap"><h2>{em(headline)}</h2><p>{e(text, quote=False)}</p></div></section>'


def steps(headline: str, items: list[tuple[str, str, str, str]], anchor: str = "") -> str:
    track = '<span class="line" aria-hidden="true"></span>' + "".join(
        f'<div class="step" style="--i:{i}">{icon(n, t)}<h3><b>{i + 1}</b>{e(h)}</h3><p>{e(p, quote=False)}</p></div>'
        for i, (n, t, h, p) in enumerate(items)
    )
    return f"""<section class="process"{f' id="{anchor}"' if anchor else ''}><div class="wrap">
  <div class="section-head reveal"><h2>{em(headline)}</h2></div><div class="track">{track}</div>
</div></section>"""


def stat_bar(items: list[tuple], caption: str = "") -> str:
    cells = "".join(f'<div>{icon(ic[0]) if ic else ""}<dt>{e(l)}</dt><dd>{e(f)}</dd></div>' for f, l, *ic in items)
    cap = f'<p class="trust-cap">{e(caption)}</p>' if caption else ""
    return f'<div class="trust"><div class="wrap"><dl class="n{len(items)}">{cells}</dl>{cap}</div></div>'


def trust_bar() -> str:
    return stat_bar([
        ("15+", "Years of outsourcing excellence", "trophy"),
        ("5 yrs", "Average client partnership", "handshake"),
        ("97%", "Quality score across programs", "chart"),
        ("2 wks", "From signed brief to live team", "rocket"),
    ])


def discretion() -> str:
    return """<section class="discretion"><div class="wrap"><div class="discretion-box">
  <h2>Discretion is part of the service.</h2>
  <p>Many of the brands we represent prefer to keep their partnership private. We honour that — and let five-year average partnerships speak for us instead. References are available to qualified prospects under NDA.</p>
</div></div></section>"""


def workplace(headline: str, sub: str, photos: list[tuple[str, str]], cls: str = "") -> str:
    tiles = "".join(f'<figure class="work-tile"><img src="{ver(f"assets/photos/{n}.jpg")}" alt="{e(a)}" loading="lazy"></figure>' for n, a in photos)
    return f'''<section class="workplace" id="workplace"><div class="wrap"><div class="section-head"><h2>{em(headline)}</h2><p>{e(sub, quote=False)}</p></div><div class="work-grid {cls}">{tiles}</div></div></section>'''


def cta(headline: str, buttons: str, text: str = "", small: str = "", *, light: bool = False) -> str:
    return f"""<section class="closing bleed{' closing-light' if light else ''}"><div class="wrap"><div class="closing-inner">
  <div><h2>{em(headline)}</h2>{f'<p>{e(text, quote=False)}</p>' if text else ''}</div>
  <div class="cta-side"><div class="cta-btns">{buttons}</div>{f'<small>{e(small)}</small>' if small else ''}</div>
</div></div></section>"""


SERVICES = [
    {
        "id": "customer-acquisition", "icon": "target", "tint": "peach",
        "card": "Customer Acquisition", "short": "Outbound sales, lead generation and appointment setting built to convert.",
        "title": "Customer Acquisition and Revenue Growth",
        "promise": "Tell us who your buyer is. We'll find them, qualify them and book the meeting.",
        "body": "Our sales and business development teams run multichannel acquisition programs that fill your pipeline and close revenue. Every campaign is scripted to your offer, compliance-checked before launch and tracked against conversion and cost-per-acquisition targets.",
        "caps": ["Outbound telesales", "B2B and B2C lead generation", "Lead qualification", "Appointment setting", "Upsell and cross-sell", "Win-back and retention", "Surveys and market research", "Event and webinar registration"],
        "measure": ["Conversion rate", "Cost per acquisition", "Appointments held", "Revenue per hour"],
    },
    {
        "id": "customer-experience", "icon": "headset", "tint": "blue",
        "card": "Customer Experience", "short": "Omnichannel support that protects your brand and builds loyalty.",
        "title": "Customer Experience and Support",
        "promise": "Every conversation your customers have with you — handled as if it were your own team.",
        "body": "We deliver inbound voice, email, live chat and social support as a seamless extension of your brand. Agents are trained on your products and tone of voice, supported by knowledge bases and calibrated QA, and empowered to resolve at first contact.",
        "caps": ["Inbound voice", "Email and ticketing", "Live chat and messaging", "Technical helpdesk", "Complaints and escalations", "Onboarding and welcome calls", "After-hours cover"],
        "measure": ["First-contact resolution", "CSAT and NPS", "Average handle time", "Service level"],
    },
    {
        "id": "back-office", "icon": "clipboard", "tint": "mint",
        "card": "Back Office Operations", "short": "Accurate, high-volume processing measured against SLA.",
        "title": "Back Office and Back-of-House Operations",
        "promise": "Accurate, scalable processing that frees your people to focus on growth.",
        "body": "We take on the high-volume work that keeps a business running. Documented SOPs, maker-checker controls and daily SLA reporting keep accuracy high as volumes scale.",
        "caps": ["Data entry and enrichment", "Order and application processing", "Sales verification and welcome checks", "Claims and account administration", "Reconciliation", "Document management", "Quality assurance auditing"],
        "measure": ["Accuracy", "Turnaround time", "Backlog", "Cost per transaction"],
    },
    {
        "id": "recruitment", "icon": "briefcase", "tint": "butter",
        "card": "Recruitment and Talent", "short": "Curated teams, hired and trained for your floor.",
        "title": "Recruitment and Talent Solutions",
        "promise": "Curated, not just hired.",
        "body": "Our in-house talent acquisition team sources, screens and onboards people matched to each campaign's skills and culture. Engage us for a dedicated team build, recruitment process outsourcing or staff augmentation — with a bench ready to scale.",
        "caps": ["Campaign-specific hiring", "Assessment and screening", "Induction and product training", "Recruitment process outsourcing", "Succession planning"],
        "measure": ["Time to hire", "Speed to proficiency", "Retention"],
    },
    {
        "id": "dedicated-teams", "icon": "team", "tint": "blue",
        "card": "Dedicated Teams", "short": "Your team, our floor — a fully managed offshore extension.",
        "title": "Dedicated Outsourced Teams",
        "promise": "Your team. Our floor. Full transparency.",
        "body": "For long-term offshore capability, we provide dedicated teams under a managed-services or build-operate model. You set the direction; we handle recruitment, facilities, technology, HR, payroll, compliance and day-to-day management.",
        "caps": ["Dedicated seats and supervisors", "Client-branded workspaces", "Shared governance and reporting", "Scalable seat plans"],
        "measure": ["Agreed KPIs, SLAs and quarterly business outcomes"],
    },
    {
        "id": "technology", "icon": "laptop", "tint": "mint",
        "card": "Technology and Development", "short": "Integrations, automation and applications built by people who know the floor.",
        "title": "Technology and Application Development",
        "promise": "Tools built by people who understand the floor.",
        "body": "Backed by our group technology team, we design and build the systems that make operations faster and smarter — from CRM integrations to custom dashboards and cloud telephony.",
        "caps": ["CRM and API integrations", "Workflow automation", "Real-time reporting dashboards", "Cloud dialler and telephony solutions", "Custom web applications"],
        "measure": ["Delivery on scope, time and uptime"],
    },
    {
        "id": "ai-coaching", "icon": "sparkles", "tint": "butter",
        "card": "AI-Assisted Coaching", "short": "Every call analysed. Every agent improving.",
        "title": "AI-Assisted Coaching and Training",
        "promise": "Every call analysed. Every agent improving.",
        "body": "AI-driven speech analytics, automated quality scoring and lifelike roleplay simulations help every agent improve on every call. Supervisors get targeted coaching cues, new hires reach proficiency sooner, and quality stays consistent across the whole team.",
        "caps": ["Speech and sentiment analytics", "Automated QA scoring", "AI roleplay practice", "Personalised coaching plans", "Compliance keyword monitoring"],
        "measure": ["Quality score", "Speed to proficiency", "Compliance adherence"],
    },
]

PILLARS = [
    ("network", "blue", "Network security and segmentation", "Every program on its own network. Nothing crosses the line.", [
        "Dedicated, segmented networks per client program and department",
        "High-availability next-generation firewall clusters at every site",
        "High-availability routing and firewalls — no single point of failure at the network edge",
        "Default-deny policies; only approved applications and destinations reachable",
        "Continuous traffic monitoring and intrusion alerting"]),
    ("lock", "mint", "Encryption everywhere", "Encrypted in transit. Encrypted at rest.", [
        "TLS-encrypted access to every client system and platform",
        "Secure SIP and encrypted media options for voice traffic",
        "Encrypted VPN for all remote and administrative access",
        "Encrypted site-to-site tunnels linking our India centres and Australian operations",
        "Encrypted storage for call recordings, backups and data at rest"]),
    ("globe", "peach", "Cross-border data control", "Your data stays where you say it stays.", [
        "Client data remains on client-approved platforms and hosting regions, including Australian-hosted environments",
        "Agents work inside client systems — customer records are not copied to local machines",
        "USB, removable media and unauthorised printing disabled on production endpoints",
        "Data flows mapped and documented for each program to support Australian Privacy Principles obligations",
        "Data processing terms and NDAs aligned to each client's regulatory requirements"]),
    ("filelock", "butter", "Secure information handling", "Clean desks. Locked endpoints. Logged access.", [
        "Role-based, least-privilege access, reviewed regularly and revoked on exit",
        "Privileged access management for all administrative activity, with session recording",
        "Mobile phones and personal devices restricted on production floors",
        "Clean-desk and clear-screen policies, enforced and audited",
        "Background checks, confidentiality agreements and security awareness training for every employee"]),
    ("refresh", "blue", "Resilience and failover", "Built so a bad day stays invisible to your customers.", [
        "Redundant enterprise-grade internet links from multiple carriers at every centre, with automatic failover",
        "Cloud-based contact-centre platform, so agents and campaigns move between sites without re-engineering",
        "Three centres across two cities for geographic redundancy and business continuity",
        "Uninterruptible power and generator back-up",
        "Documented and tested business continuity and disaster recovery plans"]),
    ("pulse", "mint", "Monitoring, logging and audit", "If it happens on our network, we know about it.", [
        "Centralised logging of system, access and network events",
        "24/7 infrastructure monitoring with automated alerting",
        "Biometric or card-controlled entry and CCTV coverage across production areas",
        "Full call recording and secure, searchable retrieval for QA and compliance",
        "Regular internal audits under our ISO 9001:2015 management system"]),
]

STACK = [
    "Cloud contact-centre and dialler platform with omnichannel routing",
    "WebRTC softphones — no hardware dependency, rapid seat moves",
    "CRM integration with client platforms via secure APIs",
    "Real-time dashboards and scheduled performance reporting",
    "AI speech analytics, automated QA and roleplay-based coaching",
    "Virtualised server infrastructure for rapid, resilient deployment",
    "Workflow automation to remove manual, error-prone steps",
]


# ---------------------------------------------------------------- pages
def home() -> str:
    cards = "".join(f"""<li><a class="svc-row" href="/services/#{s_['id']}">
  <div class="svc-head">{icon(s_['icon'], s_['tint'])}<h3>{e(s_['card'])}</h3></div><p>{e(s_['short'], quote=False)}</p>
</a></li>""" for s_ in SERVICES)
    # The changing word ends the headline, so shorter words leave no gap.
    headline = rotate(f'<h1>{em("Customer engagement, engineered for *scale.*")}</h1>', ["scale.", "growth.", "success.", "results."], " ").replace("engagement, ", "engagement,<br>")
    body = f"""
<section class="hero reference-hero">
  <video id="hero-film" class="hero-video" autoplay muted loop playsinline preload="metadata" poster="/assets/video/teleminds-office-film-poster.jpg?v=dd1a279a" aria-hidden="true" data-ambient-video>
    <source src="/assets/video/teleminds-office-film.mp4?v=d0a81630" type="video/mp4">
  </video>
  <div class="hero-shade" aria-hidden="true"></div>
  <div class="wrap">
    {headline}
    <p class="lede">For more than 15 years, Teleminds Infotech has run customer acquisition, customer service and back-office operations for Australian and international brands — with curated teams, secure infrastructure and AI-assisted performance.</p>
    <div class="ctas">{btn("Partner With Us", "/contact/?enquiry=alliance", "hero-primary")}{btn("Explore Our Services", "/services/", "hero-contact")}</div>
  </div>
</section>
{trust_bar()}
{intro("We don't just fill seats. We run *outcomes*.", "Outsourcing works when your partner shares your targets, not just your timesheets. Every Teleminds program is built around the numbers you care about — conversion, resolution, accuracy and cost-to-serve — and reported against them, every week.")}
<section id="services"><div class="wrap">
  <div class="section-head reveal"><h2>{em("Seven capabilities. *One* accountable partner.")}</h2></div>
  <ul class="svc-index seven">{cards}</ul>
  <p class="after-link"><a href="/services/">Explore Our Services <span class="arrow" aria-hidden="true">→</span></a></p>
</div></section>
<section class="split"><div class="wrap split-grid">
  <div><h2>{em("Offshore delivery. *Australian* standards.")}</h2>
    <p>We have partnered with Australian businesses for years, so our teams work your hours, understand your customers and follow your compliance rules — from Do Not Call obligations to privacy principles. You get the cost advantage of India with the service quality your customers expect at home.</p>
    {dots_list(["Shifts aligned to AEST/AEDT", "Accent, culture and product training", "Compliance-led scripting and QA", "Australian-hours escalation"])}</div>
  <figure class="illus"><img src="{ver("assets/photos/illus-floor-neutral.jpg")}" alt="Illustrative image of a team at work in an open-plan office" width="1056" height="792" loading="lazy"></figure>
</div></section>
{steps("From first call to a team on the floor in *two weeks*.", [
    ("search", "blue", "Discover", "We map your goals, customer journeys, KPIs and compliance obligations."),
    ("team", "mint", "Build", "We recruit, curate and train a dedicated team on your products, systems and voice."),
    ("rocket", "peach", "Launch", "Go live in as little as two weeks, with hypercare, QA calibration and daily reporting."),
    ("growth", "butter", "Optimise", "AI-assisted coaching, analytics and quarterly business reviews lift performance every month.")])}
<section class="split"><div class="wrap split-grid flip">
  <div><h2>{em("Your data, *locked down*.")}</h2>
    <p>Segmented networks, encrypted connections, controlled floors and multi-site failover. Our infrastructure is designed by a group ICT team that also builds enterprise telephony and AI platforms.</p>
    <p class="after-link"><a href="/about/#trust">See Our Security <span class="arrow" aria-hidden="true">→</span></a></p></div>
  <figure><img src="/assets/careers/office-open.jpg" alt="Open-plan office floor with rows of desks" loading="lazy"></figure>
</div></section>
{discretion()}
<section class="industry-intro"><div class="wrap">
  <div class="reqs-copy"><h2>{em("Your industry. *Your requirements.*")}</h2><p>Talk to us about your customer expectations and program goals.</p></div>
  <a class="reqs-tile" href="/industries/"><span class="reqs-pic"><img src="{ver("assets/careers/meeting.jpg")}" alt="" loading="lazy"></span><span class="reqs-label">Explore Industries <span class="reqs-go" aria-hidden="true">→</span></span></a>
  <a class="reqs-tile reqs-doc" href="/assets/teleminds-capability-statement.pdf"><span class="reqs-pic"><img src="{ver("assets/img/capability-cover.jpg")}" alt="" loading="lazy"></span><span class="reqs-label">Download Capability Statement <span class="reqs-go" aria-hidden="true">↓</span></span></a>
</div></section>
{cta("Ready to scale with a partner who has done it for *15+ years*?", btn("Partner With Us", "/contact/?enquiry=alliance"), "Tell us what you need to achieve. We'll design the team, the technology and the reporting around it.", "No obligation. A clear proposal, fast.")}
"""
    org = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": SITE["legalName"],
        "url": SITE["domain"],
        "logo": SITE["domain"] + "/assets/brand/logo.svg",
        "description": SITE["description"],
        "location": [
            {"@type": "Place", "name": f"{SITE['legalName']}, {o['name']}", **({"telephone": o["phone"]} if o.get("phone") else {}),
             "address": {"@type": "PostalAddress", "streetAddress": ", ".join(o["lines"][:-1]), "addressLocality": o["city"], "addressCountry": "IN"}}
            for o in SITE["offices"]
        ],
    }
    ld = f'<script type="application/ld+json">{json.dumps(org)}</script>'
    return layout("/", "Teleminds Infotech | ISO 9001 BPO Partner, India", "15+ years delivering sales, customer support and back-office outsourcing for Australian and global brands from Kolkata and New Delhi.", body, jsonld=ld)


CORE_TEAM = '<svg viewBox="0 0 24 24" fill="currentColor"><circle cx="12" cy="7" r="3.4"/><circle cx="5" cy="9" r="2.4"/><circle cx="19" cy="9" r="2.4"/><path d="M5.5 20v-1.5a6.5 6.5 0 0 1 13 0V20zM0.5 19v-.5A4 4 0 0 1 4.5 14.6a8 8 0 0 0-1.3 4.4zM23.5 19v-.5a4 4 0 0 0-4-3.9 8 8 0 0 1 1.3 4.4z"/></svg>'


def lifecycle(stages: list[tuple[str, str]], label: str, core: str = CORE_TEAM) -> str:
    """Glowing ring of labelled icons around a centre icon."""
    step = 360 / len(stages)
    nodes = "".join(
        f'<li style="--x:{50 + 38 * math.sin(math.radians(i * step)):.2f}%;--y:{50 - 38 * math.cos(math.radians(i * step)):.2f}%"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>{n}</li>'
        for i, (n, d) in enumerate(stages))
    return f'''<div class="lifecycle"><svg class="lc-ring" viewBox="0 0 100 100" aria-hidden="true"><circle cx="50" cy="50" r="38"/></svg>
  <span class="lc-core" aria-hidden="true">{core}</span>
  <ol class="lc-nodes" aria-label="{e(label)}">{nodes}</ol></div>'''


def services() -> str:
    # Each service gets its own panel: colour theme, layout and, for two of them, a photo.
    looks = {
        "customer-acquisition": ("navy tiles", None),
        "customer-experience": ("sky flip", ("agents-on-calls", "Illustrative image of contact-centre agents wearing headsets on live calls", 1600, 1067)),
        "back-office": ("white rows", None),
        "recruitment": ("blue", ("coworkers", "Illustrative image of two colleagues working together at a laptop", 1400, 933)),
        "dedicated-teams": ("cyan half", None),
        "technology": ("navy half", None),
        "ai-coaching": ("glow tiles flip", None),
    }

    def panel(s_: dict) -> str:
        look, photo = looks[s_["id"]]
        dark = " dark" if look.split()[0] in ("navy", "blue", "glow") else ""
        img = f'<img class="svc-photo" src="/{ver(f"assets/photos/{photo[0]}.jpg").lstrip("/")}" alt="{e(photo[1])}" width="{photo[2]}" height="{photo[3]}" loading="lazy">' if photo else ""
        return f"""<article class="spanel {look}{dark}" id="{s_['id']}"><span class="svc-mark" aria-hidden="true">{glyph(s_['icon'])}</span>
  <div class="svc-main">{icon(s_['icon'], s_['tint'])}<h2>{e(s_['title'])}</h2><p class="promise">{e(s_['promise'], quote=False)}</p><p class="svc-body">{e(s_['body'], quote=False)}</p>{btn('Discuss This Service', CONTACT + '&service=' + s_['id'])}</div>
  <div class="svc-side">{img}<h3>Capabilities</h3>{dots_list(s_['caps'], "svc-caps")}</div>
  <div class="svc-foot"><h3>We measure</h3>{dots_list(s_['measure'], "svc-kpis")}</div>
</article>"""

    blocks = "".join(panel(s_) for s_ in SERVICES)
    jump = "".join(f'<li><a href="#{s_["id"]}">{glyph(s_["icon"])}<span>{e(s_["card"])}</span></a></li>' for s_ in SERVICES)
    stages = [
        ("Acquire", '<path d="M3 11v3a1 1 0 0 0 1 1h2l5 4V6L6 10H4a1 1 0 0 0-1 1M15 9a4 4 0 0 1 0 6M18 6a8 8 0 0 1 0 12"/>'),
        ("Engage", '<path d="m11 17 2 2a1.4 1.4 0 0 0 2-2M14 14l2.5 2.5a1.4 1.4 0 0 0 2-2l-3.9-3.9a2 2 0 0 0-2.8 0l-.9.9a1.4 1.4 0 0 1-2-2l2.8-2.8a3.6 3.6 0 0 1 4.6-.4l.5.3a3 3 0 0 0 2.1.4L21 6M21 3v10M3 3v10M3 6l1.9.4a3 3 0 0 0 2-.3L8 5.5M3 13l6 6a1.4 1.4 0 0 0 2-2"/>'),
        ("Convert", '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M2 3h3l2.7 12.4a2 2 0 0 0 2 1.6h7.7a2 2 0 0 0 2-1.6L21 8H6"/>'),
        ("Retain", '<path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11"/><path d="m9 12 2 2 4-4"/>'),
        ("Grow", '<path d="M4 20v-5M9 20v-8M14 20v-6M19 20V9M3 11l6-5 4 3 8-6M16 3h5v5"/>'),
    ]
    ring = lifecycle(stages, "Customer lifecycle stages")
    hero = page_hero("Every stage of the customer lifecycle *Covered.*", "From the first conversation to the last transaction, we design, staff and run programs that grow revenue, protect your brand and lower cost-to-serve.", btn("Explore Customer Lifecycle", "#customer-acquisition"))
    hero = hero.replace("</div></div></section>", "</div>" + ring + "</div></section>", 1)
    words = ["Covered.", "Handled.", "Managed.", "Owned."]
    hero = rotate(hero, words)
    body = f"""{hero}
{trust_bar()}
<section class="svcs"><div class="wrap"><nav aria-label="Services on this page"><ul class="svc-jump">{jump}</ul></nav><div class="svc-grid">{blocks}</div></div></section>
{cta("Not sure where to start? *Start small.*", btn("Request a Proposal", CONTACT), "Many clients begin with a focused pilot and scale once the numbers are proven. We'll recommend the right model for your goals.")}"""
    return layout("/services/", "BPO Services | Sales, Support and Back Office", "Lead generation, telesales, appointment setting, omnichannel support, back office, recruitment and AI coaching — live in as little as 2 weeks.", body)


def technology_security() -> str:
    pillars = "".join(f"""<article class="pillar">{icon(n, t)}<h3>{e(h)}</h3><p class="promise">{e(p)}</p>{dots_list(items)}</article>""" for n, t, h, p, items in PILLARS)
    body = f"""{page_hero("Enterprise-grade infrastructure. *Uncompromising* security.", "Your customers' data and your brand's reputation deserve more than a seat and a headset. Our delivery centres are engineered by a dedicated group ICT team for isolation, resilience and performance — every shift, every site.", btn("Request Our Security Overview", CONTACT, "cr-btn-gold"))}
{intro("Security isn't a feature. It's the *floor* we work on.", "The same technology team that builds enterprise telephony and AI platforms for Australian businesses designs, operates and audits our India infrastructure. Security, network and compliance are run as one discipline — not bolted on after the fact.")}
<section class="pillars"><div class="wrap"><div class="section-head"><h2>Six layers of protection</h2></div><div class="pillar-grid">{pillars}</div></div></section>
<section class="split"><div class="wrap split-grid">
  <div><h2>{em("The tools of a modern contact centre. *Built in.*")}</h2><p>Our operations run on cloud-native platforms that give clients real-time visibility and give agents the tools to perform.</p></div>
  <div>{dots_list(STACK)}</div>
</div></section>
{cta("Need the detail for your risk team?", btn("Request Our Security Overview", CONTACT), "We'll share our security overview and walk your IT and compliance team through our controls, under NDA.")}"""
    return layout("/trust/", "Secure BPO Infrastructure | Teleminds Infotech", "Segmented networks, encryption, cross-border data control and multi-site failover protect your customers' data.", body)


def quality() -> str:
    link = lambda u: f'<a href="https://www.{u}" target="_blank" rel="noopener">{u}</a>'
    rows = [
        ("Standard", "ISO 9001:2015 — Quality Management System"),
        ("Certified entity", "Teleminds Infotech Private Limited"),
        ("Scope", "Providers of business process outsourcing (BPO) and IT enabled services (ITES) to industries"),
        ("Certification body", "TNV Global Limited, accredited by United Accreditation Foundation (UAF), an IAF member"),
        ("Certificate number", "P8YCPTCU20250730INDQM1L0"),
        ("Initial registration", "30 July 2025"),
        ("Valid until", "29 July 2028"),
        ("Verify", f"{link('tnv.com')} · {link('iafcertsearch.org')}"),
    ]
    cert = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in rows)
    body = f"""{page_hero("Quality you can *audit*.", "Teleminds Infotech operates an ISO 9001:2015 certified Quality Management System covering every BPO and IT-enabled service we deliver — independently assessed and under ongoing surveillance.")}
<section class="cert-sec"><div class="wrap"><div class="cert"><dl>{cert}</dl></div></div></section>
{intro("97% isn't luck. It's a *system*.", "Our 97% quality score is the product of a framework, not a heroic effort. Every program runs on documented processes, calibrated scoring and continuous improvement — and is independently audited against an international standard.")}
{steps("Our quality framework", [
    ("clipboard", "blue", "Define", "Agree KPIs, quality criteria and compliance rules with you before launch."),
    ("chart", "mint", "Measure", "Score interactions with calibrated QA analysts and AI-assisted analytics."),
    ("gradcap", "peach", "Coach", "Turn findings into targeted, individual coaching within days, not months."),
    ("growth", "butter", "Improve", "Review trends with you monthly and quarterly; fix root causes, not symptoms.")])}
{stat_bar([("97%", "quality score", "chart"), ("5-year", "average client partnership", "handshake"), ("15+", "years of delivery", "trophy")])}
{cta("See the standard for yourself.", btn("Partner With Us", "/contact/?enquiry=alliance"))}"""
    return layout("/trust/", "ISO 9001:2015 Certified BPO | Teleminds Infotech", "An independently certified Quality Management System behind a 97% quality score across programs.", body)


def about() -> str:
    values = [
        ("heart", "peach", "Support", "We stand behind our clients and our people — especially when it matters most."),
        ("handshake", "blue", "Cooperation", "One team with our clients: transparent, collaborative and accountable."),
        ("seedling", "mint", "Empowerment", "We give our people the skills, tools and trust to make the right call."),
        ("scale", "blue", "Integrity", "Open, honest communication from the floor to the boardroom."),
        ("trophy", "butter", "Excellence", "Every interaction measured, coached and improved."),
    ]
    vals = "".join(f'<article class="pcard">{icon(n, t)}<h3>{h}</h3><p>{p}</p></article>' for n, t, h, p in values)
    centres = [
        ("Kolkata — Megatherm Building, Salt Lake Sector V", "Head office and primary delivery centre"),
        ("Kolkata — Shaila Tower, Salt Lake", "Delivery centre and business continuity site"),
        ("New Delhi — Tilak Nagar", "North India delivery centre"),
    ]
    foot = "".join(f'<article class="office">{icon("office" if i == 0 else "pin", ["blue", "peach", "mint"][i])}<h3>{c}</h3><p>{r}</p></article>' for i, (c, r) in enumerate(centres))
    ic = lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
    marks = [
        ("Trusted Partner", '<path d="m11 17 2 2a1.4 1.4 0 0 0 2-2M14 14l2.5 2.5a1.4 1.4 0 0 0 2-2l-3.9-3.9a2 2 0 0 0-2.8 0l-.9.9a1.4 1.4 0 0 1-2-2l2.8-2.8a3.6 3.6 0 0 1 4.6-.4l.5.3a3 3 0 0 0 2.1.4L21 6M21 3v10M3 3v10M3 6l1.9.4a3 3 0 0 0 2-.3L8 5.5M3 13l6 6a1.4 1.4 0 0 0 2-2"/>'),
        ("Global Presence", '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20M12 2a15 15 0 0 0 0 20"/>'),
        ("Quality Driven", '<circle cx="12" cy="9" r="6"/><path d="m12 6 1 2 2.2.3-1.6 1.5.4 2.2-2-1-2 1 .4-2.2-1.6-1.5L11 8zM8.5 14 7 22l5-3 5 3-1.5-8"/>'),
    ]
    art = f'''<div class="years-art"><div class="years-fig" aria-hidden="true"><svg class="yr-orbit" viewBox="0 0 400 200"><ellipse cx="200" cy="100" rx="192" ry="64" transform="rotate(-12 200 100)"/></svg><span class="yr-num"><span class="yr-1">1</span><span class="yr-5">5</span><sup>+</sup></span></div>
  <ul class="years-marks">{"".join(f"<li>{ic(d)}<span>{n}</span></li>" for n, d in marks)}</ul></div>'''
    hero = page_hero("15+ years. *One standard.*", "Since our first campaign more than 15 years ago, Teleminds Infotech has grown from a single Kolkata floor into a multi-site outsourcing partner trusted by Australian and international brands.", btn("Our Journey", "#journey"))
    hero = rotate(hero, ["One standard.", "One team.", "One partner.", "One promise."])
    hero = hero.replace("</div></div></section>", "</div>" + art + "</div></section>", 1)
    body = f"""{hero}
{trust_bar()}
<section class="split" id="journey"><div class="wrap split-grid">
  <div>
    <p>Teleminds was built on a simple idea: customers notice when the people serving them are well-led, well-trained and well looked after. Fifteen years on, that idea still shapes everything we do.</p>
    <p>Today we operate three secure delivery centres — two in Kolkata's Salt Lake Sector V technology corridor and one in New Delhi. Together they give our clients deep talent pools, geographic redundancy and the confidence that their program keeps running whatever the day brings.</p>
  </div>
  <figure class="natural illus"><img src="/assets/photos/illus-rooftop.jpg" alt="Illustrative image of a team on a rooftop with the Indian flag" width="1637" height="961" loading="lazy"></figure>
</div></section>
<section class="mv"><div class="wrap mv-grid">
  <article><h2>Mission</h2><p>To help our clients win, serve and keep customers by uniting exceptional people, secure infrastructure and intelligent technology.</p></article>
  <article><h2>Vision</h2><p>To be the most trusted technology-enabled outsourcing partner for Australian and global businesses — recognised as much for the careers we build as for the results we deliver.</p></article>
</div></section>
<section><div class="wrap"><div class="section-head"><h2>What we stand for.</h2></div><div class="pcards five">{vals}</div></div></section>
{workplace("Inside *Teleminds*.", "Our reception, with illustrative images of a contact-centre floor.", [("office-logo-wall", "Teleminds Infotech sign on the reception lounge wall"), ("office-reception", "Reception desk with the Teleminds Infotech logo and trophy shelves"), ("illus-floor-neutral", "Illustrative image of an open-plan contact-centre floor"), ("agents-on-calls", "Illustrative image of contact-centre agents wearing headsets on live calls at a row of desks"), ("illus-team-session", "Illustrative image of a team training session")], "work-about")}
{trust_sections()}
{discretion()}
{cta("Let's build something that lasts.", btn("Talk to Our Team", CONTACT))}"""
    return layout("/about/", "About Teleminds Infotech | 15+ Years of BPO", "15+ years of outsourcing excellence, ISO 9001:2015 certified quality and enterprise-grade security.", body)


def careers() -> str:
    naukri = SITE["naukriCompanyUrl"]
    roles_url = SITE.get("jobsUrl") or naukri
    listing = ""
    if JOBS:
        chips = '<button class="chip-btn" data-filter="all" aria-pressed="true">All offices</button>' + "".join(
            f'<button class="chip-btn" data-filter="{o["id"]}" aria-pressed="false">{e(o["name"])}</button>' for o in SITE["offices"])
        rows = []
        for i, j in enumerate(JOBS):
            o = OFFICES.get(j.get("office", ""), {})
            meta = [x for x in [o.get("name"), j.get("type"), j.get("experience"), j.get("shift")] if x]
            rows.append(f"""<a class="job reveal" style="--i:{i % 6}" data-office="{e(j.get('office', ''))}" href="{e(j['naukriUrl'])}" target="_blank" rel="noopener">
  {icon('briefcase', ['blue', 'mint', 'peach'][i % 3])}
  <div><h3>{e(j['title'])}</h3><div class="meta">{''.join(f'<span>{e(m)}</span>' for m in meta)}</div></div>
  <span class="go">Apply on Naukri</span>
</a>""")
        listing = f"""<section id="openings"><div class="wrap"><div class="filters" role="group" aria-label="Filter by office">{chips}</div>
<div class="jobs">{''.join(rows)}</div><p id="no-match" hidden>No openings at this office right now.</p></div></section>"""
        roles_url = SITE.get("jobsUrl") or "#openings"
    benefits = [
        ("money", "mint", "Rewarding pay", "Industry-benchmarked salaries plus performance and attendance incentives."),
        ("clock", "blue", "Flexible shifts", "Shift options that fit your life."),
        ("growth", "peach", "Clear growth paths", "From associate to team leader, QA, trainer, operations and management."),
        ("bulb", "butter", "Learn with AI", "AI-assisted coaching and structured training help you master new skills faster."),
        ("office", "blue", "Modern workplace", "Comfortable, well-equipped offices in Kolkata's Sector V IT hub and New Delhi."),
        ("heart", "peach", "A culture that cares", "Friendly teams, open-door leadership and policies that respect health, family and wellbeing."),
        ("globe", "mint", "Global exposure", "Work with international clients."),
    ]
    cards = "".join(f'<article class="pcard">{icon(n, t)}<h3>{h}</h3><p>{p}</p></article>' for n, t, h, p in benefits)
    roles = ["Customer Support Executive", "Sales Executive", "Lead Generation Specialist", "Appointment Setter", "Back Office Associate", "Quality Analyst", "Trainer", "Team Leader", "IT and Network Engineer", "Developer"]
    moments = [("diwali-team", "colleagues at a Diwali celebration", 1672, 941), ("durga-team", "colleagues at a Durga Puja celebration", 1000, 563), ("team-session", "a team in a presentation", 1000, 563), ("recognition", "a colleague receiving an award", 1000, 563), ("cake", "colleagues sharing a celebration cake", 749, 330), ("holi", "colleagues celebrating Holi", 749, 316)]
    tiles = [f'<span class="life-tile" style="--r:{w / h:.3f}"><img src="/assets/photos/illus-{n}.jpg" alt="Illustrative image of {a}" width="{w}" height="{h}" loading="lazy"></span>' for n, a, w, h in moments]
    life = "".join(f'<div class="life-row">{"".join(tiles[i:i + 3])}</div>' for i in (0, 3))
    closing = btn("View Open Roles", roles_url)
    if roles_url != naukri:
        closing += btn("Teleminds on Naukri", naukri, "btn-ghost")
    hero_btns = btn("View Open Roles", roles_url, "cr-btn-gold") + btn("How Careers Grow Here", "#grow", "hero-contact")
    hero = rotate(page_hero("Build a global career. *Right here.*", "Work with leading Australian and international brands from day one, in a workplace that rewards performance and looks after its people.", hero_btns, "careers-photo"), ["Right here.", "Right now.", "Right with us.", "Right away."])
    body = f"""{hero}
{trust_bar()}
<section class="split"><div class="wrap split-grid">
  <div><h2>{em("Happy teams give *better* service.")}</h2><p>We believe good communication between management and employees is the key. That's why we hire for attitude, train for excellence and promote from within.</p></div>
  <figure class="illus"><img src="/assets/photos/illus-office-team.jpg" alt="Illustrative image of a team together in an office" width="1448" height="1086" loading="lazy"></figure>
</div></section>
<section><div class="wrap"><div class="section-head"><h2>Why people choose Teleminds.</h2></div><div class="pcards">{cards}</div></div></section>
<section class="life"><div class="wrap life-wrap"><div class="section-head life-head"><h2>Life at Teleminds.</h2></div><div class="life-grid">{life}</div></div></section>
{workplace("Where you'll *work*.", "Our reception, with illustrative images of a contact-centre floor.", [("office-reception", "Teleminds Infotech reception desk and trophy shelves"), ("illus-floor-neutral", "Illustrative image of an open-plan contact-centre floor"), ("agents-on-calls", "Illustrative image of contact-centre agents wearing headsets on live calls at a row of desks"), ("coworkers", "Illustrative image of two colleagues working together")], "work-careers")}
{steps("How careers grow here", [
    ("userplus", "blue", "Join", "Structured induction and product training with a dedicated trainer."),
    ("target", "mint", "Perform", "Weekly coaching, clear targets and incentives you can track."),
    ("growth", "peach", "Grow", "Step into QA, training, team leadership or specialist roles."),
    ("flag", "butter", "Lead", "Manage teams, programs and client relationships.")], "grow")}
<section class="roles"><div class="wrap">{dots_list(roles, "pills")}</div></section>
{steps("Hiring that's *fair*, fast and human.", [("send", "mint", "Apply", "Online, through our jobs portal or a referral."), ("clipboard", "mint", "Assess", "A short communication and aptitude assessment."), ("team", "mint", "Meet", "An interview with the team you'll join."), ("heart", "mint", "Welcome", "Offer, onboarding and structured training.")], "how-we-hire")}
{listing}
{cta("Your next chapter starts here.", closing, light=True)}"""
    return layout("/careers/", "Careers at Teleminds | BPO Jobs Kolkata and Delhi", "Competitive pay, incentives, flexible shifts and clear career paths with international clients.", body)


def contact() -> str:
    from enterprise_content import contact_body
    paths = lambda n: re.search(r"<svg[^>]*>(.*)</svg>", glyph(n), re.S)[1]
    ring = lifecycle([("Services", paths("layers")), ("Partners", paths("handshake")), ("Security", paths("shield")), ("General", paths("chat"))], "Topics we can help with", glyph("headset"))
    return layout("/contact/", "Contact Teleminds", "Choose a topic and contact the right Teleminds team.", contact_body(SERVICES, office_cards(), os.environ.get("TURNSTILE_SITE_KEY", ""), SITE["offices"], tel, ring).replace("</section>", "</section>\n" + trust_bar(), 1))


def trust_sections() -> str:
    """Trust Centre content, shown as a section of the About page."""
    security = technology_security().split('<main id="main">', 1)[1].split('</main>', 1)[0]
    security = security[security.index('<section class="statement">'):]
    quality_body = quality().split('<main id="main">', 1)[1].split('</main>', 1)[0]
    certificate = quality_body[quality_body.index('<section class="cert-sec">'):quality_body.index('<section class="statement">')]
    framework = quality_body[quality_body.index('<section class="statement">'):]
    svg = lambda d, cls="": f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
    shield = '<path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11"/>'
    marks = [
        ("Data Security", '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4M12 15v2"/>', "tl"),
        ("Compliance", shield + '<circle cx="12" cy="11" r="2.5"/><path d="M12 7v1.5M12 13.5V15M8 11h1.5M14.5 11H16"/>', "tr"),
        ("Trusted Partnership", '<circle cx="12" cy="7" r="3"/><circle cx="5" cy="9" r="2"/><circle cx="19" cy="9" r="2"/><path d="M6 20v-2a6 6 0 0 1 12 0v2M2 19v-1a3 3 0 0 1 3-3M22 19v-1a3 3 0 0 0-3-3"/>', "bl"),
        ("Enterprise-Grade Standards", shield + '<path d="m12 7 1.2 2.5 2.8.4-2 2 .5 2.7L12 13.3l-2.5 1.3.5-2.7-2-2 2.8-.4z"/>', "br"),
    ]
    art = '<div class="trust-art" aria-hidden="true"><svg class="ta-orbit" viewBox="0 0 400 400"><ellipse cx="200" cy="215" rx="185" ry="62"/><ellipse cx="200" cy="200" rx="170" ry="70" transform="rotate(-38 200 200)"/></svg>' \
        + '<svg class="ta-shield" viewBox="0 0 24 24" fill="none" stroke-linecap="round" stroke-linejoin="round"><path class="s1" d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11"/><path class="s2" d="M12 20.2s6.4-3.4 6.4-9.2V6.1L12 3.7 5.6 6.1V11c0 5.8 6.4 9.2 6.4 9.2"/><path class="s3" d="m8.6 11.6 2.4 2.4 4.6-4.8"/></svg>' \
        + "".join(f'<span class="ta-tile {pos}">{svg(d)}{lbl}</span>' for lbl, d, pos in marks) + "</div>"
    badges = f'''<div class="trust-badges"><div>{svg('<path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11"/><path d="m9 12 2 2 4-4"/>')}<p><b>ISO 9001:2015</b>Certified Quality Management System. Independently audited across all our BPO and IT-enabled services.<button type="button" class="badge-link" data-open-certificate>Verify certificate →</button></p></div>
  <div>{svg('<circle cx="12" cy="12" r="10"/><path d="M9 16.5V7.5h3.8a2.6 2.6 0 0 1 0 5.2H9M12.6 12.7l2.6 3.8"/>')}<p><b>Teleminds&reg;</b>A registered trademark protected under Indian law.<a class="badge-link" href="#trademark">Learn more →</a></p></div></div>'''
    body = page_hero("Trust, *built in*.", "Certified quality, a protected brand and enterprise-grade security — the foundations every Teleminds program runs on.", btn("Request Our Security Overview", CONTACT), "trust-photo")
    body = body.replace("</div></div></section>", badges + "</div>" + art + "</div></section>", 1)
    body += '<section class="tm-statement" id="trademark"><div class="wrap"><p>TELEMINDS&reg; is a registered trademark of Teleminds Infotech Private Limited, registered with the Office of the Controller General of Patents, Designs and Trade Marks (CGPDTM), Department for Promotion of Industry and Internal Trade, Ministry of Commerce and Industry, Government of India. Unauthorised use of the TELEMINDS name or marks is prohibited.</p></div></section>'
    body += '<dialog id="certificate" aria-labelledby="certificate-title"><h2 id="certificate-title">ISO 9001:2015 certificate details</h2>' + certificate + '<form method="dialog"><button class="btn btn-primary">Close</button></form></dialog>'
    body = body.replace('<section class="reference-page-hero ', '<section id="trust" class="reference-page-hero enterprise-hero trust-hero ', 1)
    body = body.replace("<h1>", "<h2>", 1).replace("</h1>", "</h2>", 1)
    # The About page ends with its own closing band, so the two Trust ones are dropped.
    rest = re.sub(r'<section class="closing bleed">.*?</section>', "", security + framework, flags=re.S)
    return body + rest


def industries() -> str:
    def tile(key: str, label: str, href: str) -> str:
        return f'<a class="ind-tile" href="{href}">{glyph(key)}<span>{e(label)}</span></a>'
    tiles = [tile("layers", "Services", "/services/")] + [tile(s_["icon"], s_["card"], f"/services/#{s_['id']}") for s_ in SERVICES]
    rows = [tiles[0:3], tiles[3:7]]  # AI-Assisted Coaching tile left out of the hero
    grid = '<nav class="ind-tiles" aria-label="Our services">' + "".join(f'<div class="ind-row">{"".join(r)}</div>' for r in rows) + "</nav>"
    hero = page_hero("Your industry. *Your requirements.*", "Tell us about your customer expectations, operating requirements and program goals.", btn("Discuss Your Program", CONTACT), "industries-photo")
    hero = rotate(hero, ["Your requirements.", "Your customers.", "Your goals.", "Your program."])
    body = hero.replace("</div></div></section>", "</div>" + grid + "</div></section>", 1) + "\n" + trust_bar()
    body += intro("Build the right program.", "Explore our customer acquisition, customer support and back-office services, or speak with our team about the support your business needs.")
    body += cta("Start with your requirements.", btn("Explore Our Services", "/services/") + btn("Partner With Us", "/contact/?enquiry=alliance"))
    return layout("/industries/", "Industries | Teleminds", "Discuss your industry requirements with Teleminds.", body)


LEGAL_LINKS = {"/privacy-policy": "/privacy/", "/terms-of-use": "/terms/", "/disclaimer": "/disclaimer/"}


def md_inline(text: str) -> str:
    t = e(text)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f'<a href="{LEGAL_LINKS.get(m.group(2), m.group(2))}">{m.group(1)}</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)
    t = re.sub(r"\b([\w.+-]+@[\w-]+\.[\w.-]*\w)", r'<a href="mailto:\1">\1</a>', t)
    return t


def md_blocks(src: str) -> tuple[str, list[tuple[str, str]]]:
    """Render the small Markdown subset the legal documents use. Returns (html, [(id, heading)])."""
    out, toc = [], []
    for block in re.split(r"\n\s*\n", src.strip()):
        lines = [x for x in block.split("\n") if x.strip()]
        if not lines or lines[0].startswith("---") or lines[0].startswith("# "):
            continue
        if lines[0].startswith("## "):
            head = lines[0][3:].strip()
            hid = re.sub(r"[^a-z0-9]+", "-", re.sub(r"^\d+\.\s*", "", head).lower()).strip("-")
            toc.append((hid, head))
            out.append(f'<h2 id="{hid}">{md_inline(head)}</h2>')
        elif all(x.startswith("|") for x in lines):
            rows = [[c.strip() for c in x.strip().strip("|").split("|")] for x in lines]
            thead = "".join(f'<th scope="col">{md_inline(c)}</th>' for c in rows[0])
            tbody = "".join("<tr>" + "".join(f"<{'th scope=\"row\"' if i == 0 else 'td'}>{md_inline(c)}</{'th' if i == 0 else 'td'}>" for i, c in enumerate(r)) + "</tr>" for r in rows[2:])
            out.append(f'<div class="legal-table"><table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table></div>')
        elif all(x.startswith("- ") for x in lines):
            out.append("<ul>" + "".join(f"<li>{md_inline(x[2:])}</li>" for x in lines) + "</ul>")
        elif all(re.match(r"\d+\.\s", x) for x in lines):
            out.append("<ol>" + "".join(f"<li>{md_inline(re.sub(r'^\d+\.\s+', '', x))}</li>" for x in lines) + "</ol>")
        elif len(lines) > 1:
            out.append('<p class="legal-lines">' + "<br>".join(md_inline(x) for x in lines) + "</p>")
        else:
            out.append(f"<p>{md_inline(lines[0])}</p>")
    return "".join(out), toc


def legal_page(slug: str, title: str) -> str:
    src = (ROOT / "src/legal" / f"{slug}.md").read_text(encoding="utf-8")
    updated = re.search(r"^Last updated: (.+)$", src, re.M)
    # Drop the title block (hero shows it) and the closing copyright line (footer shows it).
    src = re.sub(r"^\*\*Teleminds Infotech Private Limited\*\*\nLast updated: .+$", "", src, count=1, flags=re.M)
    src = re.sub(r"\n©.*$", "", src.strip())
    html_body, toc = md_blocks(src)
    nav = "".join(f'<li><a href="#{hid}">{e(head)}</a></li>' for hid, head in toc)
    body = page_hero(title, f"Last updated: {updated.group(1)}" if updated else "", photo="legal-photo")
    body = body.replace("reference-page-hero ", "reference-page-hero enterprise-hero legal-hero ", 1)
    body += f'<section class="legal-sec"><div class="wrap legal-layout"><nav class="legal-toc" aria-label="On this page"><h2>On this page</h2><ol>{nav}</ol></nav><article class="legal-doc">{html_body}</article></div></section>'
    return layout("/" + slug + "/", title, f"{title} for the Teleminds Infotech website.", body)


def excerpt(p: dict, n: int = 170) -> str:
    t = p["paragraphs"][0]
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "..."


def blog_index(path: str = "/blog/") -> str:
    cards = "".join(
        f'<a class="post-card reveal" style="--i:{i}" href="/blog/{p["slug"]}/"><h2>{e(p["title"])}</h2><p>{e(excerpt(p))}</p><span class="more">Read article</span></a>'
        for i, p in enumerate(POSTS)
    )
    body = f"""
<section class="page-hero">
  <div class="wrap page-hero-grid">
    <div class="reveal"><h1>Blog</h1><p>Notes on workplace culture and looking after the people who look after your customers.</p></div>
    <div class="art" aria-hidden="true">{icon('bulb', 'butter', 'lg')}{icon('laptop', 'blue', 'lg')}</div>
  </div>
</section>
<section style="padding-top:16px"><div class="wrap"><div class="posts">{cards}</div></div></section>"""
    return layout(path, "Blog", "Articles from Teleminds on workplace culture, motivation and employee wellbeing.", body)


def blog_post(p: dict) -> str:
    paras = "".join(f"<p>{e(x)}</p>" for x in p["paragraphs"])
    body = f"""
<section class="page-hero"><div class="wrap"><article class="article">
  <a class="back" href="/blog/">&larr; All articles</a>
  <h1>{e(p['title'])}</h1>
  <div class="body">{paras}</div>
</article></div></section>"""
    return layout(f"/blog/{p['slug']}/", p["title"], excerpt(p, 155), body)


def brand() -> str:
    sw = [
        ("#0d2a42", "Heritage navy", "Page bands, primary buttons, dark fields."),
        ("#071a2b", "Ink", "Text, the Tele half of the wordmark and the symbol."),
        ("#2563eb", "Wordmark blue (text)", "Minds on light fields, links and accents on white."),
        ("#1491f0", "Heritage blue", "From the original logo. Highlights and icons."),
        ("#4fd2fa", "Cyan", "Decorative only."),
        ("#4fd2fa", "Bright sky", "Sound field dots and accents on navy."),
        ("#5fd3f7", "Soft sky", "Decorative fills."),
        ("#8ee6ff", "Wordmark blue", "Minds on dark fields, buttons on dark."),
        ("#eef4fa", "Ice white", "Soft panels and section backgrounds."),
    ]
    swatches = "".join(
        f'<div class="swatch reveal" style="--i:{i % 4}"><div style="background:{h}"></div><p><strong>{n}</strong>{h}<br><span class="muted">{d}</span></p></div>'
        for i, (h, n, d) in enumerate(sw)
    )
    icons = sorted(p.stem for p in (ROOT / "assets/3d").glob("*.png"))
    tints = ["blue", "mint", "peach", "butter"]
    grid = "".join(f'<span class="well t-{tints[i % 4]}" title="{n}"><img src="/assets/3d/{n}.png" alt="{n}" width="256" height="256" loading="lazy"></span>' for i, n in enumerate(icons))
    body = f"""
<section class="page-hero"><div class="wrap">
  <div class="reveal"><h1>Brand guide</h1><p>The Heritage Blue identity on the website. Internal reference, not linked from the site.</p></div>
</div></section>
<section style="padding-top:16px"><div class="wrap">
  <div class="section-head"><h2>Signature</h2><p>Tele and the dots share one ink; Minds takes the wordmark blue. The ™ is part of the registered mark and always stays at the top right of the word. Two angled strokes form the M, and six dots frame an open centre: Tele connects the call, Minds listens to the person.</p></div>
  <div class="logo-tiles">
    <div style="background:#fff"><img src="/assets/brand/logo.svg" alt="TeleMinds logo on white" width="140" height="68"></div>
    <div style="background:#0d2a42"><img src="/assets/brand/logo-reversed.svg" alt="TeleMinds logo on heritage navy" width="140" height="68"></div>
    <div style="background:#eef4fa"><img src="/assets/brand/mark.svg" alt="TeleMinds symbol" width="96" height="85"></div>
  </div>
</div></section>
<section><div class="wrap">
  <div class="section-head"><h2>Colour</h2><p>Sky is the accent. Heritage navy carries the identity.</p></div>
  <div class="swatches">{swatches}</div>
</div></section>
<section><div class="wrap">
  <div class="section-head"><h2>Type and voice</h2><p>Inter for everything, self-hosted. Less script, more listening: acknowledge, clarify, close.</p></div>
  <div class="card"><p style="font-size:60px;font-weight:600;letter-spacing:-.035em;line-height:1;color:var(--ink);text-align:left">People first. Even on the busiest line.</p></div>
</div></section>
<section class="bleed"><div class="wrap">
  <div class="section-head"><h2>Sound field</h2><p>A voice, made visible. A band of dots that swells like a waveform, taken from the brand kit and used on deep green bands and hero corners.</p></div>
</div></section>
<section><div class="wrap">
  <div class="section-head"><h2>3D icons</h2><p>Microsoft Fluent 3D emoji (MIT licence), always placed on a soft blue well.</p></div>
  <div class="icons-grid">{grid}</div>
</div></section>"""
    return layout("/brand/", "Brand guide", "Teleminds brand guide.", body, noindex=True)


# ---------------------------------------------------------------- prototype (local only)
def need(what: str, send: str) -> str:
    return f'<div class="need"><b>Need from Teleminds:</b> {e(what)}<span>{e(send)}</span></div>'


def prototype() -> str:
    events = [("heart", "peach", "Durga Puja"), ("bulb", "butter", "Diwali"), ("seedling", "mint", "Holi"),
              ("trophy", "butter", "Awards night"), ("rocket", "blue", "Team outing"), ("calendar", "mint", "Independence Day"),
              ("chat", "blue", "Birthdays"), ("heart", "peach", "Christmas")]
    gallery = "".join(f'<figure class="ph-tile">{icon(n, t)}<figcaption>{x}</figcaption></figure>' for n, t, x in events)
    voices = "".join(f'''<article class="voice"><div class="avatar">{img3d("team")}</div>
      <blockquote>Two or three lines in their own words about working at Teleminds.</blockquote>
      <cite><b>Employee name</b>{r}</cite></article>''' for r in ["Team leader, Salt Lake, 6 years", "Customer support, Tilak Nagar, 2 years", "Sales caller, Shaila Tower, 1 year"])
    stats = "".join(f'<div class="pstat"><b>?</b><strong>{h}</strong><span>{x}</span></div>' for h, x in
                    [("Year founded", "When Teleminds started"), ("People", "Headcount or seats"), ("Languages", "Spoken on the floor"), ("Google rating", "From the Business profile")])
    offices = "".join(f'''<article class="office">
      <div class="ph-img">{img3d("office")}<span>Photo of {e(o["name"])}: entrance, signage or reception</span></div>
      <div><div class="city">{e(o["city"])}</div><h3>{e(o["name"])}</h3></div>
      <address>{"<br>".join(e(l) for l in o["lines"])}</address>
      <div class="row"><span class="chip-need">{e(o.get("phone") or "Phone number needed")}</span></div>
    </article>''' for o in SITE["offices"])
    body = f"""
<div class="proto-bar"><div class="wrap"><b>Prototype</b> Each dashed box is something we need from Teleminds. Example footage below is from acquire.ai and is for reference only.</div></div>

<section class="page-hero"><div class="wrap">
  <h1>What we need from Teleminds</h1>
  <p class="lede">This page shows the website with a slot for every real photo, video and story that would make it feel like Teleminds, not a template. Send what you can; we fill each slot as it arrives.</p>
</div></section>

<section class="bleed film-band"><div class="wrap">
  <div class="film">
    <video autoplay muted loop playsinline preload="metadata" poster="/prototype-media/office-film-poster.jpg" aria-label="Example office film">
      <source src="/prototype-media/office-film-720.mp4" type="video/mp4">
    </video>
    <button class="film-toggle" type="button" aria-label="Pause video">Pause</button>
    <span class="film-tag">Example footage: acquire.ai</span>
  </div>
  {need("A 20 to 30 second office film", "Reception, the calling floor, a headset close-up, training, team leaders helping callers, and a celebration. Landscape, daylight, a recent phone is fine. No customer screens in shot.")}
</div></section>

<section><div class="wrap two">
  <div class="slot hero-slot"><div class="ph-circle">{img3d("headset")}<span>Agent at their desk</span></div></div>
  <div>
    <div class="section-head"><h2>Real people in the hero.</h2><p>The home page circle and the careers band use stock photos today. Real agents make the site instantly believable to both clients and job seekers.</p></div>
    {need("3 to 5 photos of agents at work", "Headsets on, natural light, from Kolkata and Delhi. One close-up that crops well to a circle.")}
  </div>
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="section-head"><h2>Life at Teleminds.</h2><p>A gallery on the Careers page, with one or two photos on the home page.</p></div>
  <div class="gallery slot">{gallery}</div>
  {need("Festival and event photos", "Durga Puja, Diwali, Holi, Christmas, Independence Day, birthdays, outings and award nights. Five to ten from each, landscape.")}
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="section-head"><h2>Voices from the floor.</h2><p>Replaces general claims with real people.</p></div>
  <div class="voices slot">{voices}</div>
  {need("3 to 6 employee quotes", "Name, role, office, years at Teleminds, a photo, and written consent to publish.")}
</div></section>

<section style="padding-top:0"><div class="wrap two">
  <div class="slot ph-portrait">{img3d("briefcase")}<span>Founder or MD portrait</span></div>
  <div>
    <div class="section-head"><h2>A word from the founder.</h2><p>Who started Teleminds, why, and what they promise clients and staff.</p></div>
    {need("Founder or MD message and photo", "A short paragraph in their words and a portrait.")}
  </div>
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="section-head"><h2>Teleminds at a glance.</h2><p>Only numbers Teleminds confirms will be published.</p></div>
  <div class="pstats slot">{stats}</div>
  {need("Facts you are happy to publish", "Year founded, headcount or seats, languages, years running, and the Google Business profile link.")}
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="section-head"><h2>Offices with real photos.</h2></div>
  <div class="offices slot">{offices}</div>
  {need("Office photos and contact details", "Entrance or signage and reception for each office, a phone number for Shaila Tower, confirmation of the Delhi number, and an enquiry email for the contact form.")}
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="section-head"><h2>Social profiles.</h2><p>Linked from the footer and Contact page, with the Google rating and AmbitionBox score shown where Teleminds is happy to.</p></div>
  <div class="socials slot"><div class="soc"><b>LinkedIn</b><span>Company page</span><em>For clients and experienced hires</em></div><div class="soc"><b>Facebook</b><span>Page</span><em>Events, festivals and hiring posts</em></div><div class="soc"><b>Instagram</b><span>Profile</span><em>Life at Teleminds, reels from the floor</em></div><div class="soc"><b>YouTube</b><span>Channel</span><em>Office film and training clips, if any</em></div><div class="soc"><b>Google Business</b><span>Profile for each office</span><em>Map pin, reviews and star rating</em></div><div class="soc"><b>Naukri</b><span>Company page</span><em>Already linked from Careers</em></div><div class="soc"><b>AmbitionBox</b><span>Company page</span><em>Employee ratings job seekers check first</em></div><div class="soc"><b>Glassdoor</b><span>Company page</span><em>Employee reviews</em></div><div class="soc"><b>Indeed</b><span>Company page</span><em>More job listings</em></div><div class="soc"><b>WhatsApp Business</b><span>Number</span><em>A chat button for applicants and clients</em></div><div class="soc"><b>X (Twitter)</b><span>Handle</span><em>Only if it is active</em></div></div>
  {need("Links to every active profile", "Send the URL for each one Teleminds runs, and say which are active. We only link profiles that are kept up to date.")}
</div></section>

<section style="padding-top:0"><div class="wrap">
  <div class="section-head"><h2>Also needed.</h2></div>
  <ul class="needs-list">
    <li><b>Open roles</b> with their Naukri links, for the Careers page.</li>
    <li><b>Hiring details:</b> interview steps, documents, training length, shifts, and benefits like transport, meals or night allowance.</li>
    <li><b>Logo as a vector file</b> (SVG, AI or PDF). We only have the 2017 PNG.</li>
    <li><b>Certifications,</b> if any: ISO, data security, call recording compliance.</li>
    <li><b>A privacy policy,</b> or approval for us to draft one, because the form collects names and numbers.</li>
    <li><b>Blog topics,</b> or permission to retire the 2017 to 2019 posts.</li>
  </ul>
</div></section>
"""
    return layout("/prototype/", "Prototype: what we need from Teleminds", "Content checklist prototype.", body, noindex=True)


# ---------------------------------------------------------------- build
def write(path: str, content: str) -> None:
    out = DIST / path.strip("/") / "index.html" if path != "/" else DIST / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


def main() -> None:
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(ROOT / "assets", DIST / "assets")

    pages = {"/": home(), "/services/": services(), "/about/": about(), "/careers/": careers(), "/contact/": contact(), "/industries/": industries()}
    for slug, title in [("privacy", "Privacy Policy"), ("terms", "Terms of Use"), ("disclaimer", "Disclaimer")]:
        pages["/" + slug + "/"] = legal_page(slug, title)
    # Local-only prototype: PROTOTYPE=1 python3 build.py. Its media folder is gitignored
    # (example footage belongs to acquire.ai), so Vercel never builds or serves it.
    proto = ROOT / "prototype"
    if os.environ.get("PROTOTYPE") and proto.exists():
        shutil.copytree(proto, DIST / "prototype-media")
        pages["/prototype/"] = prototype()
    for path, html_ in pages.items():
        write(path, html_)

    urls = [p for p in pages if p not in ("/brand/", "/prototype/", "/blog/category/blog-posts-category/")]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"  <url><loc>{SITE['domain']}{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    (DIST / "sitemap.xml").write_text(sitemap)
    (DIST / "robots.txt").write_text(f"User-agent: *\nDisallow: {"/" if STAGING else "/brand/"}\nSitemap: {SITE['domain']}/sitemap.xml\n")
    print(f"built {len(pages)} pages into {DIST}")


if __name__ == "__main__":
    main()
