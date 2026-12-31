"""Vercel enquiry endpoint: Turnstile, shared rate limit, server-owned routing."""
import hashlib
import hmac
import json
import os
import re
from http.server import BaseHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.parse import urlparse

TEAMS = {'partner':'partnerships', 'alliance':'business partnerships', 'trust':'security and quality', 'general':'enquiries'}

# Every enquiry type goes to one inbox. Set ENQUIRY_TO_<TYPE> in Vercel to send one type elsewhere.
INBOX = 'info@telemindsinfotech.com'
SENDER = 'Teleminds website <website@telemindsinfotech.com>'
ORIGINS = 'https://www.telemindsinfotech.com,https://www2.telemindsinfotech.com'

def post(url, payload, token=None):
    headers={'Content-Type':'application/json'}
    if token: headers['Authorization']='Bearer '+token
    with urlopen(Request(url, data=json.dumps(payload).encode(), headers=headers), timeout=12) as response:
        return json.load(response)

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
    required=['TURNSTILE_SECRET_KEY','UPSTASH_REDIS_REST_URL','UPSTASH_REDIS_REST_TOKEN','RATE_LIMIT_SALT','RESEND_API_KEY']
    if any(not os.environ.get(k) for k in required): return 503, {'error':'Online enquiries are unavailable. Please call one of our offices.'}
    allowed=(os.environ.get('ENQUIRY_ALLOWED_ORIGINS') or ORIGINS).split(',')
    if origin not in allowed or not ip: return 403, {'error':'This request is not allowed.'}
    bucket=hmac.new(os.environ['RATE_LIMIT_SALT'].encode(),ip.encode(),hashlib.sha256).hexdigest()
    rate=post(os.environ['UPSTASH_REDIS_REST_URL'],['EVAL',"local n=redis.call('INCR',KEYS[1]); if n==1 then redis.call('EXPIRE',KEYS[1],600) end; return n",1,'enquiry:'+bucket],os.environ['UPSTASH_REDIS_REST_TOKEN'])
    if not isinstance(rate.get('result'),int): raise RuntimeError('Rate limiter unavailable')
    if rate['result']>5: return 429, {'error':'Too many attempts. Please try again in ten minutes.'}
    verification=post('https://challenges.cloudflare.com/turnstile/v0/siteverify',{'secret':os.environ['TURNSTILE_SECRET_KEY'],'response':token,'remoteip':ip})
    if not verification.get('success') or verification.get('action')!='enquiry' or verification.get('hostname')!=urlparse(origin).hostname:
        return 400, {'error':'The security check expired. Please try again.'}
    # Only recognised fields are delivered. Routing never comes from the browser.
    keys=['name','email','phone','company','country','message']+{'partner':['services','teamSize','start'],'alliance':['partnership','website'],'trust':['need','nda'],'general':[]}[mode]
    clean={k:data[k] for k in keys if k in data}
    attribution=data.get('attribution',{})
    if isinstance(attribution,dict):clean['attribution']={k:str(attribution.get(k,''))[:200] for k in ['utm_source','utm_medium','utm_campaign','utm_term','utm_content','cta']}
    sent=post('https://api.resend.com/emails',{'from':os.environ.get('ENQUIRY_FROM') or SENDER,'to':[os.environ.get('ENQUIRY_TO_'+mode.upper()) or INBOX],'reply_to':data['email'],'subject':'Website enquiry: '+mode,'text':json.dumps(clean,ensure_ascii=False,indent=2)},os.environ['RESEND_API_KEY'])
    if not sent.get('id'):raise RuntimeError('Delivery failed')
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
