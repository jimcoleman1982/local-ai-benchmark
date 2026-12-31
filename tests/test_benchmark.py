import http.server
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
import benchmark as b


class Tests(unittest.TestCase):
    def test_grading(self):
        self.assertTrue(b.check('{"y":1,"x":[1,2]}',{'x':[1,2],'y':1}))
        for text in ['true','1 extra','[1]','```1```']:
            self.assertFalse(b.check(text,1))

    def test_demo_is_offline(self):
        with patch('benchmark.request', side_effect=AssertionError('Network')):
            rows=b.run(['A','B'],list(b.CASES),1234,True)
        self.assertEqual(len(rows),12)
        self.assertEqual(set(r['result'] for r in rows),{'Pass','Miss'})

    def test_error_is_not_a_miss(self):
        with patch('benchmark.query',side_effect=RuntimeError):
            self.assertEqual(b.run(['A'],['Code'],1234)[0]['result'],'Error')

    def test_report(self):
        with tempfile.TemporaryDirectory() as d:
            p=b.report(b.run(['<test>'],['Code'],1234,True),True,Path(d))
            self.assertIn('&lt;test&gt;',p.read_text(encoding='utf8'))
            self.assertNotIn('answer',p.with_name('scores.json').read_text())

    def test_chat_request(self):
        posted=[]
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_POST(self):
                posted.append((self.path,json.loads(self.rfile.read(int(self.headers['Content-Length'])))))
                self.send_response(200)
                self.end_headers()
                self.wfile.write(json.dumps({'choices':[{'message':{'content':json.dumps(b.CASES['Chart'][1])}}]}).encode())
            def log_message(self,*a):pass
        with http.server.HTTPServer(('127.0.0.1',0),Handler) as server, patch.dict('os.environ',{'BENCH_LOCAL_TOKEN':''}):
            t=threading.Thread(target=server.handle_request,daemon=True)
            t.start()
            row=b.run(['sample'],['Chart'],server.server_port)[0]
            t.join(5)
        self.assertEqual(row['result'],'Pass')
        self.assertEqual(posted[0][0],'/v1/chat/completions')
        self.assertEqual(posted[0][1]['messages'][0]['content'][1]['type'],'image_url')
