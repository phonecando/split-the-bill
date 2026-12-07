"""The page and its API.

    python3 -m splitbill.server [port]      # then open http://localhost:8000

GET  /api/split?total=100&people=3&tax=0&tip=0   an even split
POST /api/items  {"people": 3, "items": [{"price": 12.5, "eaters": [0, 1]}],
                  "tax": 8.25, "tip": 18}         a split by what each had
"""

import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .money import dollars, to_cents
from .split import bill_total, by_items, even, with_extras

PAGE = Path(__file__).with_name("static") / "index.html"


def even_reply(query):
    """/api/split's answer for a parsed query string."""
    total = _one(query, "total")
    people = int(_one(query, "people", "1"))
    tax, tip = _one(query, "tax", "0"), _one(query, "tip", "0")
    bill = with_extras(to_cents(total), tax, tip)
    return _reply(bill, even(total, people, tax, tip))


def items_reply(body):
    """/api/items' answer for its JSON body."""
    items = [(item["price"], item.get("eaters", [])) for item in body["items"]]
    tax, tip = body.get("tax", 0), body.get("tip", 0)
    return _reply(bill_total(items, tax, tip), by_items(items, int(body["people"]), tax, tip))


def _reply(bill, shares):
    return {
        "bill": dollars(bill),
        "bill_cents": bill,
        "shares": [dollars(s) for s in shares],
        "shares_cents": shares,
    }


def _one(query, name, default=None):
    values = query.get(name)
    if values:
        return values[0]
    if default is None:
        raise ValueError(f"{name} is missing")
    return default


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        if url.path == "/":
            self._send(200, PAGE.read_bytes(), "text/html; charset=utf-8")
        elif url.path == "/api/split":
            self._json(lambda: even_reply(parse_qs(url.query)))
        else:
            self._send(404, b"not found", "text/plain")

    def do_POST(self):
        if urlparse(self.path).path != "/api/items":
            return self._send(404, b"not found", "text/plain")
        length = int(self.headers.get("Content-Length", 0))
        self._json(lambda: items_reply(json.loads(self.rfile.read(length))))

    def _json(self, answer):
        try:
            status, body = 200, answer()
        except (ValueError, KeyError, TypeError) as e:
            status, body = 400, {"error": str(e)}
        self._send(status, json.dumps(body).encode(), "application/json")

    def _send(self, status, body, kind):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    print(f"Split the bill on http://localhost:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
