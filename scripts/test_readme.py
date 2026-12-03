"""
Unit tests for update-readme.py. Run them from the top level dir with:

    just test

They check the tables that go into README.md and CALENDAR.md, and how the tables are put between
the template markers of a file.
"""

import contextlib
import copy
import importlib.util
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

# The file name has a hyphen, so it cannot be imported by name.
SCRIPT = Path(__file__).with_name('update-readme.py')
spec = importlib.util.spec_from_file_location('update_readme', SCRIPT)
readme = importlib.util.module_from_spec(spec)
spec.loader.exec_module(readme)

HEADER = [
    '| Version | SemVer | Cutoff | Publish | End of Life | State |',
    '|---------|--------|--------|---------|-------------|-------|',
]

def deprecated(since, use_instead):
    return {'deprecated': {'since': since, 'useInstead': use_instead}}

def quarterly_release(name, state, patches=None):
    release = {
        'name': name,
        'semver': '1.25.0',
        'cutoff': {'estimated': '2026-08-17'},
        'publish': {'when': '2026-10-12', 'tag': f'polkadot-{name}'},
        'state': state,
        'endOfLife': {'estimated': '2027-10-01'},
    }
    if patches is not None:
        release['patches'] = patches
    return release

def patch(name, state, semver='1.25.1'):
    if state == 'planned' or state == 'skipped':
        publish = {'estimated': '2027-01-14'}
    else:
        publish = {'when': '2027-01-14', 'tag': f'polkadot-{name}'}
    return {'name': name, 'semver': semver, 'cutoff': {'estimated': '2027-01-11'}, 'publish': publish, 'state': state}

def monthly_release(name, state, publish, end_of_life, lts=False, patches=None):
    """A release of the monthly train. The dates do not matter to the tables, they are only printed."""
    release = {'name': name, 'semver': '1.30.0', 'cadence': 'monthly'}
    if lts:
        release['lts'] = True
    release['cutoff'] = {'estimated': publish}
    if state == 'released' or isinstance(state, dict):
        release['publish'] = {'when': publish, 'tag': f'polkadot-{name}'}
    else:
        release['publish'] = {'estimated': publish}
    release['state'] = state
    release['endOfLife'] = {'estimated': end_of_life}
    if patches is not None:
        release['patches'] = patches
    return release

def registry_of(releases):
    return {'Polkadot SDK': {'recommended': {'release': 'stable2609'}, 'changelog': '', 'releases': releases}}

def train_of_2027():
    """The monthly train in September 2027: monthly2709 is out, and the LTS release is supported."""
    return [
        monthly_release('stable2611', deprecated('2026-12-17', 'stable2612'), '2026-11-26', '2026-12-17'),
        monthly_release('stable2612', deprecated('2027-01-28', 'stable2701'), '2026-12-17', '2027-01-28'),
        monthly_release('stable2701', 'released', '2027-01-28', '2028-01-28', lts=True),
        monthly_release('monthly2702', deprecated('2027-03-25', 'monthly2703'), '2027-02-25', '2027-03-25'),
        monthly_release('monthly2703', deprecated('2027-04-29', 'monthly2704'), '2027-03-25', '2027-04-29'),
        monthly_release('monthly2704', deprecated('2027-05-27', 'monthly2705'), '2027-04-29', '2027-05-27'),
        monthly_release('monthly2705', deprecated('2027-06-24', 'monthly2706'), '2027-05-27', '2027-06-24'),
        monthly_release('monthly2706', 'skipped', '2027-06-24', '2027-07-29'),
        monthly_release('monthly2707', deprecated('2027-08-26', 'monthly2708'), '2027-07-29', '2027-08-26'),
        monthly_release('monthly2708', deprecated('2027-09-23', 'monthly2709'), '2027-08-26', '2027-09-23'),
        monthly_release('monthly2709', 'released', '2027-09-23', '2027-10-28'),
        monthly_release('monthly2710', 'planned', '2027-10-28', '2027-11-25'),
        monthly_release('monthly2711', 'skipped', '2027-11-25', '2027-12-23'),
        monthly_release('monthly2712', 'planned', '2027-12-23', '2028-01-27'),
    ]

