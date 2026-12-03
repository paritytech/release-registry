"""
Unit tests for update-calendar.py. Run them from the top level dir with:

    just test

They read the generated iCal data back in and check the events in it.
"""

import contextlib
import importlib.util
import io
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path

from icalendar import Calendar

# The file name has a hyphen, so it cannot be imported by name.
spec = importlib.util.spec_from_file_location('update_calendar', Path(__file__).with_name('update-calendar.py'))
calendar = importlib.util.module_from_spec(spec)
spec.loader.exec_module(calendar)

LINK = "\n\nFull Calendar: https://github.com/paritytech/release-registry/blob/main/CALENDAR.md#calendar"

def deprecated(since, use_instead):
    return {'deprecated': {'since': since, 'useInstead': use_instead}}

def quarterly_release(state='released', patches=None):
    release = {
        'name': 'stable2609',
        'cutoff': {'estimated': '2026-08-17'},
        'publish': {'when': '2026-10-12', 'tag': 'polkadot-stable2609'},
        'state': state,
        'endOfLife': {'estimated': '2027-10-01'},
    }
    if patches is not None:
        release['patches'] = patches
    return release

def patch(name, state, cutoff, publish):
    if state == 'planned' or state == 'skipped':
        return {'name': name, 'cutoff': {'estimated': cutoff}, 'publish': {'estimated': publish}, 'state': state}
    # The cutoff of a patch that is out is a plain date in the registry.
    return {'name': name, 'cutoff': cutoff, 'publish': {'when': publish, 'tag': f'polkadot-{name}'}, 'state': state}

def monthly_release(name='monthly2702', state='planned', cutoff='2027-02-22', publish='2027-02-25', end_of_life='2027-03-25', lts=False, patches=None):
    release = {'name': name, 'cadence': 'monthly', 'cutoff': {'estimated': cutoff}}
    if lts:
        release['lts'] = True
    if state == 'released' or isinstance(state, dict):
        release['publish'] = {'when': publish, 'tag': f'polkadot-{name}'}
    else:
        release['publish'] = {'estimated': publish}
    release['state'] = state
    release['endOfLife'] = {'estimated': end_of_life}
    if patches is not None:
        release['patches'] = patches
    return release

def ical_of(*releases):
    return calendar.generate_ical({'Polkadot SDK': {'releases': list(releases)}})

def events_of(*releases):
    """The events of the calendar of these releases, in their order: (summary, first day, day after the last one, description)."""
    parsed = Calendar.from_ical(ical_of(*releases))
    return [(str(event['summary']), event['dtstart'].dt, event['dtend'].dt, str(event['description']))
            for event in parsed.walk('VEVENT')]

def summaries_of(*releases):
    return [summary for summary, _, _, _ in events_of(*releases)]

def description_of(summary, *releases):
    return next(description for name, _, _, description in events_of(*releases) if name == summary)


class QuarterlyReleaseTest(unittest.TestCase):
    def test_release_has_three_events(self):
        self.assertEqual(events_of(quarterly_release()), [
            ('stable2609 Cutoff', date(2026, 8, 17), date(2026, 8, 18), 'Cutoff for stable2609 (released)' + LINK),
            ('stable2609 Release', date(2026, 10, 12), date(2026, 10, 13), 'Release of stable2609 (released)' + LINK),
            ('stable2609 End of Life', date(2027, 10, 1), date(2027, 10, 2), 'End of Life for stable2609' + LINK),
        ])

    def test_patches_follow_their_release(self):
        release = quarterly_release(patches=[
            patch('stable2609-1', 'released', '2026-11-02', '2026-11-02'),
            patch('stable2609-2', 'planned', '2027-01-11', '2027-01-14'),
        ])
        self.assertEqual(events_of(release)[3:], [
            ('stable2609-1 Cutoff', date(2026, 11, 2), date(2026, 11, 3), 'Cutoff for stable2609-1 (released)' + LINK),
            ('stable2609-1 Release', date(2026, 11, 2), date(2026, 11, 3), 'Release of stable2609-1 (released)' + LINK),
            ('stable2609-2 Cutoff', date(2027, 1, 11), date(2027, 1, 12), 'Cutoff for stable2609-2 (planned)' + LINK),
            ('stable2609-2 Release', date(2027, 1, 14), date(2027, 1, 15), 'Release of stable2609-2 (planned)' + LINK),
        ])

    def test_events_are_all_day_events(self):
        text = ical_of(quarterly_release()).decode()
        self.assertIn('DTSTART;VALUE=DATE:20260817', text)
        self.assertIn('DTEND;VALUE=DATE:20260818', text)

    def test_end_of_life_given_as_a_plain_date(self):
        release = quarterly_release()
        release['endOfLife'] = '2027-10-01'
        self.assertEqual(events_of(release)[2][:2], ('stable2609 End of Life', date(2027, 10, 1)))

    def test_no_release_week_in_the_description(self):
        # Also not when the dates happen to be a Monday and the Thursday after it.
        release = quarterly_release('planned')
        release['cutoff'] = {'estimated': '2027-02-22'}
        release['publish'] = {'estimated': '2027-02-25'}
        self.assertEqual(description_of('stable2609 Cutoff', release), 'Cutoff for stable2609 (planned)' + LINK)

    def test_same_data_gives_the_same_file(self):
        self.assertEqual(ical_of(quarterly_release()), ical_of(quarterly_release()))


