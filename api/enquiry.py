"""Vercel enquiry endpoint: Turnstile, server-owned routing."""
import base64
import hashlib
import json
import os
import re
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import formataddr
from html import escape
from http.server import BaseHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.parse import urlparse

TEAMS = {'partner':'partnerships', 'alliance':'business partnerships', 'trust':'security and quality', 'general':'enquiries'}

# Every enquiry type goes to one inbox. Set ENQUIRY_TO_<TYPE> in Vercel to send one type elsewhere.
INBOX = 'info@telemindsinfotech.com'
ORIGINS = 'https://www.telemindsinfotech.com,https://www2.telemindsinfotech.com'

TOPICS = {'partner':'Work with Teleminds', 'alliance':'Become a business partner', 'trust':'Security or quality information', 'general':'General enquiry'}
SERVICES = {'customer-acquisition':'Customer Acquisition', 'customer-experience':'Customer Experience', 'back-office':'Back Office Operations', 'recruitment':'Recruitment and Talent', 'dedicated-teams':'Dedicated Teams', 'technology':'Technology and Development', 'ai-coaching':'AI-Assisted Coaching'}
# assets/brand/logo.svg as a 320px PNG (mail apps do not show SVG). It travels inside the email, so it shows without loading remote images.
LOGO = base64.b64decode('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')
LABELS = [('name','Name'),('company','Company'),('email','Email'),('phone','Phone'),('country','Country'),('website','Website'),('partnership','Partnership type'),('services','Services'),('teamSize','Team size'),('start','Start'),('need','Needs'),('nda','NDA required')]
SOURCES = [('cta','Button clicked'),('utm_source','Source'),('utm_medium','Medium'),('utm_campaign','Campaign'),('utm_term','Term'),('utm_content','Content')]

def compose(mode, clean):
    """Turn an enquiry into (subject, plain text, HTML). Empty answers are left out and every value is escaped."""
    line=lambda value:' '.join(str(value).split())
    values=dict(clean,services=', '.join(SERVICES[x] for x in clean.get('services',[])))
    rows=[(label,line(values[key])) for key,label in LABELS if line(values.get(key,''))]
    sources=' | '.join(f'{label}: {line(clean["attribution"][key])}' for key,label in SOURCES if line(clean.get('attribution',{}).get(key,'')))
    message=clean['message'].strip();topic=TOPICS[mode];name=line(clean['name']);address=line(clean['email'])
    subject=f'{topic}: {name}, {line(clean["company"])}'
    text='\n'.join([f'New website enquiry: {topic}','']+[f'{label}: {value}' for label,value in rows]+['','Message:',message]+(['',sources] if sources else [])+['',f'Reply to this email to answer {name}.'])
    font='font-family:Arial,Helvetica,sans-serif;'
    cells=''.join(f'<tr><td width="140" valign="top" style="{font}font-size:14px;line-height:21px;color:#4f6b80;padding:9px 12px 9px 0;border-bottom:1px solid #e3ebf3">{label}</td><td valign="top" style="{font}font-size:14px;line-height:21px;color:#0d2a42;padding:9px 0;border-bottom:1px solid #e3ebf3">{escape(value)}</td></tr>' for label,value in rows)
    body=escape(message).replace('\r\n','\n').replace('\n','<br>')
    footer=f'<tr><td style="{font}font-size:12px;line-height:18px;color:#4f6b80;padding:0 28px 24px">{escape(sources)}</td></tr>' if sources else ''
    html=f'''<!doctype html><html lang="en"><body style="margin:0;padding:0;background:#eef4fa"><table role="presentation" width="100%" cellpadding="0" cellspacing="0" bgcolor="#eef4fa"><tr><td align="center" style="padding:24px 12px">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" bgcolor="#ffffff" style="width:100%;max-width:600px;background:#ffffff">
<tr><td style="padding:20px 28px 16px"><img src="cid:logo" width="160" height="76" alt="Teleminds Infotech" style="display:block;border:0;width:160px;height:76px"></td></tr>
<tr><td bgcolor="#0d2a42" style="{font}background:#0d2a42;padding:22px 28px;border-bottom:4px solid #2563eb"><div style="font-size:13px;line-height:19px;color:#b9d3e8">New website enquiry</div><div style="font-size:21px;line-height:28px;font-weight:bold;color:#ffffff">{topic}</div></td></tr>
<tr><td style="padding:16px 28px 0"><table role="presentation" width="100%" cellpadding="0" cellspacing="0">{cells}</table></td></tr>
<tr><td style="{font}padding:22px 28px 0"><div style="font-size:14px;line-height:21px;color:#4f6b80;padding-bottom:6px">Message</div><div style="font-size:15px;line-height:23px;color:#0d2a42">{body}</div></td></tr>
<tr><td style="padding:24px 28px"><table role="presentation" cellpadding="0" cellspacing="0"><tr><td bgcolor="#2563eb" style="background:#2563eb;padding:11px 20px"><a href="mailto:{escape(address)}" style="{font}font-size:14px;font-weight:bold;color:#ffffff;text-decoration:none">Reply to {escape(name)}</a></td></tr></table></td></tr>
{footer}</table></td></tr></table></body></html>'''
    return subject,text,html

def post(url, payload):
    with urlopen(Request(url, data=json.dumps(payload).encode(), headers={'Content-Type':'application/json'}), timeout=12) as response:
        return json.load(response)

