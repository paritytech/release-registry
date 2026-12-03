# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this repo is

The single source of truth for Polkadot SDK release schedules. The authoritative data is `releases-v1.json`, validated against `releases-v1.schema.json`. Every other tracked artifact (`README.md` table, `CALENDAR.md`, `releases-v1.ics`, `badges/*.svg`, `.assets/timeline-gantt.png`) is generated from that JSON — never edit them by hand.

## Common commands

The generator scripts, the schema check and the tests run inside the local `venv/`, created from `scripts/requirements.txt` on the first `just` invocation and reinstalled whenever that file changes. `manage.py` only needs the standard library and runs with the system `python3`.

Validate the JSON and regenerate every derived artifact (README table, CALENDAR.md, ICS, badges, Gantt PNG):
```bash
just            # equivalent to: just venv validate readme calendar badges gantt
```

Individual targets: `just validate`, `just readme`, `just calendar`, `just badges`, `just gantt`. `just test` runs the unit tests (`scripts/test_*.py`).

Mutate `releases-v1.json` via `scripts/manage.py` (also wrapped by Justfile recipes):
```bash
just publish monthly2702 2027-02-25     # mark a release or patch released; see "Monthly cadence" for what else it does
just plan monthly2703 2027-03-15        # plan or move a monthly release; the cutoff date MUST be a Monday
just plan stable2611 2026-11-23 1.26.0   # semver: only for a monthly release that has none before it
just plan monthly2702-1 2027-03-04      # announce a single patch
just skip monthly2703                   # skip a release or patch
just plan-ahead                          # plan monthly releases until six are planned
just recommend stable2609 2              # set `recommended`; the patch number is optional
just cutoff stable2609-3 2027-01-11      # mark a release/patch cut off (state `staging`); not part of the monthly routine
just deprecate stable2407 2025-04-29 stable2503
just backfill stable2407 2024-07-29      # quarterly and LTS only: generate 13 planned patches; date MUST be a Monday
```

Two things can only be done with `manage.py` directly:
- planning a quarterly release: `python3 scripts/manage.py release plan stable2412 2024-11-06 1.17.0 --cadence quarterly`
- changing the publish date of a release that is already released: `python3 scripts/manage.py release publish monthly2702 2027-02-26 --correct`

After any data change, run `just` to refresh derived files — CI fails the PR otherwise (see `.github/workflows/update-files.yml`).

## Architecture

**Data model** (`releases-v1.schema.json`):
- Top-level keys are projects: `"Polkadot SDK"` and `"Fellowship Runtimes"`.
- Each project has `recommended`, `changelog` (URL with `$TAG` placeholder), and `releases[]`.
- A `release` is a `stableYYMM` or `monthlyYYMM` entry with `cutoff`, `publish`, `endOfLife`, `state`, and an optional `patches[]` list.
- `cadence` is `"monthly"` for the releases from `stable2611` on. A release without the field is a legacy quarterly release; test it with `registry.is_monthly`. `lts: true` marks a long-term support release (`registry.is_lts`): a release of the monthly train with one year of support.
- A `patch` is `<release>-N` (N ≥ 1, no zero padding): `stable2609-3`, `monthly2702-1`.
- **Names have two prefixes** (`stable`, `monthly`), so the text of a name says nothing about its order: `monthly2702` sorts before `stable2701`. Sort by `release_sort_key`, and take a name apart with `parse_name`, `release_of` and `patch_number` in `scripts/registry.py` instead of matching `stable` or splitting by hand.
- Date fields are either an exact `{when, tag}` / ISO date string, or `{estimated: "YYYY-MM-DD"}`. Code that reads dates must handle both shapes — see `date_of` in `scripts/registry.py` and `format_date` in `scripts/update-readme.py`.
- `state` is one of `planned | staging | released | skipped`, or an object `{deprecated: {since, useInstead}}`. Same dual-shape pattern. Never write another state: `paritytech/deployment-tracker` parses this file and rejects anything else. Fields it does not know are fine.