class StateTest(unittest.TestCase):
    def test_state_is_one_word(self):
        for state in ('planned', 'staging', 'released', 'skipped'):
            self.assertEqual(calendar.state_text(state), state)
        self.assertEqual(calendar.state_text(deprecated('2027-10-01', 'stable2701')), 'deprecated')

    def test_deprecated_release_and_patch(self):
        release = quarterly_release(deprecated('2027-10-01', 'stable2701'), patches=[
            patch('stable2609-1', deprecated('2027-10-01', 'stable2701'), '2026-11-02', '2026-11-02'),
        ])
        descriptions = [description for _, _, _, description in events_of(release)]
        self.assertEqual(descriptions, [
            'Cutoff for stable2609 (deprecated)' + LINK,
            'Release of stable2609 (deprecated)' + LINK,
            'End of Life for stable2609' + LINK,
            'Cutoff for stable2609-1 (deprecated)' + LINK,
            'Release of stable2609-1 (deprecated)' + LINK,
        ])
        for description in descriptions:
            self.assertNotIn('{', description)
            self.assertNotIn('useInstead', description)


class SkippedTest(unittest.TestCase):
    def test_skipped_patch_has_no_events(self):
        release = quarterly_release(patches=[
            patch('stable2609-1', 'released', '2026-11-02', '2026-11-02'),
            patch('stable2609-2', 'skipped', '2027-01-11', '2027-01-14'),
            patch('stable2609-3', 'planned', '2027-02-08', '2027-02-11'),
        ])
        self.assertEqual(summaries_of(release), [
            'stable2609 Cutoff', 'stable2609 Release', 'stable2609 End of Life',
            'stable2609-1 Cutoff', 'stable2609-1 Release', 'stable2609-3 Cutoff', 'stable2609-3 Release'])

    def test_skipped_quarterly_release_has_no_events(self):
        # Its patches stay planned in the registry. They do not happen either.
        release = quarterly_release('skipped', patches=[patch('stable2609-1', 'planned', '2026-11-02', '2026-11-05')])
        self.assertEqual(summaries_of(release), [])

    def test_skipped_monthly_release_has_no_events(self):
        self.assertEqual(summaries_of(monthly_release(state='skipped')), [])

    def test_skipped_lts_release_has_no_events(self):
        self.assertEqual(summaries_of(monthly_release('stable2701', 'skipped', '2027-01-25', '2027-01-28', '2028-01-28', lts=True)), [])

    def test_other_releases_keep_their_events(self):
        summaries = summaries_of(monthly_release(state='skipped'), monthly_release('monthly2703', 'planned', '2027-03-22', '2027-03-25', '2027-04-29'))
        self.assertEqual(summaries, ['monthly2703 Cutoff', 'monthly2703 Release'])

    def test_calendar_without_events(self):
        text = ical_of(monthly_release(state='skipped')).decode()
        self.assertTrue(text.startswith('BEGIN:VCALENDAR'))
        self.assertNotIn('VEVENT', text)


class MonthlyReleaseTest(unittest.TestCase):
    def test_release_has_no_end_of_life_event(self):
        for state in ('planned', 'staging', 'released', deprecated('2027-03-25', 'monthly2703')):
            events = events_of(monthly_release(state=state))
            self.assertEqual([(summary, start, end) for summary, start, end, _ in events], [
                ('monthly2702 Cutoff', date(2027, 2, 22), date(2027, 2, 23)),
                ('monthly2702 Release', date(2027, 2, 25), date(2027, 2, 26)),
            ])

    def test_monthly_release_with_a_stable_name_has_no_end_of_life_event(self):
        # stable2611 and stable2612 are monthly releases: the field decides, not the name.
        release = monthly_release('stable2612', 'planned', '2026-12-14', '2026-12-17', '2027-01-28')
        self.assertEqual(summaries_of(release), ['stable2612 Cutoff', 'stable2612 Release'])

    def test_lts_release_has_an_end_of_life_event(self):
        release = monthly_release('stable2701', 'planned', '2027-01-25', '2027-01-28', '2028-01-28', lts=True)
        self.assertEqual([(summary, start, end) for summary, start, end, _ in events_of(release)], [
            ('stable2701 Cutoff', date(2027, 1, 25), date(2027, 1, 26)),
            ('stable2701 Release', date(2027, 1, 28), date(2027, 1, 29)),
            ('stable2701 End of Life', date(2028, 1, 28), date(2028, 1, 29)),
        ])
        self.assertEqual(description_of('stable2701 End of Life', release), 'End of Life for stable2701' + LINK)

    def test_patches_have_their_events(self):
        release = monthly_release(state='released', patches=[
            patch('monthly2702-1', 'released', '2027-03-04', '2027-03-04'),
            patch('monthly2702-2', 'planned', '2027-03-08', '2027-03-11'),
            patch('monthly2702-3', 'skipped', '2027-03-15', '2027-03-18'),
        ])
        self.assertEqual(events_of(release)[2:], [
            ('monthly2702-1 Cutoff', date(2027, 3, 4), date(2027, 3, 5), 'Cutoff for monthly2702-1 (released)' + LINK),
            ('monthly2702-1 Release', date(2027, 3, 4), date(2027, 3, 5), 'Release of monthly2702-1 (released)' + LINK),
            ('monthly2702-2 Cutoff', date(2027, 3, 8), date(2027, 3, 9), 'Cutoff for monthly2702-2 (planned)' + LINK),
            ('monthly2702-2 Release', date(2027, 3, 11), date(2027, 3, 12), 'Release of monthly2702-2 (planned)' + LINK),
        ])


