"""
This script updates the SVG files in the badges folder.

Just run it in its stock configuration from the root folder:

    python scripts/update-badges.py

"""

import json
import os
import requests
from datetime import datetime

import registry

def badge_text(text):
    """
    Escapes a text for the path of a shields.io badge. There a single '-' separates the label, the
    message and the colour, and a single '_' stands for a space.
    """
    return text.replace('-', '--').replace('_', '__')

def download(url, filename):
    print(f"Downloading {url}")
    response = requests.get(url)

    if response.status_code == 200:
        with open(filename, 'wb') as file:
            file.write(response.content)
            print(f"Downloaded {filename}")
    else:
        raise Exception(f"Failed to download SVG. Status code: {response.status_code}")

def update_latest():
    releases = json.load(open("releases-v1.json"))
    recommended = releases["Polkadot SDK"]["recommended"]

    latest = badge_text(recommended['release'])
    if 'patch' in recommended:
        latest += f"_{recommended['patch']}"

    latest_url = f"https://img.shields.io/badge/Latest%20Release-{latest}-green"
    latest_name = "badges/polkadot-sdk-latest.svg"
    download(latest_url, latest_name)

def find_next_unreleased_release(releases):
    # The upcoming release that is published first. The order in the file does not matter.
    upcoming = [release for release in releases if release['state'] in ['planned', 'staging']]
    return min(upcoming, key=lambda release: registry.date_of(release['publish']), default=None)

def format_date(date_info):
    if isinstance(date_info, dict):
        if 'estimated' in date_info:
            date_str = date_info['estimated']
        elif 'when' in date_info:
            date_str = date_info['when']
        else:
            return "Unknown"
    else:
        date_str = date_info
    
    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
    return date_obj.strftime("%Y/%m/%d")

def update_next():
    releases = json.load(open("releases-v1.json"))
    sdk_releases = releases["Polkadot SDK"]["releases"]
    
    next_release = find_next_unreleased_release(sdk_releases)
    
    if next_release:
        publish_info = next_release['publish']
        date = format_date(publish_info)

        name = badge_text(next_release['name'])

        next_url = f"https://img.shields.io/badge/Next%20Release%20%28{name}%29-{date}-orange"
        next_name = "badges/polkadot-sdk-next.svg"
        download(next_url, next_name)
    else:
        print("No upcoming unreleased version found.")

if __name__ == "__main__":
    update_latest()
    update_next()
