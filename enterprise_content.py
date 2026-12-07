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
 'headset':'<path d="M3 14v-3a9 9 0 0 1 18 0v7a3 3 0 0 1-3 3h-3"/><rect x="2" y="11" width="4" height="8" rx="2"/><rect x="18" y="11" width="4" height="8" rx="2"/>',
}
def line_icon(name, size=''):
 alias={'target':'growth','rocket':'growth','seedling':'growth','trophy':'shield','lock':'shield','bulb':'chat','money':'growth','briefcase':'office','calendar':'clipboard','phone':'headset','network':'shield','server':'office','laptop':'office','check':'shield','globe':'pin'}
 path=PATHS.get(alias.get(name,name),PATHS['chat'])
 return f'<span class="well line-well {e(size)}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{path}</svg></span>'

def contact_body(services, offices, sitekey):
 def field(name,label,kind='text',required=True):
  return f'<label class="field">{label}<input name="{name}" type="{kind}" maxlength="200" {"required" if required else ""}></label>'
 def select(name,label,choices):
  return f'<label class="field">{label}<select name="{name}"><option value="">Please choose</option>'+''.join(f'<option>{e(c)}</option>' for c in choices)+'</select></label>'
 modes=[('partner','Work with Teleminds'),('alliance','Become a business partner'),('trust','Security or quality information'),('general','Something else')]
 cards=''.join(f'<label class="enquiry-choice"><input type="radio" name="enquiry" value="{key}" {"checked" if key=="general" else ""}>{line_icon("shield" if key=="trust" else "chat")}<span>{label}</span></label>' for key,label in modes)
 chips=''.join(f'<label class="service-chip"><input type="checkbox" name="services" value="{e(s["id"])}">{e(s["card"])}</label>' for s in services)
 widget=f'<div class="cf-turnstile" data-sitekey="{e(sitekey)}" data-action="enquiry"></div><script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>' if sitekey else '<p>Online enquiries are being set up. Please call one of our offices below.</p>'
 return f'''<section class="contact-intro"><div class="wrap"><h1>How can we help?</h1><p>Choose a topic and we'll route you to the right team.</p></div></section>
<section class="enquiry-section"><div class="wrap"><form id="enterprise-enquiry" class="form" data-configured="{str(bool(sitekey)).lower()}">
<fieldset><legend>Choose your enquiry</legend><div class="enquiry-choices">{cards}<a class="enquiry-choice" href="/careers/">{line_icon('gradcap')}Careers →</a></div></fieldset>
<div class="form-fields"><div class="two">{field('name','Full name')}{field('email','Work email','email')}{field('phone','Phone (optional)','tel',False)}{field('company','Company')}{field('country','Country')}</div>
<fieldset data-mode="partner" hidden disabled><legend>Your programme</legend><p>Services of interest (optional)</p><div class="service-chips">{chips}</div><div class="two">{select('teamSize','Team size',['1–10','11–50','51–200','200+'])}{select('start','Preferred start',['ASAP','1–3 months','3+ months'])}</div></fieldset>
<fieldset data-mode="alliance" hidden disabled><legend>Your partnership</legend><div class="two">{select('partnership','Partnership type',['Referral','Reseller','Technology'])}{field('website','Website','url',False)}</div></fieldset>
<fieldset data-mode="trust" hidden disabled><legend>Your information request</legend><div class="two">{select('need','What do you need?',['Security overview','ISO 9001 certificate','Due-diligence questionnaire'])}{select('nda','NDA required',['Yes','No'])}</div></fieldset>
<label class="field">Message<textarea name="message" rows="5" required maxlength="5000"></textarea></label>
<div class="honeypot" aria-hidden="true"><label>Leave empty<input name="fax" tabindex="-1" autocomplete="off"></label></div>
<label class="consent"><input type="checkbox" name="consent" required>I agree to Teleminds Infotech contacting me about this enquiry. See our <a href="/privacy/">Privacy Policy</a>.</label>
{widget}<button type="submit" class="btn btn-primary" {"disabled" if not sitekey else ""}>Send Enquiry</button><p class="enquiry-status" role="status" aria-live="polite"></p></div></form></div></section>
<section><div class="wrap"><h2>Our offices</h2><div class="offices">{offices}</div></div></section>'''
