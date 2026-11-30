"""
Unit tests for update-badges.py. Run them from the top level dir with:

    just test

They do not download anything. To see the badges, run `just badges` and open the files in badges/.
"""

import importlib.util
import unittest
from pathlib import Path

# The file name has a hyphen, so it cannot be imported by name.
spec = importlib.util.spec_from_file_location('update_badges', Path(__file__).with_name('update-badges.py'))
badges = importlib.util.module_from_spec(spec)
spec.loader.exec_module(badges)

class BadgeTextTest(unittest.TestCase):
    def test_name_stays_as_it_is(self):
        for name in ['stable2609', 'monthly2702']:
            self.assertEqual(badges.badge_text(name), name)

    def test_hyphen_is_doubled(self):
        # No name has one today. A single one would end the label of the badge.
        self.assertEqual(badges.badge_text('a-b'), 'a--b')

    def test_underscore_is_doubled(self):
        self.assertEqual(badges.badge_text('a_b'), 'a__b')


class NextReleaseTest(unittest.TestCase):
    def test_earliest_upcoming_release(self):
        releases = [
            {'name': 'monthly2703', 'publish': {'estimated': '2027-03-25'}, 'state': 'planned'},
            {'name': 'stable2701', 'publish': {'when': '2027-01-28', 'tag': 'polkadot-stable2701'}, 'state': 'released'},
            {'name': 'monthly2702', 'publish': {'estimated': '2027-02-25'}, 'state': 'planned'},
        ]
        self.assertEqual(badges.find_next_unreleased_release(releases)['name'], 'monthly2702')
        self.assertIsNone(badges.find_next_unreleased_release(releases[1:2]))


if __name__ == '__main__':
    unittest.main()
