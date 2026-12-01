#!/usr/bin/env python3
"""Authorize Gmail read-only access and count a single user-specified label."""
import base64
import hashlib
import json
import os
import secrets
import sys
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

ROOT = Path.home() / '.school-mail'
CLIENT = ROOT / 'credentials.json'
SEND_MODE = '--authorize-send' in sys.argv[1:]
TOKEN = ROOT / ('token-send.json' if SEND_MODE else 'token.json')
REDIRECT = 'http://localhost:18765/'
SCOPE = 'https://www.googleapis.com/auth/gmail.readonly' + (' https://www.googleapis.com/auth/gmail.send' if SEND_MODE else '')

def post(url, fields):
    request = urllib.request.Request(url, data=urllib.parse.urlencode(fields).encode(),
        headers={'Content-Type': 'application/x-www-form-urlencoded'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)

def save_token(value):
    ROOT.mkdir(mode=0o700, exist_ok=True)
    temp = ROOT / 'token.json.tmp'
    fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        json.dump(value, stream)
    os.chmod(temp, 0o600)
    os.replace(temp, TOKEN)

def main():
    client = json.loads(CLIENT.read_text(encoding='utf-8'))['installed']
    auth = None
    if TOKEN.exists():
        stored = json.loads(TOKEN.read_text(encoding='utf-8'))
        if stored.get('refresh_token'):
            fresh = post(client['token_uri'], {'client_id':client['client_id'],
                'client_secret':client['client_secret'], 'refresh_token':stored['refresh_token'],
                'grant_type':'refresh_token'})
            fresh['refresh_token'] = stored['refresh_token']
            save_token(fresh)
            auth = fresh['access_token']
    if auth is None:
        state = secrets.token_urlsafe(24)
        verifier = secrets.token_urlsafe(48)
        challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()
        result = {}
        class Callback(BaseHTTPRequestHandler):
            def do_GET(self):
                values = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
                valid = values.get('state', [''])[0] == state and bool(values.get('code'))
                if valid:
                    result['code'] = values['code'][0]
                self.send_response(200 if valid else 400)
                self.send_header('Content-Type', 'text/plain; charset=utf-8')
                self.end_headers()
                self.wfile.write(('Authorization received. You can close this tab.' if valid else 'Authorization not completed.').encode())
            def log_message(self, *args):
                pass
        server = HTTPServer(('127.0.0.1', 18765), Callback)
        server.timeout = 300
        params = {'client_id':client['client_id'], 'redirect_uri':REDIRECT,
            'response_type':'code', 'scope':SCOPE, 'access_type':'offline',
            'prompt':'consent', 'state':state, 'code_challenge':challenge,
            'code_challenge_method':'S256'}
        print('Open this URL in your browser and authorize your Gmail account:', flush=True)
        print(client['auth_uri'] + '?' + urllib.parse.urlencode(params), flush=True)
        server.handle_request()
        server.server_close()
        if 'code' not in result:
            raise RuntimeError('No valid authorization received; run the program again.')
        fresh = post(client['token_uri'], {'code':result['code'], 'client_id':client['client_id'],
            'client_secret':client['client_secret'], 'redirect_uri':REDIRECT,
            'grant_type':'authorization_code', 'code_verifier':verifier})
        save_token(fresh)
        auth = fresh['access_token']
    request = urllib.request.Request('https://gmail.googleapis.com/gmail/v1/users/me/labels',
        headers={'Authorization': 'Bearer ' + auth})
    with urllib.request.urlopen(request, timeout=30) as response:
        labels = json.load(response).get('labels', [])
    target = next((x for x in labels if x.get('name') == 'Organization Mail'), None)
    if not target:
        print('Organization Mail label not found; check the signed-in Gmail account.')
        return 1
    url = 'https://gmail.googleapis.com/gmail/v1/users/me/labels/' + urllib.parse.quote(target['id'], safe='')
    request = urllib.request.Request(url, headers={'Authorization': 'Bearer ' + auth})
    with urllib.request.urlopen(request, timeout=30) as response:
        label = json.load(response)
    print('Connected. Messages with the Organization Mail label: ' + str(label.get('messagesTotal', 'unknown')))
    return 0

if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, urllib.error.URLError, RuntimeError) as exc:
        print('Connection failed: ' + str(exc), file=sys.stderr)
        sys.exit(1)