class ReleaseWeekTest(unittest.TestCase):
    WEEK = ("\n\nRelease week:\n"
            "Monday 2027-02-22: the release branch is cut\n"
            "Tuesday 2027-02-23: Westend is upgraded\n"
            "Wednesday 2027-02-24: the crates are published on crates.io in the evening\n"
            "Thursday 2027-02-25: the release is published on GitHub")

    def test_cutoff_event_of_a_planned_release_lists_the_week(self):
        release = monthly_release()
        self.assertEqual(description_of('monthly2702 Cutoff', release), 'Cutoff for monthly2702 (planned)' + self.WEEK + LINK)

    def test_release_event_does_not_list_the_week(self):
        release = monthly_release()
        self.assertEqual(description_of('monthly2702 Release', release), 'Release of monthly2702 (planned)' + LINK)

    def test_release_that_is_cut_off_lists_the_week(self):
        release = monthly_release(state='staging')
        release['cutoff'] = {'when': '2027-02-22', 'tag': 'polkadot-monthly2702-rc1'}
        self.assertEqual(description_of('monthly2702 Cutoff', release), 'Cutoff for monthly2702 (staging)' + self.WEEK + LINK)

    def test_lts_release_lists_the_week(self):
        release = monthly_release('stable2701', 'planned', '2027-01-25', '2027-01-28', '2028-01-28', lts=True)
        self.assertEqual(calendar.release_week_text(release),
                         "\n\nRelease week:\n"
                         "Monday 2027-01-25: the release branch is cut\n"
                         "Tuesday 2027-01-26: Westend is upgraded\n"
                         "Wednesday 2027-01-27: the crates are published on crates.io in the evening\n"
                         "Thursday 2027-01-28: the release is published on GitHub")

    def test_release_moved_to_another_week_lists_that_week(self):
        release = monthly_release('stable2612', 'planned', '2026-12-14', '2026-12-17', '2027-01-28')
        text = calendar.release_week_text(release)
        self.assertIn('Monday 2026-12-14:', text)
        self.assertIn('Thursday 2026-12-17:', text)

    def test_week_over_the_end_of_a_month(self):
        release = monthly_release(cutoff='2027-03-29', publish='2027-04-01')
        text = calendar.release_week_text(release)
        self.assertIn('Wednesday 2027-03-31:', text)
        self.assertIn('Thursday 2027-04-01:', text)

    def test_release_that_is_out_does_not_list_the_week(self):
        for state in ('released', deprecated('2027-03-25', 'monthly2703')):
            release = monthly_release(state=state)
            self.assertEqual(calendar.release_week_text(release), '')
            self.assertEqual(description_of('monthly2702 Cutoff', release), f'Cutoff for monthly2702 ({calendar.state_text(state)})' + LINK)

    def test_cutoff_on_another_day_than_monday(self):
        release = monthly_release(cutoff='2027-02-23', publish='2027-02-26')
        self.assertEqual(calendar.release_week_text(release), '')
        self.assertEqual(description_of('monthly2702 Cutoff', release), 'Cutoff for monthly2702 (planned)' + LINK)

    def test_release_on_another_day_than_the_thursday_after_the_cutoff(self):
        for publish in ('2027-02-24', '2027-02-26', '2027-03-04'):
            self.assertEqual(calendar.release_week_text(monthly_release(publish=publish)), '')

    def test_quarterly_release_has_no_release_week(self):
        release = quarterly_release('planned')
        release['cutoff'] = {'estimated': '2027-02-22'}
        release['publish'] = {'estimated': '2027-02-25'}
        self.assertEqual(calendar.release_week_text(release), '')


class FileTest(unittest.TestCase):
    def test_main_writes_the_calendar_next_to_the_registry(self):
        with tempfile.TemporaryDirectory() as folder:
            data = {'Polkadot SDK': {'releases': [quarterly_release(), monthly_release()]}}
            (Path(folder) / 'releases-v1.json').write_text(json.dumps(data))
            with contextlib.chdir(folder), contextlib.redirect_stdout(io.StringIO()):
                calendar.main()
            written = (Path(folder) / 'releases-v1.ics').read_bytes()
        self.assertEqual(written, calendar.generate_ical(data))
        self.assertEqual(len(Calendar.from_ical(written).walk('VEVENT')), 5)


if __name__ == '__main__':
    unittest.main()
