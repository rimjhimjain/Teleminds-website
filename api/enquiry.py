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
# assets/brand/logo-reversed.svg on the banner colour as a 208px PNG (mail apps do not show SVG). It travels inside the email, so it shows without loading remote images.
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
<tr><td bgcolor="#0d2a42" style="{font}background:#0d2a42;padding:22px 28px;border-bottom:4px solid #2563eb"><table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr><td valign="middle" style="{font}"><div style="font-size:13px;line-height:19px;color:#b9d3e8">New website enquiry</div><div style="font-size:21px;line-height:28px;font-weight:bold;color:#ffffff">{topic}</div></td><td width="120" align="right" valign="middle"><img src="cid:logo" width="104" height="50" alt="Teleminds Infotech" style="display:block;border:0;width:104px;height:50px"></td></tr></table></td></tr>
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