def names(table):
    """What is in the first column of the rows of a table, without the markup of a release."""
    rows = [line for line in table.splitlines() if line.startswith('|')][2:]
    return [row.split('|')[1].strip().replace('**', '').replace('&nbsp;', '') for row in rows]


class RowTest(unittest.TestCase):
    def test_released_quarterly_release(self):
        row = readme.generate_row(quarterly_release('stable2609', 'released'))
        self.assertEqual(row, '| **stable2609** | 1.25.0 | 2026-08-17 | 2026-10-12 | 2027-10-01 | '
                              '[Released](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2609) |')

    def test_deprecated_release_is_struck_through(self):
        row = readme.generate_row(quarterly_release('stable2509', deprecated('2026-09-21', 'stable2606')))
        self.assertTrue(row.endswith('| ~~[Deprecated](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2509)~~ |'))

    def test_planned_patch(self):
        row = readme.generate_row(patch('stable2609-3', 'planned', '1.25.3'), is_patch=True)
        self.assertEqual(row, '| &nbsp;&nbsp;stable2609-3 | 1.25.3 | 2027-01-11 | 2027-01-14 |  | Planned |')

    def test_skipped_patch_is_cancelled(self):
        row = readme.generate_row(patch('stable2609-3', 'skipped', '1.25.3'), is_patch=True)
        self.assertEqual(row, '| &nbsp;&nbsp;stable2609-3 | 1.25.3 | 2027-01-11 | 2027-01-14 |  | ~~Cancelled~~ |')

    def test_release_without_semver(self):
        release = quarterly_release('stable2609', 'planned')
        del release['semver']
        self.assertTrue(readme.generate_row(release).startswith('| **stable2609** |  | 2026-08-17 |'))

    def test_lts_release_is_marked(self):
        row = readme.generate_row(monthly_release('stable2701', 'planned', '2027-01-28', '2028-01-28', lts=True))
        self.assertEqual(row, '| **stable2701** (LTS) | 1.30.0 | 2027-01-28 | 2027-01-28 | 2028-01-28 | Planned |')

    def test_monthly_release_is_not_marked(self):
        row = readme.generate_row(monthly_release('monthly2702', 'planned', '2027-02-25', '2027-03-25'))
        self.assertEqual(row, '| **monthly2702** | 1.30.0 | 2027-02-25 | 2027-02-25 | 2027-03-25 | Planned |')

    def test_patch_of_lts_release_is_not_marked(self):
        row = readme.generate_row(patch('stable2701-1', 'planned'), is_patch=True)
        self.assertNotIn('LTS', row)


class PatchRowsTest(unittest.TestCase):
    def patches(self, released, planned):
        numbers = range(1, released + planned + 1)
        return [patch(f'stable2609-{n}', 'released' if n <= released else 'planned') for n in numbers]

    def rows(self, released, planned, max_patches=2):
        release = quarterly_release('stable2609', 'released', self.patches(released, planned))
        table = readme.TABLE_HEADER + readme.release_rows(release, max_patches)
        return names(table)

    def test_release_without_patches(self):
        release = quarterly_release('stable2609', 'released')
        self.assertEqual(readme.release_rows(release, 2), readme.generate_row(release) + '\n')

    def test_all_patches_fit(self):
        self.assertEqual(self.rows(2, 2), ['stable2609', 'stable2609-1', 'stable2609-2', 'stable2609-3', 'stable2609-4'])

    def test_newest_past_and_next_planned_patches_are_listed(self):
        self.assertEqual(self.rows(5, 4), ['stable2609', 'stable2609-4', 'stable2609-5', 'stable2609-6', 'stable2609-7',
                                           '[3 more past, 2 more planned](CALENDAR.md)'])

    def test_only_past_patches_left_out(self):
        self.assertEqual(self.rows(3, 1)[-1], '[1 more past](CALENDAR.md)')

    def test_only_planned_patches_left_out(self):
        self.assertEqual(self.rows(1, 9)[-1], '[7 more planned](CALENDAR.md)')

    def test_past_patches_are_ordered_by_number(self):
        # As numbers, not as text: 10 comes after 9.
        patches = [patch(f'stable2609-{n}', 'released') for n in (10, 9, 2, 11)]
        release = quarterly_release('stable2609', 'released', patches)
        table = readme.TABLE_HEADER + readme.release_rows(release, 3)
        self.assertEqual(names(table), ['stable2609', 'stable2609-9', 'stable2609-10', 'stable2609-11', '[1 more past](CALENDAR.md)'])

    def test_skipped_patch_counts_as_past(self):
        patches = [patch('stable2609-1', 'skipped'), patch('stable2609-2', 'planned')]
        release = quarterly_release('stable2609', 'released', patches)
        self.assertEqual(names(readme.TABLE_HEADER + readme.release_rows(release, 1)), ['stable2609', 'stable2609-1', 'stable2609-2'])

    def test_patches_of_monthly_release_are_listed_below_it(self):
        release = monthly_release('monthly2702', 'released', '2027-02-25', '2027-03-25',
                                  patches=[patch('monthly2702-1', 'released'), patch('monthly2702-2', 'planned')])
        table = readme.monthly_table([release], max_patches=2, max_past=3)
        self.assertEqual(names(table), ['monthly2702', 'monthly2702-1', 'monthly2702-2'])


