"""
Updates the iCal calendar file in the root directory. Just run it in the top level dir in its stock
configuration:

    python scripts/update-calendar.py

Every release and patch has an event for its cutoff and one for its release. A release with a year
of support, which is an LTS or a quarterly release, also has one for its end of life. A monthly
release has none: it ends on the day the next release is published. A skipped release or patch
has no events.
"""

import json
from datetime import timedelta
from icalendar import Calendar, Event

import registry

# The days of the release week of a monthly release, counted from the Monday of its cutoff.
RELEASE_WEEK = [
	(0, "Monday", "the release branch is cut"),
	(1, "Tuesday", "Westend is upgraded"),
	(2, "Wednesday", "the crates are published on crates.io in the evening"),
	(3, "Thursday", "the release is published on GitHub"),
]

def state_text(state):
	"""The state of a release or patch as one word: 'planned', 'released', 'deprecated' and so on."""
	if isinstance(state, dict) and 'deprecated' in state:
		return 'deprecated'
	return state

def release_week_text(release):
	"""
	The days of the release week of an upcoming monthly release, for the description of its cutoff
	event. Empty for a release that is not on the weekly routine: one that is not monthly, or whose
	cutoff is not a Monday or whose release is not on the Thursday after it. Also empty once the
	release is out: the registry does not record on which days the steps were done.
	"""
	if not registry.is_monthly(release) or release['state'] not in ('planned', 'staging'):
		return ""

	cutoff = registry.date_of(release['cutoff'])
	publish = registry.date_of(release['publish'])
	if cutoff.weekday() != 0 or publish != cutoff + timedelta(days=3):
		return ""

	lines = [f"{day} {cutoff + timedelta(days=offset)}: {what}" for offset, day, what in RELEASE_WEEK]
	return "\n\nRelease week:\n" + "\n".join(lines)

def create_event(name, start_date, end_date=None, description=""):
	event = Event()
	event.add('summary', name)
	event.add('dtstart', start_date)
	if end_date:
		event.add('dtend', end_date)
	else:
		event.add('dtend', start_date + timedelta(days=1))  # Make it an all-day event
	description += "\n\nFull Calendar: https://github.com/paritytech/release-registry/blob/main/CALENDAR.md#calendar"
	event.add('description', description)
	return event

def generate_ical(data):
	cal = Calendar()
	cal.add('prodid', '-//Polkadot SDK Release Calendar//EN')
	cal.add('version', '2.0')

	sdk_data = data['Polkadot SDK']

	for release in sdk_data['releases']:
		# A skipped release does not happen, and neither do its patches.
		if release['state'] == 'skipped':
			continue

		release_name = release['name']
		release_state = state_text(release['state'])

		# Release cutoff event
		cutoff_date = registry.date_of(release['cutoff'])
		description = f"Cutoff for {release_name} ({release_state})" + release_week_text(release)
		cal.add_component(create_event(f"{release_name} Cutoff", cutoff_date, description=description))

		# Release publish event
		publish_date = registry.date_of(release['publish'])
		cal.add_component(create_event(f"{release_name} Release", publish_date, description=f"Release of {release_name} ({release_state})"))

		# End of life event. A monthly release that is not an LTS release is supported until the
		# next release is published, so its end of life is the release event of that one.
		if registry.is_lts(release) or not registry.is_monthly(release):
			eol_date = registry.date_of(release['endOfLife'])
			cal.add_component(create_event(f"{release_name} End of Life", eol_date, description=f"End of Life for {release_name}"))

		# Patch events
		for patch in release.get('patches', []):
			if patch['state'] == 'skipped':
				continue

			patch_name = patch['name']
			patch_state = state_text(patch['state'])

			# Patch cutoff event
			patch_cutoff_date = registry.date_of(patch['cutoff'])
			cal.add_component(create_event(f"{patch_name} Cutoff", patch_cutoff_date, description=f"Cutoff for {patch_name} ({patch_state})"))

			# Patch publish event
			patch_publish_date = registry.date_of(patch['publish'])
			cal.add_component(create_event(f"{patch_name} Release", patch_publish_date, description=f"Release of {patch_name} ({patch_state})"))

	return cal.to_ical()

def main():
	# Load JSON data
	with open('releases-v1.json', 'r') as f:
		data = json.load(f)

	# Generate iCal
	ical_data = generate_ical(data)

	# Write to file
	with open('releases-v1.ics', 'wb') as f:
		f.write(ical_data)

	print("iCal file 'releases-v1.ics' has been generated.")

if __name__ == '__main__':
	main()
