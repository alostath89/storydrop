import json
import os
import threading
import unittest
import urllib.request
import urllib.error
from unittest.mock import patch
from http.server import ThreadingHTTPServer
import app

class RoutingTests(unittest.TestCase):
    def test_service_ids(self):
        cases = {
            "@Example": "instagram-story",
            "https://www.instagram.com/example/?igsh=123": "instagram-story",
            "https://instagram.com/stories/example/12345/": "instagram-story",
            "https://instagram.com/stories/highlights/12345/": "instagram-highlight",
            "https://instagram.com/reel/AbC_123/": "instagram",
            "https://instagram.com/p/AbC_123/": "instagram",
            "https://www.tiktok.com/@example/video/12345": "tiktok",
            "https://twitter.com/example/status/12345": "x",
            "https://www.pinterest.com/pin/12345/": "pinterest",
            "https://pin.it/AbC123": "pinterest",
            "https://t.me/example/123": "telegram",
        }
        for value, service in cases.items():
            with self.subTest(value=value):
                self.assertEqual(app.normalize_target(value)[0], service)
    def test_reject_unsupported(self):
        for value in ("https://instagram.com.evil.example/reel/AbC/",
                      "https://evil.example/a", "file:///etc/passwd",
                      "https://instagram.com@evil.example/reel/x/",
                      "https://instagram.com:444/reel/x/",
                      "https://www.instagram.com/../reel/x/",
                      "https://www.instagram.com/explore/",
                      "https://t.me/+private/123"):
            with self.subTest(value=value):
                self.assertIsNone(app.normalize_target(value))
    def test_normalize_tracking(self):
        self.assertEqual(app.normalize_target("https://instagram.com/reel/ABC/?igsh=123")[1],
                         "https://www.instagram.com/reel/ABC/")

class BudgetTests(unittest.TestCase):
    def test_reservation_and_settlement(self):
        with patch.multiple(app, DAILY_CREDIT_CAP=10, budget_day="", budget_spent=0, budget_reserved=0):
            self.assertEqual(app.reserve_budget(2,20),5)
            self.assertEqual(app.reserve_budget(1,1),0)
            app.settle_budget(10,4)
            self.assertEqual(app.reserve_budget(2,20),3)
            app.settle_budget(6,6)
            self.assertEqual(app.reserve_budget(1,1),0)
    def test_rate_limit(self):
        with patch.object(app,"rate_window",{}):
            for i in range(5): self.assertTrue(app.allow_request("127.0.0.1"))
            self.assertFalse(app.allow_request("127.0.0.1"))

class HandlerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),app.Handler)
        cls.url="http://127.0.0.1:"+str(cls.server.server_port)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def request(self,path,body=None):
        req=urllib.request.Request(self.url+path,
            data=None if body is None else json.dumps(body).encode(),
            headers={"Content-Type":"application/json"})
        try:
            with urllib.request.urlopen(req,timeout=5) as res:return res.status,res.read()
        except urllib.error.HTTPError as e:return e.code,e.read()
    def test_legacy_route_blocked(self):
        with patch.object(app,"provider_payload") as upstream:
            self.assertEqual(self.request("/api/stories?username=example")[0],405)
            upstream.assert_not_called()
    def test_fail_closed_without_keys(self):
        with patch.dict(os.environ,{"TURNSTILE_SITE_KEY":"","TURNSTILE_SECRET_KEY":"","TURNSTILE_HOSTNAME":""}),patch.object(app,"rate_window",{}),patch.object(app,"provider_payload") as upstream:
            self.assertEqual(self.request("/api/resolve",{"value":"example","token":"invalid"})[0],503)
            upstream.assert_not_called()
    def test_invalid_human_token(self):
        with patch.dict(os.environ,{"TURNSTILE_SITE_KEY":"site","TURNSTILE_SECRET_KEY":"secret","TURNSTILE_HOSTNAME":"example.test"}),patch.object(app,"rate_window",{}),patch.object(app,"verify_human",return_value=False),patch.object(app,"provider_payload") as upstream:
            self.assertEqual(self.request("/api/resolve",{"value":"example","token":"invalid"})[0],403)
            upstream.assert_not_called()
    def test_valid_mocked_token_and_cached_result(self):
        with patch.dict(os.environ,{"TURNSTILE_SITE_KEY":"site","TURNSTILE_SECRET_KEY":"secret","TURNSTILE_HOSTNAME":"example.test"}),patch.object(app,"rate_window",{}),patch.object(app,"verify_human",return_value=True),patch.object(app,"lookup_cache",{}),patch.multiple(app, DAILY_CREDIT_CAP=100, budget_day="", budget_spent=0,budget_reserved=0),patch.object(app,"provider_payload",return_value={"ok":True,"service":"instagram","items":[],"credits_used":0}) as upstream:
            for i in range(2): self.assertEqual(self.request("/api/resolve",{"value":"https://instagram.com/reel/ABC/","token":"mock"})[0],200)
            self.assertEqual(upstream.call_count,1)