**Monthly cadence** (encoded in `manage.py`):
- Names: from 2027 on a monthly release is `monthlyYYMM` and an LTS release is `stableYYMM` (`monthly_release_name`, `is_lts_name`). `stable2611` and `stable2612` are monthly releases named before that. `plan` of a new `stableYYMM` name (2027 or later) therefore creates an LTS release; there is no flag for it.
- A month has one release of the monthly train, either a monthly or an LTS one (`check_new_monthly_name`; `sync_monthly_chain` fails on a file that has two). The LTS release `stable2701` is the release of January 2027 and there is no `monthly2701`.
- LTS release: it takes part in the chain below like a monthly release (dates, semver, it replaces the release before it), but its `endOfLife` is its publish date plus 365 days, set by `plan` and `publish` and otherwise left alone, so a date set by hand stays. The next release does not deprecate it: that is done by hand with `deprecate`. No patches are planned for it; `backfill-patches` accepts it when it is named.
- Week rule: the cutoff is the last Monday whose Friday is in the same month (`last_full_week_monday`), publish is that Thursday (cutoff + 3 days). `plan` rejects a cutoff that is not a Monday.
- Publish dates follow the order of the names: `sync_monthly_chain` fails if a release that is not skipped is not published after the one before it (`check_publish_order`). So a date given to `plan` or `publish` has to lie between the publish dates of the neighbouring releases, and a file with releases out of order is refused by every command.
- `sync_monthly_chain` runs before every save and re-derives two things for the monthly releases, in name order and ignoring skipped ones: `endOfLife` is the publish date of the next release (from the week rule if none is planned), and the semver of each `planned` release is the minor version of the one before it plus one. Releases in other states keep their semver, so the one recorded at publish is what the planned ones follow. It also gives every patch of a monthly release the major and minor version of its release.
- `publish` of a monthly release also deprecates the earlier released monthly releases (their `endOfLife` becomes the publish date), runs `plan_ahead` so that six stay planned, and moves `recommended` if it pointed at a release it deprecated. It refuses to run while an earlier monthly release is `planned` or `staging`. An explicit semver is recorded. Publishing a released release again, with `--correct`, corrects the date (and the semver, if one is given) and the deprecation it caused.
- `plan` takes a semver only to confirm the derived one, or to set it for a monthly release with none before it. `skip` removes the semver, so the planned releases after it move down by one.
- A monthly release cannot join the schedule (new, or planned again after a skip) behind one that is already cut off or released (`check_not_overtaken`).
- Monthly releases have no patch schedule: `backfill-patches` rejects them. A patch is added with `plan` or `publish` of `<release>-N` and gets its semver from the release.
- Tags follow the name: `polkadot-<name>` for a release or patch, `polkadot-<name>-rc1` at cutoff.

**Guards for both cadences** (in `manage.py`; they exist because the workflows pass free-text names):
- `RELEASE_ACTIONS` lists the states in which a release accepts each action: a released or deprecated one can no longer be planned, cut off or skipped, one that is cut off can no longer be planned, and only a released (or already deprecated) one can be deprecated.
- Publishing a released release again is a correction and needs `--correct` (`check_publish_again`). Without the flag it is rejected, because the name of a patch with its number left off is the name of its release. The flag is given to `manage.py` directly; the workflows have no input for it.
- A patch can only be cut off or published once its release is released (or deprecated); planning one is always possible.
- `remove`, `remove-patches`, `deprecate` and `recommend` take a release and reject the name of a patch.
- An unknown release or patch, like every other rejected input, ends with `Error: ...` and exit status 1, and leaves the file untouched.

**Quarterly cadence** (legacy, the releases up to `stable2609`):
- Stable releases publish ~1.5 months after cutoff (`new_quarterly_release` adds 45 days, bumps to Monday if the publish date lands on a weekend).
- `endOfLife` defaults to publish + 365 days.
- `backfill-patches` requires a Monday start date and lays out 13 monthly patches by computing the "Nth Monday of the month" once and reusing that ordinal each subsequent month (`get_nth_monday` / `next_nth_monday`). Cutoff Monday → publish Thursday (cutoff + 3 days).
- `deprecate` marks the release deprecated, converts already-`released` patches to deprecated, and flips the remaining `planned` and `staging` patches to `skipped`. The publish of a monthly release does the same to the monthly release it replaces.