class MonthlyTableTest(unittest.TestCase):
    def test_newest_release_is_on_top(self):
        table = readme.monthly_table(train_of_2027(), max_patches=2, max_past=99)
        self.assertEqual(names(table), [
            'monthly2712', 'monthly2711', 'monthly2710', 'monthly2709', 'monthly2708', 'monthly2707', 'monthly2706',
            'monthly2705', 'monthly2704', 'monthly2703', 'monthly2702', 'stable2701 (LTS)', 'stable2612', 'stable2611'])

    def test_order_does_not_depend_on_the_order_in_the_file(self):
        # By text 'monthly2702' comes before 'stable2701'.
        releases = sorted(train_of_2027(), key=lambda release: release['name'])
        self.assertEqual(readme.monthly_table(releases, 2, 99), readme.monthly_table(train_of_2027(), 2, 99))

    def test_table_starts_with_the_header(self):
        table = readme.monthly_table(train_of_2027(), 2, 3)
        self.assertEqual(table.splitlines()[:2], HEADER)

    def test_only_the_newest_past_releases_are_listed(self):
        table = readme.monthly_table(train_of_2027(), max_patches=2, max_past=3)
        self.assertEqual(names(table), [
            'monthly2712', 'monthly2711', 'monthly2710', 'monthly2709',
            'monthly2708', 'monthly2707', 'monthly2706',
            '[4 more past](CALENDAR.md)',
            'stable2701 (LTS)',
            '[2 more past](CALENDAR.md)'])

    def test_row_stands_where_releases_are_left_out(self):
        # The table stays in the order of the releases: four are left out between monthly2706 and
        # the LTS release, and two after it.
        rows = names(readme.monthly_table(train_of_2027(), 2, 3))
        self.assertEqual(rows[rows.index('monthly2706') + 1:], ['[4 more past](CALENDAR.md)', 'stable2701 (LTS)', '[2 more past](CALENDAR.md)'])
        everything = names(readme.monthly_table(train_of_2027(), 2, 99))
        self.assertEqual(everything[everything.index('monthly2706') + 1:],
                         ['monthly2705', 'monthly2704', 'monthly2703', 'monthly2702', 'stable2701 (LTS)', 'stable2612', 'stable2611'])

    def test_row_of_the_past_releases_has_all_columns(self):
        table = readme.monthly_table(train_of_2027(), 2, 3)
        self.assertEqual(table.splitlines()[-1], '| [2 more past](CALENDAR.md) |  |  |  |  |  |')
        self.assertEqual(table.splitlines()[-3], '| [4 more past](CALENDAR.md) |  |  |  |  |  |')
        self.assertEqual(table.splitlines()[-1].count('|'), HEADER[0].count('|'))

    def test_no_row_when_no_release_is_left_out(self):
        table = readme.monthly_table(train_of_2027(), 2, 9)
        self.assertNotIn('more past', table)
        self.assertEqual(len(names(table)), 14)

    def test_no_past_releases_listed(self):
        table = readme.monthly_table(train_of_2027(), 2, 0)
        self.assertEqual(names(table), ['monthly2712', 'monthly2711', 'monthly2710', 'monthly2709',
                                        '[7 more past](CALENDAR.md)', 'stable2701 (LTS)', '[2 more past](CALENDAR.md)'])

    def test_upcoming_releases_are_never_left_out(self):
        # Also a skipped one that is still ahead: monthly2711.
        table = readme.monthly_table(train_of_2027(), 2, 0)
        self.assertEqual(names(table)[:3], ['monthly2712', 'monthly2711', 'monthly2710'])

    def test_supported_lts_release_stays_and_does_not_use_up_a_place(self):
        releases = train_of_2027()[:7]
        self.assertEqual(releases[-1]['name'], 'monthly2705')
        releases[-1]['state'] = 'released'  # monthly2705 is the newest one that is out
        table = readme.monthly_table(releases, 2, 3)
        self.assertEqual(names(table), ['monthly2705', 'monthly2704', 'monthly2703', 'monthly2702', 'stable2701 (LTS)',
                                        '[2 more past](CALENDAR.md)'])

    def test_deprecated_lts_release_is_a_past_release(self):
        releases = train_of_2027()
        releases[2]['state'] = deprecated('2028-01-28', 'monthly2801')
        self.assertEqual(releases[2]['name'], 'stable2701')
        table = readme.monthly_table(releases, 2, 3)
        self.assertEqual(names(table)[-4:], ['monthly2708', 'monthly2707', 'monthly2706', '[7 more past](CALENDAR.md)'])

    def test_skipped_lts_release_is_a_past_release(self):
        releases = train_of_2027()
        releases[2]['state'] = 'skipped'
        table = readme.monthly_table(releases, 2, 3)
        self.assertEqual(names(table)[-1], '[7 more past](CALENDAR.md)')
        self.assertNotIn('stable2701', table)

    def test_newest_release_that_is_out_is_an_lts_release(self):
        releases = [
            monthly_release('stable2612', deprecated('2027-01-28', 'stable2701'), '2026-12-17', '2027-01-28'),
            monthly_release('stable2701', 'released', '2027-01-28', '2028-01-28', lts=True),
            monthly_release('monthly2702', 'planned', '2027-02-25', '2027-03-25'),
        ]
        self.assertEqual(names(readme.monthly_table(releases, 2, 0)), ['monthly2702', 'stable2701 (LTS)', '[1 more past](CALENDAR.md)'])

    def test_newest_release_that_is_out_is_deprecated(self):
        # Deprecated by hand, with nothing published after it: the ones before it are still past.
        releases = [
            monthly_release('stable2611', deprecated('2026-12-17', 'stable2612'), '2026-11-26', '2026-12-17'),
            monthly_release('stable2612', deprecated('2027-01-28', 'stable2609'), '2026-12-17', '2027-01-28'),
            monthly_release('monthly2702', 'planned', '2027-02-25', '2027-03-25'),
        ]
        self.assertEqual(names(readme.monthly_table(releases, 2, 0)), ['monthly2702', 'stable2612', '[1 more past](CALENDAR.md)'])

    def test_no_release_is_out_yet(self):
        releases = [
            monthly_release('stable2611', 'planned', '2026-11-26', '2026-12-17'),
            monthly_release('stable2612', 'staging', '2026-12-17', '2027-01-28'),
            monthly_release('stable2701', 'skipped', '2027-01-28', '2028-01-28', lts=True),
        ]
        self.assertEqual(names(readme.monthly_table(releases, 2, 0)), ['stable2701 (LTS)', 'stable2612', 'stable2611'])

    def test_given_releases_are_not_changed(self):
        releases = sorted(train_of_2027(), key=lambda release: release['name'])
        before = copy.deepcopy(releases)
        readme.monthly_table(releases, 2, 3)
        self.assertEqual(releases, before)


