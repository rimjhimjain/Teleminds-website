"""Enterprise page components. Unapproved claims are intentionally omitted."""
from html import escape as e

# Lucide-compatible 24px geometry, 1.5px stroke and rounded joins.
PATHS = {
 'chat':'<path d="M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8z"/>',
 'shield':'<path d="M12 22s8-4 8-11V5l-8-3-8 3v6c0 7 8 11 8 11"/><path d="m9 12 2 2 4-4"/>',
 'team':'<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/><circle cx="9" cy="7" r="4"/>',
 'growth':'<path d="m3 17 6-6 4 4 8-8M14 7h7v7"/>',
 'clipboard':'<rect x="8" y="2" width="8" height="4" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2M9 12h6M9 16h6"/>',
 'pin':'<path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 1 1 16 0"/><circle cx="12" cy="10" r="3"/>',
 'gradcap':'<path d="m2 10 10-5 10 5-10 5-10-5M6 12v5c3 3 9 3 12 0v-5M22 10v6"/>',
 'office':'<rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M16 6h.01M12 6h.01M8 10h.01M16 10h.01M12 10h.01M8 14h.01M16 14h.01M12 14h.01"/>',
 'heart':'<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1.1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21l8.8-8.6a5.5 5.5 0 0 0 0-7.8"/>',
 'phone':'<path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8.1 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/>',
 'layers':'<path d="m12 2 10 5-10 5L2 7z"/><path d="m2 12 10 5 10-5M2 17l10 5 10-5"/>',
 'headset':'<path d="M3 14v-3a9 9 0 0 1 18 0v7a3 3 0 0 1-3 3h-3"/><rect x="2" y="11" width="4" height="8" rx="2"/><rect x="18" y="11" width="4" height="8" rx="2"/>',
 'target':'<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/>',
 'chart':'<path d="M3 3v18h18"/><path d="M8 17v-5M13 17V8M18 17v-7"/>',
 'search':'<circle cx="11" cy="11" r="7"/><path d="m21 21-4.9-4.9"/>',
 'rocket':'<path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2.1-.1-2.9a2.2 2.2 0 0 0-2.9-.1z"/><path d="m12 15-3-3a22 22 0 0 1 2-4A12.9 12.9 0 0 1 22 2c0 2.7-.8 7.5-6 11a22.4 22.4 0 0 1-4 2z"/><path d="M9 12H4s.5-3 2-4c1.6-1.1 5 0 5 0M12 15v5s3-.5 4-2c1.1-1.6 0-5 0-5"/>',
 'seedling':'<path d="M12 21v-9M12 12C12 7.5 9 5 3 5c0 5 3 7 9 7zM12 14c0-4 3-6 9-6 0 4.5-3 6-9 6M7 21h10"/>',
 'trophy':'<path d="M6 9H4.500a2.5 2.5 0 0 1 0-5H6M18 9h1.500a2.5 2.5 0 0 0 0-5H18M6 2h12v7a6 6 0 0 1-12 0zM12 15v4M8 22c0-2 1.5-3 4-3s4 1 4 3z"/>',
 'lock':'<rect x="4" y="11" width="16" height="11" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4M12 15.500v2"/>',
 'filelock':'<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8zM14 2v6h6"/><rect x="8.5" y="13" width="7" height="5" rx="1"/><path d="M10 13v-1a2 2 0 0 1 4 0v1"/>',
 'network':'<rect x="9" y="2" width="6" height="6" rx="1"/><rect x="2" y="16" width="6" height="6" rx="1"/><rect x="16" y="16" width="6" height="6" rx="1"/><path d="M12 8v4M5 16v-2a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v2"/>',
 'globe':'<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20 15 15 0 0 1 0-20"/>',
 'refresh':'<path d="M3 12a9 9 0 0 1 15.4-6.400L21 8M21 3v5h-5M21 12a9 9 0 0 1-15.4 6.400L3 16M3 21v-5h5"/>',
 'pulse':'<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
 'sparkles':'<path d="m11 3 2 5.500a3 3 0 0 0 1.7 1.700L20 12l-5.3 1.900a3 3 0 0 0-1.7 1.700L11 21l-2-5.400a3 3 0 0 0-1.7-1.700L2 12l5.3-1.800A3 3 0 0 0 9 8.500zM19 2v4M17 4h4"/>',
 'bulb':'<path d="M9 18h6M10 22h4M15 14c.2-1 .7-1.7 1.5-2.500A6 6 0 1 0 7.5 11.500c.8.8 1.3 1.5 1.5 2.500z"/>',
 'money':'<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M9 9h6M9 12h6M9 9h1.500a1.5 1.5 0 0 1 0 3H9l3.5 4"/>',
 'briefcase':'<rect x="2" y="7" width="20" height="14" rx="2"/><path d="M16 7V5a2 2 0 0 0-2-2h-4a2 2 0 0 0-2 2v2M2 13h20"/>',
 'calendar':'<rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/>',
 'clock':'<circle cx="12" cy="12" r="10"/><path d="M12 6v6l4 2"/>',
 'laptop':'<rect x="4" y="4" width="16" height="12" rx="2"/><path d="M2 20h20M10 8l-2 2 2 2M14 8l2 2-2 2"/>',
 'handshake':'<path d="m11 17 2 2a1.4 1.4 0 0 0 2-2M14 14l2.5 2.500a1.4 1.4 0 0 0 2-2l-3.9-3.900a2 2 0 0 0-2.8 0l-.9.9a1.4 1.4 0 0 1-2-2l2.8-2.800a3.6 3.6 0 0 1 4.6-.4l.5.3a3 3 0 0 0 2.1.4L21 6M21 3v10M3 3v10M3 6l1.9.4a3 3 0 0 0 2-.3L8 5.500M3 13l6 6a1.4 1.4 0 0 0 2-2"/>',
 'scale':'<path d="M12 3v18M7 21h10M5 7h14M5 7l-3 7a3.2 3.2 0 0 0 6 0zM19 7l-3 7a3.2 3.2 0 0 0 6 0z"/>',
 'userplus':'<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2M19 8v6M22 11h-6"/><circle cx="9" cy="7" r="4"/>',
 'flag':'<path d="M4 22V3M4 4c5-3 8 3 16 0v11c-8 3-11-3-16 0"/>',
 'send':'<path d="M22 2 11 13M22 2l-7 20-4-9-9-4z"/>',
}
def line_icon(name, size=''):
 path=PATHS[name]  # unknown names fail the build instead of showing a wrong icon
 return f'<span class="well line-well {e(size)}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg></span>'

