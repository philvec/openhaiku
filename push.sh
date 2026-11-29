#!/bin/sh
cd /app/openhaiku || exit 9
git -c core.sshCommand= push origin main > /tmp/push.log 2>&1
echo "PUSH_EXIT=$?" >> /tmp/push.log
git rev-parse HEAD >> /tmp/push.log
git ls-remote origin refs/heads/main >> /tmp/push.log 2>&1