class SectionsTest(unittest.TestCase):
    def data(self, quarterly_states=('released',)):
        quarterly = [quarterly_release(f'stable25{month:02d}', state) for month, state in zip((3, 6, 9, 12), quarterly_states)]
        return registry_of(quarterly + train_of_2027())

    def headings(self, text):
        return [line for line in text.splitlines() if line.startswith('#')]

    def test_monthly_table_comes_first(self):
        text = readme.generate_markdown_table(self.data())
        self.assertEqual(self.headings(text), ['### Monthly releases', '### Quarterly releases (legacy schedule)'])

    def test_each_table_has_its_header(self):
        lines = readme.generate_markdown_table(self.data()).splitlines()
        for heading in ('### Monthly releases', '### Quarterly releases (legacy schedule)'):
            at = lines.index(heading)
            self.assertEqual(lines[at + 1:at + 4], [''] + HEADER)
        # An empty line ends the first table, so that the heading after it is not part of it.
        self.assertEqual(lines[lines.index('### Quarterly releases (legacy schedule)') - 1], '')

    def test_each_release_is_in_the_table_of_its_cadence(self):
        monthly, quarterly = readme.generate_markdown_table(self.data(('released', 'planned'))).split('### Quarterly')
        self.assertEqual(names(quarterly), ['stable2506', 'stable2503'])
        self.assertIn('stable2701 (LTS)', names(monthly))
        self.assertNotIn('stable2506', monthly)
        self.assertNotIn('stable27', quarterly)
        self.assertNotIn('monthly', quarterly)

    def test_quarterly_releases_are_listed_newest_first_with_their_patches(self):
        data = registry_of([
            quarterly_release('stable2606', 'released', [patch('stable2606-1', 'released')]),
            quarterly_release('stable2609', 'released', [patch('stable2609-1', 'planned')]),
            quarterly_release('stable2512', deprecated('2027-01-01', 'stable2609')),
        ])
        text = readme.generate_markdown_table(data)
        self.assertEqual(names(text), ['stable2609', 'stable2609-1', 'stable2606', 'stable2606-1', 'stable2512'])

    def test_limits_are_passed_on(self):
        train = train_of_2027()
        train[-1]['patches'] = [patch(f'monthly2712-{n}', 'planned') for n in (1, 2, 3, 4)]
        data = registry_of([quarterly_release('stable2609', 'released', [patch(f'stable2609-{n}', 'planned') for n in (1, 2, 3)])] + train)
        monthly, quarterly = readme.generate_markdown_table(data, max_patches=1, max_past_monthly=1).split('### Quarterly')
        self.assertIn('[3 more planned](CALENDAR.md)', monthly)
        self.assertIn('[6 more past](CALENDAR.md)', monthly)
        self.assertIn('[2 more past](CALENDAR.md)', monthly)
        self.assertIn('[2 more planned](CALENDAR.md)', quarterly)
        text = readme.generate_markdown_table(data, max_patches=99, max_past_monthly=99)
        self.assertNotIn('CALENDAR.md', text)

    def test_quarterly_table_stays_while_one_release_is_supported(self):
        states = (deprecated('2027-03-26', 'stable2609'), 'skipped', 'released')
        self.assertEqual(len(self.headings(readme.generate_markdown_table(self.data(states)))), 2)

    def test_quarterly_table_stays_while_one_release_is_planned(self):
        for state in ('planned', 'staging'):
            self.assertEqual(len(self.headings(readme.generate_markdown_table(self.data((state,))))), 2)

    def test_quarterly_table_goes_when_no_release_is_supported_any_more(self):
        states = (deprecated('2027-03-26', 'stable2609'), 'skipped', deprecated('2027-10-01', 'stable2701'))
        text = readme.generate_markdown_table(self.data(states))
        self.assertEqual(self.headings(text), ['### Monthly releases'])
        self.assertNotIn('stable25', text)

    def test_history_keeps_the_quarterly_table(self):
        states = (deprecated('2027-03-26', 'stable2609'), 'skipped', deprecated('2027-10-01', 'stable2701'))
        text = readme.generate_markdown_table(self.data(states), history=True)
        self.assertEqual(self.headings(text), ['### Monthly releases', '### Quarterly releases (legacy schedule)'])
        self.assertEqual(names(text.split('### Quarterly')[1]), ['stable2509', 'stable2506', 'stable2503'])

    def test_only_quarterly_releases(self):
        text = readme.generate_markdown_table(registry_of([quarterly_release('stable2609', 'released')]))
        self.assertEqual(self.headings(text), ['### Quarterly releases (legacy schedule)'])

    def test_only_monthly_releases(self):
        text = readme.generate_markdown_table(registry_of(train_of_2027()))
        self.assertEqual(self.headings(text), ['### Monthly releases'])

    def test_history_does_not_add_a_table_without_releases(self):
        text = readme.generate_markdown_table(registry_of(train_of_2027()), history=True)
        self.assertEqual(self.headings(text), ['### Monthly releases'])

    def test_no_releases(self):
        self.assertEqual(readme.generate_markdown_table(registry_of([])), '')
        self.assertEqual(readme.generate_markdown_table(registry_of([]), history=True), '')

    def test_given_data_is_not_changed(self):
        data = self.data()
        data['Polkadot SDK']['releases'].reverse()
        before = copy.deepcopy(data)
        readme.generate_markdown_table(data)
        self.assertEqual(data, before)


class UpdateFileTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / 'README.md'

    def update(self, content, table):
        self.path.write_text(content)
        with contextlib.redirect_stdout(io.StringIO()):
            readme.update_readme(table, self.path)
        return self.path.read_text()

    def test_table_replaces_what_is_between_the_markers(self):
        content = 'Before\n\n<!-- TEMPLATE BEGIN -->\nold\ntable\n<!-- TEMPLATE END -->\n\nAfter\n'
        self.assertEqual(self.update(content, '| new |\n'),
                         'Before\n\n<!-- TEMPLATE BEGIN -->\n\n| new |\n\n<!-- TEMPLATE END -->\n\nAfter\n')

    def test_second_run_changes_nothing(self):
        content = 'Before\n<!-- TEMPLATE BEGIN --><!-- TEMPLATE END -->\nAfter\n'
        once = self.update(content, '| new |\n')
        self.assertEqual(self.update(once, '| new |\n'), once)

    def test_shorter_table_leaves_nothing_of_the_longer_one(self):
        content = '<!-- TEMPLATE BEGIN -->\n' + '| old |\n' * 50 + '<!-- TEMPLATE END -->\nAfter\n'
        self.assertEqual(self.update(content, '| new |\n'), '<!-- TEMPLATE BEGIN -->\n\n| new |\n\n<!-- TEMPLATE END -->\nAfter\n')

    def test_table_is_put_in_as_it_is(self):
        # A backslash is not read as a reference to a group of the pattern.
        table = '| a\\1b \\g<2> \\n |\n'
        self.assertIn(table, self.update('<!-- TEMPLATE BEGIN --><!-- TEMPLATE END -->', table))

    def test_file_without_markers_is_an_error_and_stays_as_it_is(self):
        self.path.write_text('No markers here\n')
        with self.assertRaisesRegex(ValueError, 'TEMPLATE BEGIN'):
            readme.update_readme('| new |\n', self.path)
        self.assertEqual(self.path.read_text(), 'No markers here\n')

    def test_missing_file_is_an_error_and_is_not_created(self):
        with self.assertRaises(FileNotFoundError):
            readme.update_readme('| new |\n', self.path)
        self.assertFalse(self.path.exists())


