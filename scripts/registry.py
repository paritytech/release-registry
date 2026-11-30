"""
Helpers shared by manage.py and the generator scripts.

The generator scripts have a hyphen in their file name and cannot be imported, so the logic they
have in common with manage.py lives here.
"""

import re
from datetime import datetime, timedelta

# A release is named 'stableYYMM' or 'monthlyYYMM', and a patch has its number appended after a
# hyphen: 'stableYYMM-N' or 'monthlyYYMM-N'. Take a name apart with parse_name and the functions
# after it, so that there is one place that knows what a name looks like.
NAME_PATTERN = re.compile(r'(stable|monthly)(2[0-9])(0[1-9]|1[0-2])(?:-([1-9][0-9]*))?')

def is_monthly(release):
    """A release without a `cadence` field is a (legacy) quarterly release."""
    return release.get('cadence', 'quarterly') == 'monthly'

def is_lts(release):
    """A long-term support release: a monthly release that is supported for a year."""
    return release.get('lts') is True

def parse_name(name):
    """
    Takes the name of a release or patch apart: 'stable2611' gives ('stable', 26, 11, None) and
    'monthly2702-1' gives ('monthly', 27, 2, '1'). Fails if it is not such a name.
    """
    match = NAME_PATTERN.fullmatch(name) if isinstance(name, str) else None
    if not match:
        raise ValueError(f"Not the name of a release or patch: {name!r}")
    prefix, year, month, patch = match.groups()
    return prefix, int(year), int(month), patch

def release_sort_key(name):
    """Sort key of a release or patch name: 'stable2611' and 'monthly2702-1' give (26, 11) and (27, 2)."""
    _, year, month, _ = parse_name(name)
    return year, month

def release_of(name):
    """The name of the release a name belongs to: 'monthly2702-1' and 'monthly2702' give 'monthly2702'."""
    prefix, year, month, _ = parse_name(name)
    return f'{prefix}{year:02d}{month:02d}'

def patch_number(name):
    """The number of a patch as a string, '1' for 'monthly2702-1'. None for the name of a release."""
    return parse_name(name)[3]

def date_of(value):
    """
    The date in a date field of the registry. A date field has one of three shapes:
    'YYYY-MM-DD', {'when': 'YYYY-MM-DD', 'tag': ...} or {'estimated': 'YYYY-MM-DD'}.
    """
    if isinstance(value, dict):
        value = value.get('when') or value.get('estimated')
    if not isinstance(value, str):
        raise ValueError(f"Not a date field: {value!r}")
    return datetime.strptime(value, '%Y-%m-%d').date()

def last_full_week_monday(year, month):
    """The Monday of the release week of a month: the last Monday whose Friday is in the same month."""
    last_day = datetime(year + month // 12, month % 12 + 1, 1).date() - timedelta(days=1)
    last_friday = last_day - timedelta(days=(last_day.weekday() - 4) % 7)
    return last_friday - timedelta(days=4)

def release_week(year, month):
    """
    The dates the week rule gives the monthly release of a month: (cutoff Monday, publish Thursday).
    The year has two digits, as in the name of a release.
    """
    cutoff = last_full_week_monday(2000 + year, month)
    return cutoff, cutoff + timedelta(days=3)

def next_month(year, month):
    """The month after (year, month)."""
    return (year + 1, 1) if month == 12 else (year, month + 1)

def monthly_releases(releases):
    """The monthly releases among `releases`, the LTS ones included, oldest first."""
    monthly = [release for release in releases if is_monthly(release)]
    return sorted(monthly, key=lambda release: release_sort_key(release['name']))

def next_publish_date(monthly, release):
    """
    The day the monthly release after `release` is published. From that day on `release` is no
    longer the newest one. Skipped releases do not count. If no later release is planned yet, the
    date comes from the week rule. `monthly` is the result of monthly_releases.
    """
    key = release_sort_key(release['name'])
    skipped = set()
    for other in monthly:
        other_key = release_sort_key(other['name'])
        if other_key <= key:
            continue
        if other['state'] != 'skipped':
            return date_of(other['publish'])
        skipped.add(other_key)

    month = next_month(*key)
    while month in skipped:
        month = next_month(*month)
    return release_week(*month)[1]