def send_mail(to, reply_to, subject, text, html=None):
    """Send through the company mail server: port 465 uses TLS from the start, any other port upgrades with STARTTLS.

    The mail server has a private certificate that normal checks refuse. SMTP_CERT_SHA256 names the one
    certificate to trust; without it the normal checks apply. Either way it is checked before the password is sent."""
    user=os.environ['SMTP_USER'];host=os.environ['SMTP_HOST'];port=int(os.environ.get('SMTP_PORT') or 587)
    pin=(os.environ.get('SMTP_CERT_SHA256') or '').replace(':','').strip().lower()
    message=EmailMessage()
    message['From']=formataddr((os.environ.get('SMTP_FROM_NAME') or 'Teleminds website',os.environ.get('SMTP_FROM_EMAIL') or user))
    message['To']=to;message['Reply-To']=reply_to;message['Subject']=subject
    message.set_content(text)
    if html:
        message.add_alternative(html,subtype='html')
        message.get_payload()[1].add_related(LOGO,'image','png',cid='<logo>',filename='teleminds-logo.png',disposition='inline')
    context=ssl.create_default_context()
    if pin:context.check_hostname=False;context.verify_mode=ssl.CERT_NONE
    with (smtplib.SMTP_SSL(host,port,timeout=15,context=context) if port==465 else smtplib.SMTP(host,port,timeout=15)) as server:
        if port!=465:server.starttls(context=context)
        if pin and hashlib.sha256(server.sock.getpeercert(binary_form=True)).hexdigest()!=pin:
            raise ssl.SSLError('mail server certificate is not the expected one')
        server.login(user,os.environ['SMTP_PASS'])
        server.send_message(message)

def process(data, ip, origin):
    if not isinstance(data,dict): return 400, {'error':'Invalid enquiry.'}
    if data.get('fax'): return 400, {'error':'Invalid enquiry.'}
    mode=data.get('enquiry')
    if mode not in TEAMS: return 400, {'error':'Choose an enquiry type.'}
    for key in ('name','email','company','country','message'):
        if not isinstance(data.get(key),str) or not data[key].strip() or len(data[key])>(5000 if key=='message' else 200):
            return 400, {'error':'Please complete all required fields.'}
    if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',data['email']) or data.get('consent') is not True:
        return 400, {'error':'Enter a valid email and agree to contact about your enquiry.'}
    choices={'teamSize':['1–10','11–50','51–200','200+'],'start':['ASAP','1–3 months','3+ months'],'partnership':['Referral','Reseller','Technology'],'need':['Security overview','ISO 9001 certificate','Due-diligence questionnaire'],'nda':['Yes','No']}
    for key,values in choices.items():
        if key in data and (not isinstance(data[key],str) or (data[key] and data[key] not in values)):
            return 400, {'error':'Choose a valid option.'}
    for key in ('phone','website'):
        if key in data and (not isinstance(data[key],str) or len(data[key])>200):return 400, {'error':'Invalid contact details.'}
    services=data.get('services',[])
    if not isinstance(services,list) or len(services)>7 or any(not isinstance(x,str) or x not in ['customer-acquisition','customer-experience','back-office','recruitment','dedicated-teams','technology','ai-coaching'] for x in services):
        return 400, {'error':'Choose valid services.'}
    token=data.get('cf-turnstile-response','')
    if not isinstance(token,str) or not 1<=len(token)<=2048: return 400, {'error':'Please complete the security check.'}
    required=['TURNSTILE_SECRET_KEY','SMTP_HOST','SMTP_USER','SMTP_PASS']
    if any(not os.environ.get(k) for k in required): return 503, {'error':'Online enquiries are unavailable. Please call one of our offices.'}
    allowed=(os.environ.get('ENQUIRY_ALLOWED_ORIGINS') or ORIGINS).split(',')
    if origin not in allowed or not ip: return 403, {'error':'This request is not allowed.'}
    verification=post('https://challenges.cloudflare.com/turnstile/v0/siteverify',{'secret':os.environ['TURNSTILE_SECRET_KEY'],'response':token,'remoteip':ip})
    if not verification.get('success') or verification.get('action')!='enquiry' or verification.get('hostname')!=urlparse(origin).hostname:
        return 400, {'error':'The security check expired. Please try again.'}
    # Only recognised fields are delivered. Routing never comes from the browser.
    keys=['name','email','phone','company','country','message']+{'partner':['services','teamSize','start'],'alliance':['partnership','website'],'trust':['need','nda'],'general':[]}[mode]
    clean={k:data[k] for k in keys if k in data}
    attribution=data.get('attribution',{})
    if isinstance(attribution,dict):clean['attribution']={k:str(attribution.get(k,''))[:200] for k in ['utm_source','utm_medium','utm_campaign','utm_term','utm_content','cta']}
    send_mail(os.environ.get('ENQUIRY_TO_'+mode.upper()) or INBOX,data['email'],*compose(mode,clean))
    return 200, {'message':f"Thank you, {data['name'].split()[0]}. Your enquiry has reached our {TEAMS[mode]} team."}

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=16000: return self.respond(413,{'error':'Enquiry is too large.'})
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.respond(415,{'error':'Use JSON.'})
            data=json.loads(self.rfile.read(length))
            # Vercel overwrites x-vercel-forwarded-for at its trusted edge.
            ip=self.headers.get('x-vercel-forwarded-for','').split(',')[0].strip()
            code,body=process(data,ip,self.headers.get('Origin',''))
        except (ValueError,TypeError):code,body=400,{'error':'Invalid enquiry.'}
        except Exception:code,body=503,{'error':'Your enquiry could not be sent. Please try again or call an office.'}
        self.respond(code,body)
    def respond(self,code,body):
        self.send_response(code);self.send_header('Content-Type','application/json');self.send_header('Cache-Control','no-store');self.end_headers();self.wfile.write(json.dumps(body).encode())
