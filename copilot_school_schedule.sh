#!/bin/sh
set -eu
umask 077
export PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
export TZ=Asia/Hong_Kong
cd /root/.school-mail
exec flock -n /root/.school-mail/digest.lock /usr/bin/python3 /root/.school-mail/school_digest.py --send >> /root/.school-mail/digest-status.log 2>&1