def contact_body(services, offices, sitekey, site_offices=(), tel=None, ring=''):
 ic=lambda d: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
 glyph={
  'partner':'<path d="m11 17 2 2a1.4 1.4 0 0 0 2-2M14 14l2.5 2.5a1.4 1.4 0 0 0 2-2l-3.9-3.9a2 2 0 0 0-2.8 0l-.9.9a1.4 1.4 0 0 1-2-2l2.8-2.8a3.6 3.6 0 0 1 4.6-.4l.5.3a3 3 0 0 0 2.1.4L21 6M21 3v10M3 3v10M3 6l1.9.4a3 3 0 0 0 2-.3L8 5.5M3 13l6 6a1.4 1.4 0 0 0 2-2"/>',
  'alliance':'<circle cx="12" cy="7" r="3"/><circle cx="5" cy="9" r="2"/><circle cx="19" cy="9" r="2"/><path d="M6 20v-2a6 6 0 0 1 12 0v2M2 19v-1a3 3 0 0 1 3-3M22 19v-1a3 3 0 0 0-3-3"/>',
  'trust':PATHS['shield'],
  'general':PATHS['chat'],
 }
 def field(name,label,kind='text',required=True,auto=''):
  return f'<label class="field"><span>{label}</span><input name="{name}" type="{kind}" maxlength="200" {f"autocomplete={auto} " if auto else ""}{"required" if required else ""}></label>'
 def select(name,label,choices):
  return f'<label class="field"><span>{label}</span><select name="{name}"><option value="">Please choose</option>'+''.join(f'<option>{e(c)}</option>' for c in choices)+'</select></label>'
 modes=[('partner','Work with Teleminds'),('alliance','Become a business partner'),('trust','Security or quality information'),('general','Something else')]
 cards=''.join(f'<label class="enquiry-choice"><input type="radio" name="enquiry" value="{key}" {"checked" if key=="general" else ""}>{ic(glyph[key])}<span>{label}</span></label>' for key,label in modes)
 chips=''.join(f'<label class="service-chip"><input type="checkbox" name="services" value="{e(s["id"])}"><span>{e(s["card"])}</span></label>' for s in services)
 widget=f'<div class="cf-turnstile" data-sitekey="{e(sitekey)}" data-action="enquiry"></div><script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>' if sitekey else '<p class="form-notice">Online enquiries are being set up. Please call one of our offices.</p>'
 aside=(
  '<aside class="contact-aside">'
  '<div class="aside-card"><h2>Call or visit an office</h2><p>Phone numbers, addresses and directions for Kolkata and New Delhi.</p><a class="aside-link" href="#offices">Our offices &rarr;</a></div>'
  '<div class="aside-card"><h2>Looking for a job?</h2><p>Visit our careers page to see open roles.</p><a class="aside-link" href="/careers/">Careers &rarr;</a></div>'
  '<div class="aside-card"><h2>Capability statement</h2><p>Our services, certification and delivery centres on two pages.</p><a class="aside-link" href="/assets/teleminds-capability-statement.pdf">Download PDF &rarr;</a></div>'
  '</aside>')
 return f'''<section class="reference-page-hero contact-photo"><div class="wrap"><div><h1>How can we help?</h1><p class="lede">Choose a topic and we'll route you to the right team.</p></div>{ring}</div></section>
<section class="enquiry-section"><div class="wrap contact-layout"><form id="enterprise-enquiry" class="form contact-card" data-configured="{str(bool(sitekey)).lower()}">
<fieldset class="topic"><legend>What is your enquiry about?</legend><div class="enquiry-choices">{cards}</div></fieldset>
<fieldset><legend>Your details</legend><div class="two">{field('name','Full name',auto='name')}{field('email','Work email','email',auto='email')}{field('company','Company',auto='organization')}{field('country','Country',auto='country-name')}{field('phone','Phone (optional)','tel',False,'tel')}</div></fieldset>
<fieldset data-mode="partner" hidden disabled><legend>Your program</legend><p class="field-label">Services of interest (optional)</p><div class="service-chips">{chips}</div><div class="two">{select('teamSize','Team size',['1–10','11–50','51–200','200+'])}{select('start','Preferred start',['ASAP','1–3 months','3+ months'])}</div></fieldset>
<fieldset data-mode="alliance" hidden disabled><legend>Your partnership</legend><div class="two">{select('partnership','Partnership type',['Referral','Reseller','Technology'])}{field('website','Website (optional)','url',False,'url')}</div></fieldset>
<fieldset data-mode="trust" hidden disabled><legend>Your information request</legend><div class="two">{select('need','What do you need?',['Security overview','ISO 9001 certificate','Due-diligence questionnaire'])}{select('nda','NDA required',['Yes','No'])}</div></fieldset>
<label class="field"><span>Message</span><textarea name="message" rows="3" required maxlength="5000"></textarea></label>
<div class="honeypot" aria-hidden="true"><label>Leave empty<input name="fax" tabindex="-1" autocomplete="off"></label></div>
<label class="consent"><input type="checkbox" name="consent" required><span>I agree to Teleminds Infotech contacting me about this enquiry. See our <a href="/privacy/">Privacy Policy</a>.</span></label>
{widget}<div class="form-actions"><button type="submit" class="btn btn-primary" {"disabled" if not sitekey else ""}>Send Enquiry</button><p class="enquiry-status" role="status" aria-live="polite"></p></div></form>
{aside}</div></section>
<section class="contact-offices-sec" id="offices"><div class="wrap"><div class="section-head"><h2>Our offices</h2></div><div class="offices">{offices}</div></div></section>'''
