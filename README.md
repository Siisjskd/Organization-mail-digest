# Organization Email Forwarding

A self-hosted email digest for forwarded organization mail. A Gmail filter labels forwarded messages, a scheduled Python script summarizes new messages with GitHub Copilot CLI, then delivers the digest by email and optionally Discord, and appends it to a Markdown note.

## How it works

1. Forward mail from your organization account to a personal Gmail account and apply the `Organization Mail` label using a Gmail filter. Follow your organization's forwarding and privacy policies.
2. A cron job runs at 07:30, 18:00 and 22:00 Asia/Hong_Kong time. Each run processes messages received since the last successful run; the first run looks back 24 hours.
3. The script filters some subscriptions, promotional messages and security notices. Filtering is imperfect: review your mailbox for missed messages.
4. Copilot CLI summarizes the selected messages. The digest is appended to a Markdown note, emailed to the account owner, and optionally sent to a Discord webhook.

## Files

- `school_digest.py`: Gmail retrieval, filtering, summarization, note and email delivery, and progress tracking.
- `gmail_label_check.py`: Gmail OAuth authorization and label check.
- `discord_notify.py`: optional Discord notification.
- `copilot_school_schedule.sh`: locked scheduler wrapper.
- `crontab.example`: example schedule.

## Setup

Requires Python 3.9+, Gmail API access, a Google OAuth desktop client, and a working GitHub Copilot CLI account. Copilot usage is subject to its own terms and limits.

1. Enable the Gmail API, configure OAuth and any needed test users, and save the desktop OAuth client JSON as `~/.school-mail/credentials.json`.
2. Put the Python files and wrapper in `~/.school-mail/`. Run `python3 ~/.school-mail/gmail_label_check.py --authorize-send` and authorize in your browser. On a headless server forward local port 18765 over SSH to the server's 127.0.0.1:18765. The requested OAuth scopes can read all Gmail and send mail; the label restriction is enforced by this program, not Google.
3. Install and sign in to Copilot CLI as the scheduled user, ensuring it works non-interactively.
4. The note path is `/srv/private-notes/data/organization-mail-digest.md`; the script assigns UID/GID 1000. Change `save_to_notes` to suit your setup and ensure the directory exists and is writable.
5. Optionally store a Discord webhook URL privately in `~/.school-mail/discord-webhook` with permissions 600.
6. Configure cron using `crontab.example`. The wrapper assumes the root home path; adjust paths if using another user.

## Limitations and privacy

Email content is sent to the service backing Copilot and summaries go to the configured email and Discord destinations. Process only mail you are permitted to share. Attachments are not read and summaries can be inaccurate: check the originals. More than 20 messages causes a run to fail without advancing the cursor. Failures and retries can result in repeated notifications. Timestamp-based tracking can miss older messages that arrive late or are labeled after a previous run.

Do not commit credentials, OAuth tokens, webhook URLs, state files, logs, emails, or private notes.
