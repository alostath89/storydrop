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

if __name__=="__main__":unittest.main()
