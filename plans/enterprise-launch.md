# Enterprise release configuration

Implemented from the 4 December 2026 review. All changes remain local and uncommitted.

## Launch prerequisites

- Approve final Privacy Policy, Terms and Disclaimer. Current routes intentionally say Coming soon; do not launch with these placeholders.
- Configure managed Cloudflare Turnstile for the site hostname. Build-time TURNSTILE_SITE_KEY; runtime TURNSTILE_SECRET_KEY.
- Configure UPSTASH_REDIS_REST_URL, UPSTASH_REDIS_REST_TOKEN and a random RATE_LIMIT_SALT. The endpoint uses an atomic shared Redis rate limit, five attempts per IP per ten minutes. It fails closed if the limiter is unavailable.
- Configure RESEND_API_KEY and ENQUIRY_FROM with a verified sending domain. Configure ENQUIRY_TO_PARTNER, ENQUIRY_TO_ALLIANCE, ENQUIRY_TO_TRUST and ENQUIRY_TO_GENERAL separately. No recipient comes from the browser.
- Set ENQUIRY_ALLOWED_ORIGINS to comma-separated exact origins, without trailing slashes. Use Vercel's trusted x-vercel-forwarded-for header. A local static preview cannot send enquiries.
- Test actual Turnstile and email delivery in Vercel staging. No live email was sent during local verification.
- PUBLIC_SITE_URL defaults to https://www2.telemindsinfotech.com. All builds remain noindex unless PUBLIC_SITE_URL=https://www.telemindsinfotech.com and SITE_LAUNCH_READY=1. Never set the latter before legal/content approval. A separate www2 deployment must retain its staging URL and noindex.

## Content awaiting approval

Industry experience list, leadership names/titles, anonymised results and metrics, trademark owner/registration, one-business-day response promise, environmental and conduct claims. These are deliberately withheld. Industries currently has a requirements-focused introduction, with no invented sector experience. Obtain certificate scan before adding it to the existing certificate-details dialog; verification links and known certificate metadata are present.

Keep original address details until updated office addresses and numbers are confirmed. Current photographic/video assets remain illustrative and have a shared footer disclosure. The office film has a text description; mobile uses contain to avoid cropping its embedded captions.

## Checks

Run python3 build.py and python3 -m unittest discover -s tests. Preview dist over HTTP. Verify all modes and service prefills, mobile menu, certificate dialog, invalid and unavailable submission states. Deploy redirects require Vercel and are not exercised by Python's static server.
