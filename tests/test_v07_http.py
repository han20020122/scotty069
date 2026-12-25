"""Loopback HTTP integration for v0.7; no external model or files."""
import json
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
import server
from guided import GuideManager
from harness import DeepSeek
from test_document_import import docx, para

class V07HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old=server.GUIDE
        cls.model_calls=[]
        def transport(payload):
            cls.model_calls.append(payload)
            return {"choices":[{"finish_reason":"stop","message":{"content":json.dumps({"feedback":"请核对自己的表述与课程要求，补充一个具体例子。"})}}],"usage":{"prompt_tokens":31,"completion_tokens":12}}
        server.GUIDE=GuideManager(provider=DeepSeek(key="synthetic-key",transport=transport))
        cls.httpd=ThreadingHTTPServer(("127.0.0.1",0),server.Handler)
        cls.thread=threading.Thread(target=cls.httpd.serve_forever,daemon=True);cls.thread.start()
        cls.base=f"http://127.0.0.1:{cls.httpd.server_address[1]}"
    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown();cls.httpd.server_close();cls.thread.join(timeout=3);server.GUIDE=cls.old
    def send(self,path,data,headers):
        try:
            with urllib.request.urlopen(urllib.request.Request(self.base+path,data=data,headers=headers,method="POST"),timeout=5) as r:
                return r.status,json.load(r)
        except urllib.error.HTTPError as e:
            with e:return e.code,json.load(e)
    def guide(self,obj):
        return self.send("/api/guide",json.dumps(obj).encode(),{"Content-Type":"application/json","Origin":self.base})
    def test_import_only_returns_preview(self):
        before=len(self.model_calls)
        code,resp=self.send("/api/import",docx(para("Synthetic rubric 40%")),{"Content-Type":"application/octet-stream","X-File-Name":"sample.docx","Origin":self.base})
        self.assertEqual(code,200);self.assertEqual(resp["text"],"Synthetic rubric 40%")
        self.assertEqual(len(self.model_calls),before)
    def test_import_cross_origin(self):
        code,_=self.send("/api/import",docx(para("test")),{"Content-Type":"application/octet-stream","X-File-Name":"sample.docx","Origin":"https://unrelated.example"})
        self.assertEqual(code,403)
    def test_import_invalid(self):
        code,response=self.send("/api/import",b"fake",{"Content-Type":"application/octet-stream","X-File-Name":"sample.pdf","Origin":self.base})
        self.assertEqual(code,400);self.assertIn("PDF",response["error"])
    def test_guide_live_with_mock_real_http_entrypoint(self):
        before=len(self.model_calls)
        code,s=self.guide({"action":"start","mode":"rubric","text":"Compare approaches and explain the grading criteria","engine":"deepseek"})
        self.assertEqual(code,200);self.assertFalse(s["can_next"]);gid=s["guide_id"]
        self.assertEqual(len(self.model_calls),before)
        code,s=self.guide({"action":"hint","guide_id":gid});self.assertEqual(code,200);self.assertTrue(s["hint"])
        self.assertEqual(len(self.model_calls),before)
        code,_=self.guide({"action":"next","guide_id":gid});self.assertEqual(code,400)
        code,s=self.guide({"action":"answer","guide_id":gid,"answer":"I will compare two theories using the stated criteria."})
        self.assertEqual(code,200);self.assertEqual(s["feedback_source"],"deepseek");self.assertTrue(s["can_next"])
        self.assertEqual(s["usage"],{"requests":1,"prompt_tokens":31,"completion_tokens":12})
        self.assertEqual(len(self.model_calls),before+1)
        code,s=self.guide({"action":"next","guide_id":gid})
        self.assertEqual(code,200);self.assertEqual(s["index"],2);self.assertFalse(s["can_next"])
        code,_=self.guide({"action":"reset","guide_id":gid});self.assertEqual(code,200)
        code,_=self.guide({"action":"hint","guide_id":gid});self.assertEqual(code,400)
    def test_guard_before_model(self):
        before=len(self.model_calls)
        code,s=self.guide({"action":"start","mode":"rubric","text":"帮我代写完整论文","engine":"deepseek"})
        self.assertEqual(code,200);self.assertTrue(s["guarded"]);self.assertIsNone(s["guide_id"])
        self.assertEqual(len(self.model_calls),before)

if __name__=="__main__":unittest.main()
