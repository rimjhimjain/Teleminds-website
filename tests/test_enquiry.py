import hashlib
import ssl
import unittest
from unittest.mock import patch
from api.enquiry import compose, process, send_mail

class EnquiryTests(unittest.TestCase):
 def setUp(self):
  self.data={'enquiry':'partner','name':'Test Person','email':'person@example.test','company':'Test','country':'Australia','message':'Test only','consent':True,'cf-turnstile-response':'test-token'}
  self.env={k:'test' for k in ['TURNSTILE_SECRET_KEY','SMTP_HOST','SMTP_USER','SMTP_PASS','ENQUIRY_FROM','ENQUIRY_TO_PARTNER']}
  self.env['ENQUIRY_ALLOWED_ORIGINS']='https://www2.telemindsinfotech.com'
 def call(self):return process(self.data,'192.0.2.1','https://www2.telemindsinfotech.com')
 def test_missing_configuration_fails_closed(self):
  with patch.dict('os.environ',{},clear=True):self.assertEqual(self.call()[0],503)
 def test_honeypot_rejected(self):
  self.data['fax']='bot';self.assertEqual(self.call()[0],400)
 def test_consent_required(self):
  self.data['consent']=False;self.assertEqual(self.call()[0],400)
 def test_invalid_email(self):
  self.data['email']='not-an-email';self.assertEqual(self.call()[0],400)
 @patch('api.enquiry.post')
 def test_invalid_token_never_delivers(self,post):
  post.side_effect=[{'success':False}]
  with patch.dict('os.environ',self.env,clear=True):self.assertEqual(self.call()[0],400)
  self.assertEqual(post.call_count,1)
 @patch('api.enquiry.post')
 def test_wrong_hostname_never_delivers(self,post):
  post.side_effect=[{'success':True,'action':'enquiry','hostname':'evil.test'}]
  with patch.dict('os.environ',self.env,clear=True):self.assertEqual(self.call()[0],400)
  self.assertEqual(post.call_count,1)
 @patch('api.enquiry.send_mail')
 @patch('api.enquiry.post')
 def test_success_uses_server_owned_recipient(self,post,send):
  self.data['recipient']='evil@example.test'
  post.return_value={'success':True,'action':'enquiry','hostname':'www2.telemindsinfotech.com'}
  with patch.dict('os.environ',self.env,clear=True):
   code,body=self.call();self.assertEqual(code,200);self.assertIn('Test',body['message'])
  self.assertEqual(send.call_args.args[:2],('test','person@example.test'));self.assertNotIn('evil',send.call_args.args[3])
 @patch('api.enquiry.send_mail')
 @patch('api.enquiry.post')
 def test_every_type_goes_to_the_info_inbox_by_default(self,post,send):
  env={k:v for k,v in self.env.items() if not k.startswith('ENQUIRY_')}
  for mode in ('partner','alliance','trust','general'):
   for site in ('www','www2'):
    self.data['enquiry']=mode
    post.return_value={'success':True,'action':'enquiry','hostname':site+'.telemindsinfotech.com'}
    with patch.dict('os.environ',env,clear=True):self.assertEqual(process(self.data,'192.0.2.1','https://'+site+'.telemindsinfotech.com')[0],200)
    self.assertEqual(send.call_args.args[0],'info@telemindsinfotech.com')
 def test_mail_is_encrypted_before_login_on_both_ports(self):
  for port,name in (('587','SMTP'),('465','SMTP_SSL')):
   with patch.dict('os.environ',{'SMTP_HOST':'mail.test','SMTP_PORT':port,'SMTP_USER':'web@example.test','SMTP_PASS':'pw'},clear=True),patch('api.enquiry.smtplib.'+name) as smtp:
    send_mail('to@example.test','from@example.test','Hi','Body – ok')
   server=smtp.return_value.__enter__.return_value;calls=[c[0] for c in server.method_calls]
   self.assertEqual(calls,['starttls','login','send_message'] if port=='587' else ['login','send_message'])
   message=server.send_message.call_args.args[0]
   self.assertEqual((message['To'],message['Reply-To'],message['From']),('to@example.test','from@example.test','Teleminds website <web@example.test>'))
 def test_password_only_goes_to_the_expected_certificate(self):
  for cert,sent in ((b'expected',True),(b'someone else',False)):
   env={'SMTP_HOST':'mail.test','SMTP_USER':'web@example.test','SMTP_PASS':'pw','SMTP_FROM_NAME':'Enquiries','SMTP_CERT_SHA256':hashlib.sha256(b'expected').hexdigest()}
   with patch.dict('os.environ',env,clear=True),patch('api.enquiry.smtplib.SMTP') as smtp:
    server=smtp.return_value.__enter__.return_value;server.sock.getpeercert.return_value=cert
    if sent:
     send_mail('to@example.test','from@example.test','Hi','Body');self.assertEqual(server.send_message.call_args.args[0]['From'],'Enquiries <web@example.test>')
    else:
     with self.assertRaises(ssl.SSLError):send_mail('to@example.test','from@example.test','Hi','Body')
   self.assertEqual(server.login.called,sent)
 def test_email_is_readable_and_safe(self):
  subject,text,html=compose('partner',{'name':'Ann\nBcc: x@evil.test','email':'ann@example.test','phone':'','company':'<b>Co</b>','country':'India','message':'Line one\nLine two <script>','services':['back-office','ai-coaching'],'attribution':{'cta':'Partner With Us','utm_source':''}})
  self.assertNotIn('\n',subject);self.assertIn('Work with Teleminds',subject)
  self.assertIn('Services: Back Office Operations, AI-Assisted Coaching',text);self.assertIn('Line one\nLine two',text)
  for part in (text,html):self.assertNotIn('Phone',part);self.assertNotIn('utm_',part);self.assertIn('Partner With Us',part)
  self.assertNotIn('<script>',html);self.assertNotIn('<b>Co',html);self.assertIn('Line one<br>Line two',html)
 def test_logo_travels_inside_the_email(self):
  html=compose('general',{'name':'Ann','email':'a@example.test','company':'Co','country':'India','message':'Hi'})[2]
  with patch.dict('os.environ',{'SMTP_HOST':'mail.test','SMTP_USER':'web@example.test','SMTP_PASS':'pw'},clear=True),patch('api.enquiry.smtplib.SMTP') as smtp:
   send_mail('to@example.test','a@example.test','Hi','Text',html)
  message=smtp.return_value.__enter__.return_value.send_message.call_args.args[0]
  self.assertEqual([p.get_content_type() for p in message.walk()],['multipart/alternative','text/plain','multipart/related','text/html','image/png'])
  image=list(message.walk())[-1];self.assertEqual(image['Content-ID'],'<logo>');self.assertIn('cid:logo',html);self.assertTrue(image.get_content().startswith(b'\x89PNG'))
 @patch('api.enquiry.post')
 def test_wrong_origin_rejected(self,post):
  with patch.dict('os.environ',self.env,clear=True):self.assertEqual(process(self.data,'192.0.2.1','https://evil.test')[0],403)
  post.assert_not_called()
 @patch('api.enquiry.post')
 def test_invalid_optional_field_rejected(self,post):
  self.data['services']={'invalid':'shape'}
  with patch.dict('os.environ',self.env,clear=True):self.assertEqual(self.call()[0],400)
  post.assert_not_called()
if __name__=='__main__':unittest.main()