**Scripts** (all read `releases-v1.json`; the generators are idempotent):
- `scripts/registry.py` — helpers shared by `manage.py` and the generators: the name pattern and its parser, `is_monthly`, `is_lts`, `date_of`, the week rule and `next_publish_date`. The generators have a hyphen in their file name and cannot import from each other.
- `scripts/validate.py` — checks the JSON against the schema, including the `date` format.
- `scripts/update-readme.py` — rewrites the tables between the `<!-- TEMPLATE BEGIN -->` / `<!-- TEMPLATE END -->` markers in `README.md`: "Monthly releases" (the monthly train, an LTS release marked `(LTS)`) and "Quarterly releases (legacy schedule)", each newest first with the patches below their release. The README lists `--max-patches` past and planned patches per release (default 2) and `--max-past-monthly` monthly releases older than the newest one that is out (default 3); a supported LTS release is always listed, and a row `[N more past](CALENDAR.md)` stands where releases are left out. The quarterly table is dropped once none of its releases is supported any more, unless `--history` is given. `just readme` writes CALENDAR.md with `--max-patches 99 --max-past-monthly 99 --history`, so nothing is left out there. A missing file or missing markers end with `Error: ...` and exit status 1.
- `scripts/update-calendar.py` — emits `releases-v1.ics`: a Cutoff and a Release event for every release and patch, and an End of Life event for the releases with a year of support (LTS and quarterly). A monthly release has none, because it ends when the next release is published. A skipped release (with its patches) or patch has no events. The cutoff event of an upcoming monthly or LTS release lists the days of its release week (`RELEASE_WEEK`), if its dates are a Monday and the Thursday after it.
- `scripts/update-badges.py` — writes SVGs into `badges/` (recommended release, and the planned release that is published next). Names go through `badge_text`, because a single `-` separates the parts of a shields.io badge.
- `scripts/update-gantt.py` — renders `.assets/timeline-gantt.png` (matplotlib + pandas + plotly stack; `weasyprint`/`pillow` pulled in by the larger toolchain). Two panels on one time axis: the monthly releases as one row of segments (publish date to end of life, deprecated ones included, patches as markers below), and the supported LTS and quarterly releases as one row per release and patch. An LTS release is in both: a segment until the next release is published, and a row for its year of support. Skipped releases are left out, and a panel with nothing to show is dropped. After changing it, look at the image: the tests only check its data and that it draws.
- `scripts/test_manage.py`, `scripts/test_registry.py`, `scripts/test_validate.py`, `scripts/test_gantt.py`, `scripts/test_badges.py`, `scripts/test_readme.py`, `scripts/test_calendar.py` — unit tests (stdlib `unittest`). The first drives `manage.py` through its command line on a temporary file. Extend them when changing `manage.py`, the schema or a generator.

## Conventions when editing

- `releases-v1.json` is the only file you should hand-edit for release data. Prefer running the `manage.py` / `just` commands over editing JSON directly so validation, the derived monthly fields and patch-generation stay consistent.
- The README tables between the template markers are auto-generated. If you need to change the prose, edit outside the markers; if you need to change table formatting, edit `update-readme.py`. The "Schedule" section of the README is prose: it describes the release week in the same words as `RELEASE_WEEK` in `update-calendar.py`, and repeats the end-of-life dates of the last four quarterly releases, so keep them in line by hand.
- Version regex enforced by `validate_version` (`registry.NAME_PATTERN`): `(stable|monthly)2[0-9](0[1-9]|1[0-2])(-[1-9][0-9]*)?`. The schema limits the year to `2[4-9]`.
- CI runs `just test` and `just`, then fails on any change or untracked file except `.assets/timeline-gantt.png`; that PNG is intentionally excluded from the change check, so don't gate logic on it. Scripts must not leave files behind (`__pycache__/` is ignored).
- The four manual workflows (new, plan, skip, deprecate release) only collect inputs and call the reusable `.github/workflows/reusable-release-pr.yml`, which runs the `just` recipes, regenerates files, commits, pushes and opens the PR. Commits are signed as ParityReleases with the release team's KMS-held GPG key via pgpkms (secrets from the `release` environment, same mechanism as polkadot-sdk) because the paritytech org ruleset on `main` blocks merging PRs with unsigned commits and auto-merge cannot bypass it. New workflows that commit should go through `reusable-release-pr.yml`; human commits must be signed too. Both it and the PR check install the toolchain via `.github/actions/setup-toolchain` so they regenerate files identically.
