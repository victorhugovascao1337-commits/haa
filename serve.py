# -*- coding: utf-8 -*-
"""Local server for the Havan snapshot.

Serves the static mirror and emulates the review API
(/havan_review/review/index) from JSON saved under reviews/<sku>/.
POST endpoints (analytics etc.) get an empty 200 so the console stays clean.
"""
import json
import os
import posixpath
import sys
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = 8734

EMPTY_REVIEWS = {"ratings": [], "summary": "", "items": []}


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))

    def send_json(self, obj_or_bytes, status=200):
        body = obj_or_bytes if isinstance(obj_or_bytes, bytes) else \
            json.dumps(obj_or_bytes, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = posixpath.normpath(parsed.path)

        if path == '/havan_review/review/index':
            qs = parse_qs(parsed.query)
            sku = qs.get('sku', [''])[0]
            page = qs.get('page', ['1'])[0]
            sort = qs.get('sort_order_criteria', ['SCORE'])[0].upper()
            has_media = qs.get('has_media', [''])[0] == 'true'
            name = f"{sort}{'_media' if has_media else ''}_p{page}.json"
            fp = os.path.join(ROOT, 'reviews', sku, name)
            if not os.path.exists(fp) and has_media:
                fp = os.path.join(ROOT, 'reviews', sku, f'{sort}_media_p1.json')
            if os.path.exists(fp):
                with open(fp, 'rb') as f:
                    return self.send_json(f.read())
            return self.send_json(EMPTY_REVIEWS)

        if path.startswith('/customer/section/load') or path.startswith('/amcookie/'):
            return self.send_json({})

        return super().do_GET()

    def do_POST(self):
        length = int(self.headers.get('Content-Length') or 0)
        if length:
            self.rfile.read(length)
        self.send_json({})


if __name__ == '__main__':
    server = ThreadingHTTPServer(('127.0.0.1', PORT), Handler)
    print(f'serving {ROOT} on http://localhost:{PORT}')
    server.serve_forever()
