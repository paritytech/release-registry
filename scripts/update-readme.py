"""
Updates the release tables between the template markers of README.md. Run it in the top level dir:

    python scripts/update-readme.py

CALENDAR.md has the same tables with nothing left out:

    python scripts/update-readme.py --max-patches 99 --max-past-monthly 99 --history --output CALENDAR.md

There are two tables: one for the releases of the monthly train (monthly and LTS releases) and one
for the quarterly (legacy) releases.
"""

import argparse
import json
import re
import sys
from typing import Dict, Any, List

import registry

TABLE_HEADER = "| Version | SemVer | Cutoff | Publish | End of Life | State |\n" \
               "|---------|--------|--------|---------|-------------|-------|\n"

def format_date(date_info: Any) -> str:
    if isinstance(date_info, str):
        return date_info
    elif 'estimated' in date_info:
        return date_info.get('estimated', 'N/A')
    elif 'when' in date_info:
        return date_info['when']
    return 'N/A'

def format_state(state: Any) -> str:
    if isinstance(state, str):
        return state.capitalize()
    elif isinstance(state, dict) and 'deprecated' in state:
        return f"Deprecated"
    return 'N/A'

def link_to_changelog(name: str, publish: Any, cutoff: Any, is_deprecated: bool, is_skipped: bool) -> str:
    tag = None
    if isinstance(publish, dict) and 'tag' in publish:
        tag = publish['tag']
    elif isinstance(cutoff, dict) and 'tag' in cutoff:
        tag = cutoff['tag']

    if is_skipped:
        name = 'Cancelled'

    if tag:
        name_with_link = f"[{name}](https://github.com/paritytech/polkadot-sdk/releases/tag/{tag})"
    else:
        name_with_link = name

    strikethrough = is_deprecated or is_skipped
    return f"~~{name_with_link}~~" if strikethrough else name_with_link

def is_planned(item: Dict[str, Any]) -> bool:
    return item['state'] == 'planned'

def is_deprecated(item: Dict[str, Any]) -> bool:
    return isinstance(item['state'], dict) and 'deprecated' in item['state']

def generate_row(item: Dict[str, Any], is_patch: bool = False) -> str:
    state = format_state(item['state'])
    state = link_to_changelog(state, item['publish'], item['cutoff'], state.lower() == 'deprecated', state.lower() == 'skipped')
    name = f"{'&nbsp;&nbsp;' if is_patch else ''}{item['name']}"
    cutoff = format_date(item['cutoff'])
    publish = format_date(item['publish'])
    end_of_life = format_date(item.get('endOfLife', '-'))
    semver = item.get('semver', '')
    bold = '' if is_patch else '**'
    lts = ' (LTS)' if registry.is_lts(item) else ''

    return f"| {bold + name + bold + lts} | " \
           f"{semver} | " \
           f"{cutoff} | { publish } | " \
           f"{end_of_life if not is_patch else ''} | {state} |"

def release_rows(release: Dict[str, Any], max_patches: int) -> str:
    """
    The row of a release, followed by the rows of its patches. Of the patches that are not planned
    any more and of the planned ones, `max_patches` each are listed. A last row says how many more
    there are.
    """
    rows = generate_row(release) + '\n'

    patches = release.get('patches', [])
    past_patches = [p for p in patches if not is_planned(p)]
    future_patches = [p for p in patches if is_planned(p)]

    # Handle past patches (newest to oldest)
    sorted_past_patches = sorted(past_patches, key=lambda x: int(registry.patch_number(x['name'])))

    for patch in sorted_past_patches[-max_patches:]:
        rows += generate_row(patch, is_patch=True) + '\n'

    # Handle future patches
    for patch in future_patches[:max_patches]:
        rows += generate_row(patch, is_patch=True) + '\n'

    if len(past_patches) > max_patches or len(future_patches) > max_patches:
        if len(past_patches) > max_patches:
            rows += f"| &nbsp;&nbsp;[{len(past_patches) - max_patches} more past"
        if len(past_patches) > max_patches and len(future_patches) > max_patches:
            rows += ", "
        elif len(past_patches) <= max_patches:
            rows += "| &nbsp;&nbsp;["
        if len(future_patches) > max_patches:
            rows += f"{len(future_patches) - max_patches} more planned"
        rows += "](CALENDAR.md) |  |  | | |\n"

    return rows

