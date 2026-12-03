# Release Registry

[![Current Stable Release](https://raw.githubusercontent.com/paritytech/release-registry/main/badges/polkadot-sdk-latest.svg)](#)&nbsp;&nbsp;[![Next Stable Release](https://raw.githubusercontent.com/paritytech/release-registry/main/badges/polkadot-sdk-next.svg)](#)

Single source of truth regarding past and future releases of the Polkadot SDK.

This repo contains a [releases-v1.json](./releases-v1.json) file that tracks all SDK releases and a [JSON schema](./releases-v1.schema.json) to ensure that it is in canonical format.

This chart shows the released (pink) and planned (grey) releases. The row at the top shows the monthly releases: each one is the current release from the day it is published until the next one is published. Below are the releases with one year of support: the LTS release and the quarterly releases that are still supported. Their long bars are the releases and the small ones are the patches on top of them. An LTS release is in both parts, because it is also the release of its month.

![](.assets/timeline-gantt.png)

## Calendar

Planned and historic release dates. The first table has the monthly releases. An LTS release is one of them and is marked with `(LTS)`. Of the past monthly releases only the newest ones are listed. The second table has the quarterly releases and their patches; it is there as long as one of them is supported. [CALENDAR.md](CALENDAR.md) has both tables in full.

<!-- DO NOT EDIT. Run `just readme` instead. -->

<!-- TEMPLATE BEGIN -->

### Monthly releases

| Version | SemVer | Cutoff | Publish | End of Life | State |
|---------|--------|--------|---------|-------------|-------|
| **monthly2705** | 1.32.0 | 2027-05-24 | 2027-05-27 | 2027-06-24 | Planned |
| **monthly2704** | 1.31.0 | 2027-04-26 | 2027-04-29 | 2027-05-27 | Planned |
| **monthly2703** | 1.30.0 | 2027-03-22 | 2027-03-25 | 2027-04-29 | Planned |
| **monthly2702** | 1.29.0 | 2027-02-22 | 2027-02-25 | 2027-03-25 | Planned |
| **stable2701** (LTS) | 1.28.0 | 2027-01-25 | 2027-01-28 | 2028-01-28 | Planned |
| **stable2612** | 1.27.0 | 2026-12-14 | 2026-12-17 | 2027-01-28 | Planned |
| **stable2611** | 1.26.0 | 2026-11-23 | 2026-11-26 | 2026-12-17 | [Released](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2611) |

### Quarterly releases (legacy schedule)

| Version | SemVer | Cutoff | Publish | End of Life | State |
|---------|--------|--------|---------|-------------|-------|
| **stable2609** | 1.25.0 | 2026-08-17 | 2026-10-12 | 2027-10-01 | [Released](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2609) |
| &nbsp;&nbsp;stable2609-1 | 1.25.1 | 2026-11-02 | 2026-11-02 |  | [Released](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2609-1) |
| &nbsp;&nbsp;stable2609-2 | 1.25.2 | 2026-11-12 | 2026-11-12 |  | [Released](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2609-2) |
| &nbsp;&nbsp;stable2609-3 | 1.25.3 | 2027-01-11 | 2027-01-14 |  | Planned |
| &nbsp;&nbsp;stable2609-4 | 1.25.4 | 2027-02-08 | 2027-02-11 |  | Planned |
| &nbsp;&nbsp;[7 more planned](CALENDAR.md) |  |  | | |
| **stable2606** | 1.24.0 | 2026-05-18 | 2026-07-06 | 2027-07-02 | [Released](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2606) |
| &nbsp;&nbsp;stable2606-4 | 1.24.4 | 2026-11-04 | 2026-11-04 |  | [Released](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2606-4) |
| &nbsp;&nbsp;stable2606-5 | 1.24.5 | 2026-11-05 | 2026-11-05 |  | [Released](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2606-5) |
| &nbsp;&nbsp;stable2606-6 | 1.24.6 | 2026-12-07 | 2026-12-10 |  | Planned |
| &nbsp;&nbsp;stable2606-7 | 1.24.7 | 2027-01-04 | 2027-01-07 |  | Planned |
| &nbsp;&nbsp;[3 more past, 5 more planned](CALENDAR.md) |  |  | | |
| **stable2603** | 1.22.0 | 2026-02-09 | 2026-03-31 | 2027-03-26 | [Released](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2603) |
| &nbsp;&nbsp;stable2603-7 | 1.22.7 | 2026-10-01 | 2026-10-01 |  | [Released](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2603-7) |
| &nbsp;&nbsp;stable2603-8 | 1.22.8 | 2026-10-29 | 2026-10-29 |  | [Released](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2603-8) |
| &nbsp;&nbsp;stable2603-9 | 1.22.9 | 2026-11-23 | 2026-11-26 |  | Planned |
| &nbsp;&nbsp;stable2603-10 | 1.22.10 | 2026-12-28 | 2026-12-31 |  | Planned |
| &nbsp;&nbsp;[6 more past, 2 more planned](CALENDAR.md) |  |  | | |
| **stable2512** | 1.21.0 | 2025-11-17 | 2025-12-22 | 2027-01-01 | [Released](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2512) |
| &nbsp;&nbsp;stable2512-10 | 1.21.10 | 2026-10-19 | 2026-10-22 |  | ~~Cancelled~~ |
| &nbsp;&nbsp;stable2512-11 | 1.21.11 | 2026-11-16 | 2026-11-19 |  | ~~Cancelled~~ |
| &nbsp;&nbsp;stable2512-12 | 1.21.12 | 2026-12-21 | 2026-12-24 |  | Planned |
| &nbsp;&nbsp;[9 more past](CALENDAR.md) |  |  | | |
| **stable2509** | 1.20.0 | 2025-08-18 | 2025-10-08 | 2026-10-02 | ~~[Deprecated](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2509)~~ |
| &nbsp;&nbsp;stable2509-11 | 1.20.11 | 2026-08-13 | 2026-08-13 |  | ~~[Deprecated](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2509-11)~~ |
| &nbsp;&nbsp;stable2509-12 | 1.20.12 | 2026-09-14 | 2026-09-17 |  | ~~Cancelled~~ |
| &nbsp;&nbsp;[10 more past](CALENDAR.md) |  |  | | |
| **stable2506** | 1.19.0 | 2025-05-15 | 2025-07-24 | 2026-06-30 | ~~[Deprecated](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2506)~~ |
| &nbsp;&nbsp;stable2506-11 | 1.19.11 | 2026-05-07 | 2026-05-07 |  | ~~[Deprecated](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2506-11)~~ |
| &nbsp;&nbsp;stable2506-12 | 1.19.12 | 2026-06-10 | 2026-06-10 |  | ~~[Deprecated](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2506-12)~~ |
| &nbsp;&nbsp;[10 more past](CALENDAR.md) |  |  | | |
| **stable2503** | 1.18.0 | 2025-02-17 | 2025-04-08 | 2026-03-31 | ~~[Deprecated](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2503)~~ |
| &nbsp;&nbsp;stable2503-13 | 1.18.13 | 2025-12-22 | 2025-12-25 |  | ~~Cancelled~~ |
| &nbsp;&nbsp;stable2503-14 | 1.18.14 | 2026-01-26 | 2026-01-29 |  | ~~Cancelled~~ |
| &nbsp;&nbsp;[12 more past](CALENDAR.md) |  |  | | |
| **stable2412** | 1.17.0 | 2024-11-06 | 2024-12-17 | 2025-12-16 | ~~[Deprecated](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2412)~~ |
| &nbsp;&nbsp;stable2412-12 | 1.17.12 | 2025-11-17 | 2025-11-20 |  | ~~Cancelled~~ |
| &nbsp;&nbsp;stable2412-13 | 1.17.13 | 2025-12-15 | 2025-12-18 |  | ~~Cancelled~~ |
| &nbsp;&nbsp;[11 more past](CALENDAR.md) |  |  | | |
| **stable2409** | 1.16.0 | 2024-09-02 | 2025-06-12 | 2025-09-25 | ~~[Deprecated](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2409)~~ |
| &nbsp;&nbsp;stable2409-12 | 1.16.12 | 2025-09-11 | 2025-09-11 |  | ~~[Deprecated](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2409-12)~~ |
| &nbsp;&nbsp;stable2409-13 |  | 2025-10-13 | 2025-10-16 |  | ~~Cancelled~~ |
| &nbsp;&nbsp;[11 more past](CALENDAR.md) |  |  | | |
| **stable2407** | 1.15.0 | 2024-04-29 | 2024-04-29 | 2025-04-29 | ~~[Deprecated](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2407)~~ |
| &nbsp;&nbsp;stable2407-9 | 1.15.9 | 2025-04-10 | 2025-04-10 |  | ~~[Deprecated](https://github.com/paritytech/polkadot-sdk/releases/tag/polkadot-stable2407-9)~~ |
| &nbsp;&nbsp;stable2407-10 |  | 2025-05-05 | 2025-05-08 |  | ~~Cancelled~~ |
| &nbsp;&nbsp;[8 more past](CALENDAR.md) |  |  | | |

<!-- TEMPLATE END -->

### Subscribe

Subscribe to the calendar by adding this iCal link to your Google or Apple calendar:

`https://raw.githubusercontent.com/paritytech/release-registry/main/releases-v1.ics`

The calendar has an event for the cutoff and one for the release of every release and patch. LTS and quarterly releases also have one for their end of life. Skipped releases and patches have no events.

 Google has an "From URL" and Apple "New Calendar Subscription" option for this:

 Google            |  Apple
:-------------------------:|:-------------------------:
![](.assets/screenshot-google-cal.png)  |  ![](.assets/screenshot-apple-cal.png)

## Schedule

### Monthly release cycle

Starting with `stable2611`, the Polkadot SDK has a release every month. The release week is the last week of the month whose Monday to Friday all lie in that month:

| Day | Step |
|-----|------|
| Monday | The release branch is cut. This is the `Cutoff` date in the calendar. |
| Tuesday | Westend is upgraded. |
| Wednesday | The crates are published on crates.io in the evening. |
| Thursday | The release is published on GitHub. This is the `Publish` date in the calendar. |

A release can be moved to another week: `stable2612` comes one week earlier, to keep it out of the Christmas week. The exact dates are in the calendar.

- **Support**: a monthly release is supported until the next release is published. That day is its end of life.
- **SemVer**: every release has the minor version of the release before it plus one: `1.26.0` for `stable2611`, `1.27.0` for `stable2612`.
- **Patches**: there is no patch schedule. A patch is published when a fix needs one.
- **Names**: from 2027 on a monthly release is named `monthlyYYMM`, for example `monthly2702`, and its patches `monthly2702-1`, `monthly2702-2` and so on. `stable2611` and `stable2612` are monthly releases that were named before this rule.

### Long-term support (LTS)

An LTS release is supported for one year from the day it is published. It is the release of its month: it goes through the same release week as a monthly release, and it keeps the `stable` name, `stableYYMM`. For now there is one LTS release, `stable2701`. Like a monthly release it has no patch schedule: a patch is published when a fix needs one.

### Quarterly releases (legacy)

Until `stable2609` the Polkadot SDK had a `stableYYMM` release every 3 months. Each of them is supported for one year through a monthly patching schedule. They went through a 1.5 month QA period before being published, which explains the difference between their `Cutoff` and `Publish` dates.

No new quarterly release is planned. The last four keep their patching schedule until their end of life:

| Release | End of Life |
|---------|-------------|
| `stable2512` | 2027-01-01 |
| `stable2603` | 2027-03-26 |
| `stable2606` | 2027-07-02 |
| `stable2609` | 2027-10-01 |

#### Monthly patching schedule

Patches have the tag format `stableYYMM-PATCH` where `PATCH` ranges from 1 to 99. There is no zero padding present, example: `stable2407-1` or `stable2409-10`.

The patching schedule of each stable release is assigned a week of the month. This works well, since there can be at most four stable releases maintained at once.  For example: release `stable2407` is always patched in the first week of a month. This means that on the first Monday of each month, a new patch is cut off, and on the first Thursday after that Monday, it is published.

![Monthly Patching](./.assets/monthly-patching.png)

## Goals

The two main goals of this repo are to improve:
- **Communication**: clear information about past and upcoming releases. Hoarding information inside Parity is not helpful. This repo aims to make it easier for the Polkadot Ecosystem to know what's going on. This can be helpful to all departments; developers, marketing, devops, security etc.
- **Expectations**: set clear expectations by having a public schedule. Know when what is coming.

## Maintenance

All changes to the JSON go through [manage.py](./scripts/manage.py): either with the `just` commands below, or with the workflows in the Actions tab, which run the same commands and open a PR against `main`. After a local change, run `just`. It checks the JSON against the schema and updates the README, the calendar, the badges and the chart.

A command that does not fit fails with an error and leaves the JSON as it is. This is the case for:

- a release or patch that does not exist,
- a release that is already out and would be planned, cut off, skipped or published again,
- a release that was never published and would be deprecated,
- a patch that would be published before its release,
- a monthly release that would not be published after the one before it.

### Maintaining monthly releases

Releases from `stable2611` on are monthly and have `"cadence": "monthly"` in the JSON. From 2027 on, the name tells what a release is:

- `monthlyYYMM` is a monthly release, for example `monthly2702`. Its patches are `monthly2702-1`, `monthly2702-2` and so on.
- `stableYYMM` is a long-term support (LTS) release, for example `stable2701`. See [LTS releases](#lts-releases).

`stable2611` and `stable2612` are monthly releases that were named before this rule.

Most of the data of a monthly release follows from rules, so it does not have to be typed in:

- **Dates**: the cutoff is the last Monday of the month whose Friday is still in the same month. The release is published on the Thursday of that week.
- **SemVer**: every release has the minor version of the release before it plus one, for example `1.28.0` for `stable2701` and `1.29.0` for `monthly2702`.
- **End of life**: a release is supported until the next one is published.
- **Planning**: the next six releases are always planned.

#### Publishing a release

In a normal month this is the only step. On the day the release is published on GitHub, run:

```bash
just publish monthly2702 2027-02-25
```

Or trigger the **New release** workflow (`.github/workflows/new-release.yml`) with the release name and the date. This marks the release as released, deprecates the monthly release before it and plans one more release, so that six stay planned.

A release can only be published once the monthly releases before it are published or skipped. If it comes out on or after the day the next release is planned for, move or skip that one first.

#### Moving a release to another week

Pass the new cutoff date. It has to be a Monday, and the publish date becomes the Thursday of that week:

```bash
just plan monthly2703 2027-03-15
```

The new publish date has to lie between those of the releases before and after it. To move a release further, move or skip its neighbour first.

The **Plan release** workflow (`.github/workflows/plan-release.yml`) does the same. It takes the release name, the cutoff date and optionally a node version. The node version is only needed for a first monthly release, which has no previous one to derive it from.

#### Skipping a release

```bash
just skip monthly2703
```

Or trigger the **Skip release** workflow (`.github/workflows/skip-release.yml`). A skipped release does not use up a version number: the planned releases after it move down by one minor version. To bring a skipped release back, plan it again with `just plan`. That is no longer possible once a later release is cut off or released.

#### Publishing with a different SemVer

If a release gets another version than the planned one, for example a new major version, pass it when publishing. The planned releases after it follow from that version:

```bash
just publish monthly2703 2027-03-25 2.0.0
```

#### Correcting a publish date

A release that is already released is not published a second time: `just publish monthly2702 ...` fails, so that a patch whose number was left off its name does not change the release. To correct the date of a release, say so with `--correct`:

```bash
python3 scripts/manage.py release publish monthly2702 2027-02-26 --correct
```

For a monthly release this also moves the deprecation of the release it replaced to the new date. A SemVer can be passed as well. Quarterly releases are corrected with the same command.

#### Patches

Monthly releases have no patch schedule. If one needs a patch, announce it with `plan` and record it with `publish` once it is out. `publish` alone is enough if the patch was not announced:

```bash
just plan monthly2702-1 2027-03-04
just publish monthly2702-1 2027-03-04
```

#### LTS releases

An LTS release takes the place of the monthly release of its month: `stable2701` is the release of January 2027, and there is no `monthly2701`. It is cut and published like a monthly release, with the same commands, and it has the next minor version. Two things are different:

- **End of life**: it is supported for one year from the day it is published. The next monthly release does not deprecate it. Deprecate it by hand at its end of life, see [Release Deprecation](#release-deprecation).
- **Patches**: none are planned. Plan single patches as for a monthly release, or give it the patch schedule of a quarterly release with `just backfill stable2701 <date of the first patch cutoff>`.

Planning a release with a `stable` name plans an LTS release. A month has only one release, so to turn a month that already has a monthly release into an LTS release, remove that one first:

```bash
python3 scripts/manage.py remove monthly2801
just plan stable2801 2028-01-24
```

#### Other commands

```bash
just plan-ahead               # plan releases until six are planned, e.g. after a skip
just recommend stable2609 2   # set the recommended release, the patch number is optional
```

The recommended release is what the "Latest Release" badge shows. It is set by hand. It only moves by itself if it points to a monthly release that is replaced by the next one.

### Maintaining quarterly releases (legacy)

`stable2512`, `stable2603`, `stable2606` and `stable2609` are the last quarterly releases. They keep their monthly patching schedule until their end of life, and no new quarterly release is planned. The commands below remain for them.

#### Release Planning
(how to add a new quarterly release to the json)

First, check the calendar when about 3 months passed from the publish date of the last release. Then subtract about 1.5 months from that and call the plan command with that date. Releases are planned as monthly ones unless `--cadence quarterly` is given:

```bash
python3 scripts/manage.py release plan stable2412 2024-11-06 1.17.0 --cadence quarterly
```

Then figure out when the first patch date should be; you have to select a Monday for the patching schedule to be calculated (errors if not a Monday). You should select either a week that is empty and has no schedule, or the one where the oldest release is currently being patched.  
The script will then count the how many-th monday of the month it is and begin lining it up with the months like in the image above.

Example where we want the first patch to be cut off on 2024-07-29:

```bash
python3 scripts/manage.py backfill-patches stable2407 --start-date 2024-07-29
```

Then update the README to see the changes by running `just`.

#### Release Cutoff / Publish

Run this command to cut off a release or patch:

```bash
python3 scripts/manage.py release cutoff stable2407-2 2024-09-02
```

With `publish` likewise.

Publishing can also be done on GitHub: trigger the **New release** workflow (`.github/workflows/new-release.yml`) from the Actions tab. It takes the release name and date as inputs, runs the `publish` command, regenerates all derived files, and opens a PR against `main`.

#### Release Deprecation

Once a quarterly or LTS release reaches its end of life, deprecate it and point users at its successor. Already released patches get marked as deprecated too, while the remaining planned ones are skipped. Only a release that was published can be deprecated:

```bash
python3 scripts/manage.py deprecate stable2509 2026-09-21 stable2606
```

Deprecating can also be done on GitHub: trigger the **Deprecate release** workflow (`.github/workflows/deprecate-release.yml`) from the Actions tab. It takes the release name, deprecation date and the release to use instead as inputs, runs the `deprecate` command, regenerates all derived files, and opens a PR against `main`.

## Automation

Two scripts are currently in place to:

- [manage.py](./scripts/manage.py) - manage the releases json file (plan, cutoff, publish, etc)
- [update-readme.py](./scripts/update-readme.py) - updates the README.md file with the data from the releases.json file
- [update-calendar.py](./scripts/update-calendar.py) - generates an iCal file from the releases.json file
- [update-badges.py](./scripts/update-badges.py) - re-generate the badges in the `badges` folder for downstream use.
