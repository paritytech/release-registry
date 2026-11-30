"""
Unit tests for registry.py. Run them from the top level dir with:

    just test
"""

import unittest
from datetime import date

import registry

def release(name, publish, state='planned'):
    return {'name': name, 'cadence': 'monthly', 'publish': {'estimated': publish}, 'state': state}

class NameTest(unittest.TestCase):
    def test_parse_name(self):
        self.assertEqual(registry.parse_name('stable2611'), ('stable', 26, 11, None))
        self.assertEqual(registry.parse_name('stable2611-12'), ('stable', 26, 11, '12'))
        self.assertEqual(registry.parse_name('monthly2702'), ('monthly', 27, 2, None))
        self.assertEqual(registry.parse_name('monthly2702-1'), ('monthly', 27, 2, '1'))

    def test_what_is_not_a_name(self):
        for name in ['monthly-2702', 'monthly-2702-1', 'monthly2713', 'monthly2702-', 'monthly2702-0', 'monthly',
                     'stable-2702', 'stable2611\n', 'polkadot-stable2611', 'stable2611-rc1', '', None, 2702]:
            with self.subTest(name):
                with self.assertRaises(ValueError):
                    registry.parse_name(name)

    def test_release_and_patch_number(self):
        for name, release_name, patch in [
            ('stable2611', 'stable2611', None),
            ('stable2611-3', 'stable2611', '3'),
            ('monthly2702', 'monthly2702', None),
            ('monthly2702-3', 'monthly2702', '3'),
            ('monthly2702-14', 'monthly2702', '14'),
        ]:
            with self.subTest(name):
                self.assertEqual(registry.release_of(name), release_name)
                self.assertEqual(registry.patch_number(name), patch)

    def test_sort_key_follows_the_month_and_not_the_text(self):
        names = ['monthly2702', 'stable2701', 'stable2612', 'monthly2703', 'stable2609', 'monthly2710']
        self.assertEqual(sorted(names, key=registry.release_sort_key),
                         ['stable2609', 'stable2612', 'stable2701', 'monthly2702', 'monthly2703', 'monthly2710'])
        self.assertEqual(registry.release_sort_key('monthly2702-5'), (27, 2))

    def test_kind_of_release(self):
        self.assertFalse(registry.is_monthly({'name': 'stable2609'}))
        self.assertFalse(registry.is_monthly({'name': 'stable2609', 'cadence': 'quarterly'}))
        self.assertTrue(registry.is_monthly({'name': 'monthly2702', 'cadence': 'monthly'}))
        self.assertTrue(registry.is_lts({'name': 'stable2701', 'cadence': 'monthly', 'lts': True}))
        self.assertFalse(registry.is_lts({'name': 'monthly2702', 'cadence': 'monthly'}))
        self.assertFalse(registry.is_lts({'name': 'monthly2702', 'cadence': 'monthly', 'lts': False}))


class DateTest(unittest.TestCase):
    def test_date_of(self):
        self.assertEqual(registry.date_of('2027-01-28'), date(2027, 1, 28))
        self.assertEqual(registry.date_of({'estimated': '2027-01-28'}), date(2027, 1, 28))
        self.assertEqual(registry.date_of({'when': '2027-01-28', 'tag': 'polkadot-stable2701'}), date(2027, 1, 28))
        for value in [None, {}, {'tag': 'polkadot-stable2701'}, '28.01.2027']:
            with self.subTest(value):
                with self.assertRaises(ValueError):
                    registry.date_of(value)

    def test_release_week(self):
        self.assertEqual(registry.release_week(26, 11), (date(2026, 11, 23), date(2026, 11, 26)))
        self.assertEqual(registry.release_week(27, 2), (date(2027, 2, 22), date(2027, 2, 25)))

    def test_next_month(self):
        self.assertEqual(registry.next_month(26, 11), (26, 12))
        self.assertEqual(registry.next_month(26, 12), (27, 1))


class NextPublishDateTest(unittest.TestCase):
    def setUp(self):
        self.lts = dict(release('stable2701', '2027-01-28'), lts=True)
        self.monthly = registry.monthly_releases([
            release('monthly2703', '2027-03-25'),
            {'name': 'stable2609', 'publish': {'estimated': '2026-10-12'}, 'state': 'released'},
            release('monthly2702', '2027-02-25', state='skipped'),
            self.lts,
            release('stable2612', '2026-12-17', state='released'),
        ])

    def test_monthly_releases(self):
        # Oldest first, without the quarterly release and with the LTS one
        self.assertEqual([release['name'] for release in self.monthly],
                         ['stable2612', 'stable2701', 'monthly2702', 'monthly2703'])

    def test_next_release(self):
        self.assertEqual(registry.next_publish_date(self.monthly, self.monthly[0]), date(2027, 1, 28))

    def test_skipped_release_does_not_count(self):
        self.assertEqual(registry.next_publish_date(self.monthly, self.lts), date(2027, 3, 25))

    def test_week_rule_when_no_later_release_is_planned(self):
        # The release week of April 2027
        self.assertEqual(registry.next_publish_date(self.monthly, self.monthly[3]), date(2027, 4, 29))

    def test_week_rule_passes_over_skipped_months(self):
        monthly = registry.monthly_releases([
            self.lts,
            release('monthly2702', '2027-02-25', state='skipped'),
            release('monthly2703', '2027-03-25', state='skipped'),
        ])
        self.assertEqual(registry.next_publish_date(monthly, self.lts), date(2027, 4, 29))


if __name__ == '__main__':
    unittest.main()
