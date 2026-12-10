# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this file,
# You can obtain one at https://mozilla.org/MPL/2.0/.
"""Replaces the product name "Brave" in user-facing strings at build time.

Called from grit (brave/chromium_src/tools/grit/grit/tool/build.py) on every
translated message, so it also covers the .xtb translations.

Kept as "Brave": names of Brave's own services and of the company, legal
text, and statements about Brave's servers. "Brave Shields" becomes
"Shields". Every other standalone "Brave" becomes APP_NAME.
"""

import re

APP_NAME = 'Couchside'

# "Brave <word>" pairs that name Brave's services, company or documents.
_KEEP_NEXT_WORDS = (
    'Account', 'Ads', 'Authors', 'Firewall', 'Leo', 'LLC', 'News', 'Origin',
    'Private Ads', 'Privacy Policy', 'Rewards', 'Search', 'Servers',
    'Services', 'Software', 'Sync', 'Talk', 'Terms', 'Translate', 'VPN',
    'Verified', 'Wallet', 'Workspace', 'server', 'servers', 'services',
    'Wayback',
)

# "Brave" right after these words refers to the company receiving data.
_KEEP_AFTER = re.compile(
    r'(?:\b(?:send|sends|sent|sending|share|shares|shared|sharing|report|'
    r'reports|reported|reporting|by|from|of)\s+(?:\S+\s+){0,6}?to\s+)$|'
    r'(?:\b(?:shared with|sent to|send to|sends to|reported to)\s+)$',
    re.IGNORECASE)

# ASCII-only boundaries: CJK text puts letters right next to the name.
_BRAVE = re.compile(r'(?<![A-Za-z0-9])Brave(?![A-Za-z0-9])')
_SHIELDS = re.compile(r'(?<![A-Za-z0-9])Brave ([Ss])hields(?![A-Za-z0-9])')


def _keep(text, match):
    rest = text[match.end():]
    for word in _KEEP_NEXT_WORDS:
        if re.match(r'\s+' + re.escape(word) + r'\b', rest):
            return True
    return bool(_KEEP_AFTER.search(text[:match.start()]))


def rebrand(text):
    if not text or 'Brave' not in text:
        return text
    text = _SHIELDS.sub(
        lambda m: ('S' if m.start() == 0 else m.group(1)) + 'hields', text)
    out = []
    last = 0
    for match in _BRAVE.finditer(text):
        out.append(text[last:match.start()])
        out.append('Brave' if _keep(text, match) else APP_NAME)
        last = match.end()
    out.append(text[last:])
    return ''.join(out)
