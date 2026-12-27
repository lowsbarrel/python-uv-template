#!/bin/sh
set -e

found=0

scan() {
	matches=$(git grep --untracked -InE -e "$2" -- ':!scripts/check-secrets.sh' ':!uv.lock') || [ $? -eq 1 ]
	if [ -n "$matches" ]; then
		printf '  %s:\n%s\n' "$1" "$matches"
		found=1
	fi
}

scan "private key"         '-----BEGIN ([A-Z]+ )?PRIVATE KEY-----'
scan "AWS access key id"   'AKIA[0-9A-Z]{16}'
scan "Google OAuth secret" 'GOCSPX-[A-Za-z0-9_-]{20,}'
scan "secret API key"      'sk_(live|test)_[A-Za-z0-9]{16,}'
scan "Slack token"         'xox[baprs]-[A-Za-z0-9-]{10,}'
scan "GitHub token"        '(gh[pousr]|github_pat)_[A-Za-z0-9_]{30,}'
scan "Telegram bot token"  '[0-9]{8,10}:AA[A-Za-z0-9_-]{30,}'
scan "JWT"                 'eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}'

if [ "$found" -ne 0 ]; then
	echo "check-secrets: rotate the credential if it is real, refine scripts/check-secrets.sh if not"
	exit 1
fi
echo "check-secrets: no secrets"
