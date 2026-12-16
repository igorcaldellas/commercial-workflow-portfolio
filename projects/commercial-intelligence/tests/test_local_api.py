import json
import sys
import threading
import unittest
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from local_api import Handler

class AdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server=ThreadingHTTPServer(('127.0.0.1',8766),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join()
    def request(self,payload,origin=None):
        headers={'Content-Type':'application/json'}
        if origin:headers['Origin']=origin
        return urlopen(Request('http://127.0.0.1:8766/run',data=json.dumps(payload).encode(),headers=headers),timeout=10)
    def test_real_http_to_python_pipeline(self):
        with self.request({'dataset':'synthetic-v1'}) as response:
            data=json.load(response)
        self.assertTrue(data['ok']);self.assertTrue(data['metrics']['synthetic'])
        self.assertEqual(data['metrics']['messages_sent'],0)
        self.assertEqual(data['metrics']['deals'],50)
        self.assertEqual(data['efficiency']['counts']['review'],4)
        self.assertFalse(data['efficiency']['may_send'])
        self.assertTrue(data['session']['synthetic'])
        self.assertFalse(data['session']['may_send'])
        self.assertEqual(data['session']['summary']['unique_events'],3)
        self.assertEqual(data['session']['summary']['urgent_pauses'],2)
        self.assertEqual(data['session']['summary']['omitted'],1)
        self.assertNotIn('details',data['session'])
        self.assertTrue(data['consultative']['synthetic'])
        self.assertEqual(len(data['consultative']['improvements']),6)
        self.assertEqual(data['consultative']['writes'],0)
        self.assertFalse(data['consultative']['may_send'])
    def test_disallows_arbitrary_input_and_browser_origins(self):
        for payload,origin,expected in [({'dataset':'live'},None,400),({'dataset':'synthetic-v1'},'https://example.com',403),({'dataset':'synthetic-v1','path':'anything'},None,400)]:
            with self.assertRaises(HTTPError) as error:self.request(payload,origin)
            self.assertEqual(error.exception.code,expected)

if __name__=='__main__':unittest.main()