class CommandLineTest(unittest.TestCase):
    """Runs the script the way `just readme` does, in a folder of its own."""

    TEMPLATE = 'Before\n\n<!-- TEMPLATE BEGIN -->\n<!-- TEMPLATE END -->\n\nAfter\n'

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

        # No quarterly release is supported any more, and monthly2712 has three planned patches.
        train = train_of_2027()
        train[-1]['patches'] = [patch(f'monthly2712-{n}', 'planned') for n in (1, 2, 3)]
        self.data = registry_of([quarterly_release('stable2509', deprecated('2026-09-21', 'stable2606'))] + train)

        (self.folder / 'releases-v1.json').write_text(json.dumps(self.data))
        (self.folder / 'README.md').write_text(self.TEMPLATE)
        (self.folder / 'CALENDAR.md').write_text(self.TEMPLATE)

    def run_script(self, *arguments):
        return subprocess.run([sys.executable, str(SCRIPT), *arguments], cwd=self.folder, capture_output=True, text=True)

    def read(self, name):
        return (self.folder / name).read_text()

    def with_tables(self, tables):
        return 'Before\n\n<!-- TEMPLATE BEGIN -->\n\n' + tables + '\n<!-- TEMPLATE END -->\n\nAfter\n'

    def test_readme_with_the_stock_limits(self):
        result = self.run_script()
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, 'README.md has been updated successfully.\n', ''))
        text = self.read('README.md')
        self.assertEqual(text, self.with_tables(readme.generate_markdown_table(self.data)))
        self.assertIn('[1 more planned](CALENDAR.md)', text)
        self.assertIn('[4 more past](CALENDAR.md)', text)
        self.assertNotIn('### Quarterly releases (legacy schedule)', text)
        self.assertEqual(self.read('CALENDAR.md'), self.TEMPLATE)

    def test_calendar_with_nothing_left_out(self):
        result = self.run_script('--max-patches', '99', '--max-past-monthly', '99', '--history', '--output', 'CALENDAR.md')
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, 'CALENDAR.md has been updated successfully.\n', ''))
        text = self.read('CALENDAR.md')
        self.assertEqual(text, self.with_tables(readme.generate_markdown_table(self.data, max_patches=99, max_past_monthly=99, history=True)))
        self.assertNotIn('more past', text)
        self.assertNotIn('more planned', text)
        self.assertIn('### Quarterly releases (legacy schedule)', text)
        self.assertEqual(self.read('README.md'), self.TEMPLATE)

    def test_each_option_on_its_own(self):
        self.run_script('--max-patches', '1')
        self.assertIn('[2 more planned](CALENDAR.md)', self.read('README.md'))
        self.run_script('--max-past-monthly', '1')
        self.assertIn('[6 more past](CALENDAR.md)', self.read('README.md'))
        self.assertNotIn('### Quarterly', self.read('README.md'))
        self.run_script('--history')
        self.assertIn('### Quarterly releases (legacy schedule)', self.read('README.md'))
        self.assertIn('[4 more past](CALENDAR.md)', self.read('README.md'))

    def test_second_run_changes_nothing(self):
        self.run_script()
        once = self.read('README.md')
        self.run_script()
        self.assertEqual(self.read('README.md'), once)

    def test_missing_registry_is_an_error(self):
        (self.folder / 'releases-v1.json').unlink()
        result = self.run_script()
        self.assertEqual((result.returncode, result.stdout, result.stderr), (1, '', "Error: 'releases-v1.json' file not found.\n"))
        self.assertEqual(self.read('README.md'), self.TEMPLATE)

    def test_registry_that_is_not_json_is_an_error(self):
        (self.folder / 'releases-v1.json').write_text('{ not json')
        result = self.run_script()
        self.assertEqual((result.returncode, result.stdout, result.stderr), (1, '', "Error: Invalid JSON format in 'releases-v1.json'.\n"))
        self.assertEqual(self.read('README.md'), self.TEMPLATE)

    def test_missing_output_file_is_an_error_and_is_not_created(self):
        result = self.run_script('--output', 'MISSING.md')
        self.assertEqual((result.returncode, result.stdout, result.stderr), (1, '', "Error: 'MISSING.md' file not found.\n"))
        self.assertFalse((self.folder / 'MISSING.md').exists())

    def test_output_file_without_markers_is_an_error_and_stays_as_it_is(self):
        (self.folder / 'README.md').write_text('No markers here\n')
        result = self.run_script()
        self.assertEqual((result.returncode, result.stdout), (1, ''))
        self.assertTrue(result.stderr.startswith("Error: 'README.md' has no '<!-- TEMPLATE BEGIN -->'"), result.stderr)
        self.assertEqual(self.read('README.md'), 'No markers here\n')


if __name__ == '__main__':
    unittest.main()
