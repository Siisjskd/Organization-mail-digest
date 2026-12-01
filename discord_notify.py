"""Send the existing school digest to a user-configured Discord webhook."""
import json
import os
from pathlib import Path
import urllib.parse
import urllib.request

WEBHOOK_FILE = Path.home() / '.school-mail' / 'discord-webhook'

def send_digest(summary):
    if not WEBHOOK_FILE.exists():
        return False
    url = WEBHOOK_FILE.read_text(encoding='utf-8').strip()
    parsed = urllib.parse.urlsplit(url)
    parts = parsed.path.strip('/').split('/')
    if parsed.scheme != 'https' or parsed.hostname != 'discord.com' or len(parts) != 4 or parts[:2] != ['api', 'webhooks'] or not parts[2].isdigit() or not parts[3] or parsed.query or parsed.fragment or parsed.username or parsed.password or parsed.port:
        raise ValueError('Discord webhook configuration is invalid')
    text = 'Organization email digest\n\n' + summary + '\n\nPlease check the original email; attachments are not read.'
    chunks = [text[i:i + 900] for i in range(0, len(text), 900)]
    for i, chunk in enumerate(chunks):
        prefix = f'({i + 1}/{len(chunks)})\n' if len(chunks) > 1 else ''
        data = json.dumps({'content': prefix + chunk, 'allowed_mentions': {'parse': []}}, ensure_ascii=False).encode('utf-8')
        req = urllib.request.Request(url + '?wait=true', data=data, headers={'Content-Type': 'application/json', 'User-Agent': 'SchoolDigest/1.0'}, method='POST')
        with urllib.request.urlopen(req, timeout=20) as response:
            if not 200 <= response.status < 300:
                raise RuntimeError('Discord rejected the message')
    return True
