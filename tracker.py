import os
import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

URL = "https://www.bluetracker.gg/wow/category/187-forever/"
WEBHOOK = os.environ["DISCORD_WEBHOOK"]
STATE = "seen_topics.json"

response = requests.get(
    URL,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=30
)
response.raise_for_status()

soup = BeautifulSoup(response.text, "html.parser")
topics = {}

for row in soup.select("tr"):
    cells = row.find_all("td")
    if len(cells) < 6:
        continue

    for link in cells[1].find_all("a", href=True):
        title = link.get_text(strip=True)
        if not title:
            continue

        url = urljoin(URL, link["href"])
        topics[url] = title
        break

if not topics:
    raise RuntimeError("No BlueTracker topics found.")

first_run = not os.path.exists(STATE)

if first_run:
    seen = set(topics)
else:
    with open(STATE, "r") as file:
        seen = set(json.load(file))

    for url, title in reversed(list(topics.items())):
        if url in seen:
            continue

        result = requests.post(
            WEBHOOK,
            json={
                "embeds": [{
                    "title": title,
                    "url": url,
                    "description": "New WoW Forever Blue Post",
                    "color": 3447003,
                    "footer": {
                        "text": "World of Warcraft Forever | BlueTracker"
                    }
                }],
                "allowed_mentions": {"parse": []}
            },
            timeout=30
        )
        result.raise_for_status()
        seen.add(url)

with open(STATE, "w") as file:
    json.dump(sorted(seen), file, indent=2)

print(f"Successfully checked {len(topics)} topics.")
