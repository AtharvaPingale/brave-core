# This Source Code Form is subject to the terms of the Mozilla Public
# License, v. 2.0. If a copy of the MPL was not distributed with this file,
# You can obtain one at https://mozilla.org/MPL/2.0/.
"""Run: python3 brave/tv/branding/rebrand_strings_test.py"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rebrand_strings import APP_NAME, rebrand  # pylint: disable=wrong-import-position


class RebrandStringsTest(unittest.TestCase):

    def test_product_name(self):
        self.assertEqual(rebrand('About Brave'), f'About {APP_NAME}')
        self.assertEqual(rebrand("Brave's settings"), f"{APP_NAME}'s settings")
        self.assertEqual(rebrand('Welcome to Brave'), f'Welcome to {APP_NAME}')

    def test_cjk_neighbours(self):
        self.assertEqual(rebrand('Braveを離れる'), f'{APP_NAME}を離れる')

    def test_shields(self):
        self.assertEqual(rebrand('Brave Shields are up'), 'Shields are up')
        self.assertEqual(rebrand('Brave shields global defaults'),
                         'Shields global defaults')
        self.assertEqual(rebrand('Turn off Brave shields'), 'Turn off shields')

    def test_brave_services_kept(self):
        for text in ('Brave Search', 'Brave Rewards', 'Brave Software Inc',
                     'The Brave Authors', 'Brave Terms of Service',
                     'Linked Brave services', 'through Brave servers'):
            self.assertEqual(rebrand(text), text)

    def test_data_sent_to_brave_kept(self):
        text = 'Automatically sends usage statistics and crash reports to Brave'
        self.assertEqual(rebrand(text), text)

    def test_identifiers_untouched(self):
        for text in ('brave://settings', 'BraveSync', 'brave.com', ''):
            self.assertEqual(rebrand(text), text)


if __name__ == '__main__':
    unittest.main()
