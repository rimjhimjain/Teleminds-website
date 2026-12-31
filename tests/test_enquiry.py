import unittest
from unittest.mock import patch
from api.enquiry import process

class EnquiryTests(unittest.TestCase):
 def setUp(self):
  self.data={'enquiry':'partner','name':'Test Person','email':'person@example.test','company':'Test','country':'Australia','message':'Test only','consent':True,'cf-turnstile-response':'test-token'}
  self.env={k:'test' for k in ['TURNSTILE_SECRET_KEY','UPSTASH_REDIS_REST_URL','UPSTASH_REDIS_REST_TOKEN','RATE_LIMIT_SALT','RESEND_API_KEY','ENQUIRY_FROM','ENQUIRY_TO_PARTNER']}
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
  post.side_effect=[{'result':1},{'success':False}]
  with patch.dict('os.environ',self.env,clear=True):self.assertEqual(self.call()[0],400)
  self.assertEqual(post.call_count,2)
 @patch('api.enquiry.post')
 def test_rate_limited_before_verification(self,post):
  post.return_value={'result':6}
  with patch.dict('os.environ',self.env,clear=True):self.assertEqual(self.call()[0],429)
  self.assertEqual(post.call_count,1)
 @patch('api.enquiry.post')
 def test_wrong_hostname_never_delivers(self,post):
  post.side_effect=[{'result':1},{'success':True,'action':'enquiry','hostname':'evil.test'}]
  with patch.dict('os.environ',self.env,clear=True):self.assertEqual(self.call()[0],400)
  self.assertEqual(post.call_count,2)
 @patch('api.enquiry.post')
 def test_success_uses_server_owned_recipient(self,post):
  self.data['recipient']='evil@example.test'
  post.side_effect=[{'result':1},{'success':True,'action':'enquiry','hostname':'www2.telemindsinfotech.com'},{'id':'test-id'}]
  with patch.dict('os.environ',self.env,clear=True):
   code,body=self.call();self.assertEqual(code,200);self.assertIn('Test',body['message'])
  self.assertEqual(post.call_args.args[1]['to'],['test']);self.assertNotIn('evil',post.call_args.args[1]['text'])
 @patch('api.enquiry.post')
 def test_every_type_goes_to_the_info_inbox_by_default(self,post):
  env={k:v for k,v in self.env.items() if not k.startswith('ENQUIRY_')}
  for mode in ('partner','alliance','trust','general'):
   for site in ('www','www2'):
    self.data['enquiry']=mode
    post.side_effect=[{'result':1},{'success':True,'action':'enquiry','hostname':site+'.telemindsinfotech.com'},{'id':'test-id'}]
    with patch.dict('os.environ',env,clear=True):self.assertEqual(process(self.data,'192.0.2.1','https://'+site+'.telemindsinfotech.com')[0],200)
    self.assertEqual(post.call_args.args[1]['to'],['info@telemindsinfotech.com'])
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