def newest_first(releases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return sorted(releases, key=lambda release: registry.release_sort_key(release['name']), reverse=True)

def monthly_table(releases: List[Dict[str, Any]], max_patches: int, max_past: int) -> str:
    """
    The table of the monthly train, newest release first: the upcoming releases, the newest one
    that is out, and the past ones before it. Of the past ones only the newest `max_past` are
    listed. An LTS release is not counted as past while it is supported: it stays in the table
    until it is deprecated. Where releases are left out, a row says how many.
    """
    releases = newest_first(releases)
    newest_out = next((i for i, release in enumerate(releases)
                       if release['state'] == 'released' or is_deprecated(release)), len(releases))

    table = TABLE_HEADER
    for release in releases[:newest_out + 1]:
        table += release_rows(release, max_patches)

    listed = 0
    left_out = 0
    for release in releases[newest_out + 1:]:
        supported_lts = registry.is_lts(release) and not is_deprecated(release) and release['state'] != 'skipped'
        if supported_lts or listed < max_past:
            table += more_past_row(left_out)
            left_out = 0
            table += release_rows(release, max_patches)
            if not supported_lts:
                listed += 1
        else:
            left_out += 1

    return table + more_past_row(left_out)

def more_past_row(left_out: int) -> str:
    """The row that stands in the monthly table for `left_out` past releases. Nothing for none."""
    return f"| [{left_out} more past](CALENDAR.md) |  |  |  |  |  |\n" if left_out else ""

def quarterly_table(releases: List[Dict[str, Any]], max_patches: int) -> str:
    table = TABLE_HEADER
    for release in newest_first(releases):
        table += release_rows(release, max_patches)
    return table

def generate_markdown_table(data: Dict[str, Any], max_patches=2, max_past_monthly=3, history=False) -> str:
    """
    The two tables, each under its heading. A table without releases is left out. Without `history`
    the quarterly table is also left out once none of its releases is supported any more.
    """
    releases = data["Polkadot SDK"]['releases']
    monthly = [release for release in releases if registry.is_monthly(release)]
    quarterly = [release for release in releases if not registry.is_monthly(release)]

    sections = []
    if monthly:
        sections.append("### Monthly releases\n\n" + monthly_table(monthly, max_patches, max_past_monthly))

    quarterly_ended = all(is_deprecated(release) or release['state'] == 'skipped' for release in quarterly)
    if quarterly and (history or not quarterly_ended):
        sections.append("### Quarterly releases (legacy schedule)\n\n" + quarterly_table(quarterly, max_patches))

    return "\n".join(sections)

def update_readme(markdown_table: str, output) -> None:
    with open(output, 'r+') as file:
        content = file.read()
        # A function as the replacement: the table is put in as it is, and a backslash in it is
        # not read as a reference to a group.
        updated_content, count = re.subn(
            r'(<!-- TEMPLATE BEGIN -->).*?(<!-- TEMPLATE END -->)',
            lambda match: match.group(1) + '\n\n' + markdown_table + '\n' + match.group(2),
            content,
            flags=re.DOTALL
        )
        if count == 0:
            raise ValueError(f"'{output}' has no '<!-- TEMPLATE BEGIN -->' and '<!-- TEMPLATE END -->' markers to put the tables between.")
        file.seek(0)
        file.write(updated_content)
        file.truncate()
    print(f"{output} has been updated successfully.")

def main(max_patches, max_past_monthly, history, output) -> None:
    try:
        with open('releases-v1.json', 'r') as file:
            json_data = json.load(file)
    except FileNotFoundError:
        sys.exit("Error: 'releases-v1.json' file not found.")
    except json.JSONDecodeError:
        sys.exit("Error: Invalid JSON format in 'releases-v1.json'.")

    markdown_table = generate_markdown_table(json_data, max_patches, max_past_monthly, history)
    try:
        update_readme(markdown_table, output)
    except FileNotFoundError:
        sys.exit(f"Error: '{output}' file not found.")
    except ValueError as error:
        sys.exit(f"Error: {error}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--max-patches", type=int, default=2, help="Maximum number of patches to display for each release.")
    parser.add_argument("--max-past-monthly", type=int, default=3, help="Maximum number of past monthly releases to display.")
    parser.add_argument("--history", action="store_true", help="Keep the table of the quarterly releases when none of them is supported any more.")
    parser.add_argument("--output", type=str, default="README.md", help="Output file to write the updated README to.")
    args = parser.parse_args()
    main(max_patches=args.max_patches, max_past_monthly=args.max_past_monthly, history=args.history, output=args.output)