class SEOTests(unittest.TestCase):
    def test_preview_noindex_and_no_sitemap_urls(self):
        import seo
        with patch.dict(os.environ,{"PUBLIC_ORIGIN":"https://storydrop-v2-preview.onrender.com","SEO_INDEX_ENABLED":"true"}):
            self.assertFalse(seo.index_enabled())
            self.assertIn('name="robots" content="noindex,follow"',seo.render(app.PAGE,"/"))
            self.assertNotIn("<loc>",seo.sitemap())
            self.assertIn("Allow: /",seo.robots())
    def test_public_routes(self):
        import seo
        from xml.etree import ElementTree as ET
        with patch.dict(os.environ,{"PUBLIC_ORIGIN":"https://storydrop.example","SEO_INDEX_ENABLED":"true"}):
            self.assertTrue(seo.index_enabled())
            titles=set()
            for path in seo.ROUTES:
                html=seo.render(app.PAGE,path)
                self.assertIn('rel="canonical" href="https://storydrop.example'+path+'"',html)
                self.assertIn('name="description"',html)
                self.assertIn('name="robots" content="index,follow',html)
                self.assertIn('application/ld+json',html)
                title=html.split('<title>',1)[1].split('</title>',1)[0]
                self.assertNotIn(title,titles);titles.add(title)
            for path,service in seo.SERVICES.items():
                html=seo.render(app.PAGE,path)
                self.assertIn('<h1>'+service[1],html)
                self.assertIn(service[4],html)
                self.assertIn('href="'+path+'"',seo.render(app.PAGE,"/"))
            self.assertEqual(len(ET.fromstring(seo.sitemap())),len(seo.ROUTES))
            self.assertIn("Disallow: /api/",seo.robots())
            self.assertIsNone(seo.render(app.PAGE,"/missing"))

class EnglishTests(unittest.TestCase):
    def test_full_ui_translated(self):
        import i18n,seo,re
        html=i18n.page_en(app.PAGE)
        self.assertIsNone(re.search(r"[\u0600-\u06ff]",html))
        self.assertIn("lang=\"en\" dir=\"ltr\"",html)
        self.assertIn("'Accept-Language':'en'",html)
        self.assertIn("language:'en'",html)
        self.assertIn("How to copy a TikTok link",html)
        self.assertIn("Verification successful",html)
        self.assertIn("Download file",html)
        for route in seo.AR_ROUTES:
            english=seo.english_path(route)
            self.assertIn(english,seo.ROUTES)
            a=seo.render(app.PAGE,route)
            b=seo.render(app.PAGE,english)
            self.assertIn('hreflang="en" href="'+seo.origin()+english+'"',a)
            self.assertIn('hreflang="ar" href="'+seo.origin()+route+'"',b)
            self.assertIn('lang="en" dir="ltr"',b)
            self.assertIn('href="'+route+'" lang="ar"',b)
        self.assertIn('id="verification"',seo.render(app.PAGE,"/en"))
        self.assertIn('selectPlatform("TikTok");',seo.render(app.PAGE,"/en/tiktok"))
    def test_error_translation(self):
        import i18n
        self.assertEqual(i18n.response_en({"error":"التحقق الأمني غير مفعّل بعد"})["error"],"Human verification is not configured yet")
        self.assertEqual(i18n.response_en({"items":[{"error":"تعذر جلب ملف الوسائط"}]})["items"][0]["error"],"Could not retrieve the media file.")

if __name__=="__main__":unittest.main()
