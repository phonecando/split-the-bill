import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from splitbill.server import Handler, even_reply, items_reply


class RepliesTest(unittest.TestCase):
    def test_even_reply(self):
        reply = even_reply({"total": ["90"], "people": ["3"]})
        self.assertEqual(reply["bill"], "$90.00")
        self.assertEqual(reply["shares"], ["$30.00"] * 3)

    def test_even_reply_needs_a_total(self):
        with self.assertRaises(ValueError):
            even_reply({"people": ["3"]})

    def test_items_reply(self):
        reply = items_reply({"people": 2, "items": [{"price": 12, "eaters": [0]}, {"price": 8, "eaters": [1]}]})
        self.assertEqual(reply["shares_cents"], [1200, 800])
        self.assertEqual(reply["bill_cents"], 2000)


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def test_page(self):
        with urlopen(self.base + "/") as page:
            self.assertIn(b"Split the bill", page.read())

    def test_split_api(self):
        with urlopen(self.base + "/api/split?total=80&people=4&tip=20") as reply:
            self.assertEqual(json.load(reply)["shares"], ["$24.00"] * 4)

    def test_items_api(self):
        body = json.dumps({"people": 2, "items": [{"price": 10}]}).encode()
        request = Request(self.base + "/api/items", body, {"Content-Type": "application/json"})
        with urlopen(request) as reply:
            self.assertEqual(json.load(reply)["shares"], ["$5.00", "$5.00"])

    def test_bad_request(self):
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.base + "/api/split?people=3")
        self.assertEqual(caught.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
