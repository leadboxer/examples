#!/usr/bin/env python3
"""Run every lookup example and compare the answers.

    python3 tests/test_lookups.py          # against a local stand-in for the API: no key, no credits
    python3 tests/test_lookups.py --live   # IP and domain lookups against the live API, about 120 credits

With --live and LEADBOXER_TEST_EMAIL set, the email lookup also runs once (50 credits). The other people
lookups never run live here: they cost more, and the stand-in checks what the examples send.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

LOOKUPS = Path(__file__).resolve().parent.parent / 'lookups'
API = 'https://api.leadboxer.com'
RUN = {'curl': (['bash'], 'sh'), 'python': ([sys.executable], 'py'), 'typescript': (['node'], 'ts'), 'php': (['php'], 'php')}
JANE = 'https://www.linkedin.com/in/janedoe'

# example: (arguments, what the API must receive, what it answers, text that must be in the output)
CASES = {
    'ip': (['193.8.9.0'], ('GET', '/v1/ip-lookup', {'ip': '193.8.9.0'}),
           {'ipOrganization': 'Example Bank', 'ipDomain': 'example.com', 'ipUsageType': 'COM'}, 'Example Bank'),
    'domain': (['leadboxer.com'], ('GET', '/v1/domain-lookup', {'domain': 'leadboxer.com'}),
               {'organizationName': 'LeadBoxer', 'organizationIndustryName': 'Software Development'}, 'LeadBoxer'),
    'email': (['jane@example.com'], ('POST', '/v1/email-lookup', {'email': 'jane@example.com'}),
              {'fullName': 'Jane Doe', 'headline': 'Head of Marketing', 'location': 'Amsterdam'}, 'Jane Doe'),
    'persona': (['example.com', 'Head of Marketing'],
                ('POST', '/v1/persona-lookup', {'domain': 'example.com', 'jobTitles': ['Head of Marketing'], 'limit': 5}),
                {'total': 1, 'people': [{'fullName': 'Jane Doe', 'title': 'Head of Marketing', 'linkedinUrl': JANE}]}, 'Jane Doe'),
    'persona-email': ([JANE], ('POST', '/v1/persona-email-lookup', {'linkedinUrl': JANE}), {'email': 'jane@example.com'}, 'jane@example.com'),
}
LIVE = {'ip': 'group.bnpparibas', 'domain': 'LeadBoxer'}


class StandIn(BaseHTTPRequestHandler):
    seen, empty = [], False

    def reply(self, sent):
        path = urlparse(self.path).path
        self.seen.append((self.command, path, sent, self.headers.get('x-api-key')))
        answer = next((c[2] for c in CASES.values() if c[1][1] == path), {})
        body = json.dumps({'status': 404} if self.empty else answer).encode()
        self.send_response(404 if self.empty else 200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        self.reply({k: v[0] for k, v in parse_qs(urlparse(self.path).query).items()})

    def do_POST(self):
        self.reply(json.loads(self.rfile.read(int(self.headers['Content-Length']))))

    def log_message(self, *_):
        pass


def run(folder, language, example, args, env):
    command, extension = RUN[language]
    return subprocess.run([*command, str(folder / language / f'{example}-lookup.{extension}'), *args],
                          capture_output=True, text=True, timeout=60, env=env)


def main():
    failed = []

    def check(name, ok, detail=''):
        print(('ok    ' if ok else 'FAIL  ') + name + ('' if ok else f'\n      {detail}'))
        if not ok:
            failed.append(name)

    if '--live' in sys.argv:
        for language in RUN:
            for example, expected in LIVE.items():
                result = run(LOOKUPS, language, example, CASES[example][0], os.environ)
                check(f'live {language}/{example}', expected in result.stdout, (result.stdout + result.stderr)[:400])
        email = os.environ.get('LEADBOXER_TEST_EMAIL')
        if email:
            result = run(LOOKUPS, 'python', 'email', [email], os.environ)
            check('live python/email', result.returncode == 0, result.stderr[:400])
    else:
        server = ThreadingHTTPServer(('127.0.0.1', 0), StandIn)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        env = {**os.environ, 'LEADBOXER_API_KEY': 'test-key', 'NO_PROXY': '127.0.0.1', 'no_proxy': '127.0.0.1'}
        with tempfile.TemporaryDirectory() as temp:
            copy = Path(shutil.copytree(LOOKUPS, Path(temp) / 'lookups'))
            for file in copy.rglob('*'):
                if file.is_file() and file.suffix in ('.sh', '.py', '.ts', '.php'):
                    file.write_text(file.read_text().replace(API, f'http://127.0.0.1:{server.server_port}'))
            for language in RUN:
                for example, (args, request, _, expected) in CASES.items():
                    StandIn.seen.clear()
                    result = run(copy, language, example, args, env)
                    check(f'{language}/{example}', result.returncode == 0 and expected in result.stdout
                          and StandIn.seen == [(*request, 'test-key')], f'{StandIn.seen} {result.stdout}{result.stderr}'[:600])
                    if language != 'curl':
                        StandIn.empty = True
                        result = run(copy, language, example, args, env)
                        StandIn.empty = False
                        check(f'{language}/{example} finds nothing', result.returncode == 1 and 'Nothing was charged' in result.stderr,
                              result.stderr[:400])
        server.shutdown()

    print(f'\n{len(failed)} failed' if failed else '\nAll examples work.')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
