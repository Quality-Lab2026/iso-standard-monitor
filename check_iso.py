import json
import os
import requests
from bs4 import BeautifulSoup
import smtplib
from email.mime.text import MIMEText

URLS = {
    "ISO 527-3:2018": "https://www.iso.org/standard/70307.html",
    "ISO 8295:1995": "https://www.iso.org/standard/16015.html"
}

STATE_FILE = "state.json"


def get_status(url):
    r = requests.get(url, timeout=30)
    r.raise_for_status()

    soup = BeautifulSoup(r.text, "html.parser")

    text = soup.get_text(" ", strip=True)

    return text


if os.path.exists(STATE_FILE):
    with open(STATE_FILE, "r", encoding="utf8") as f:
        old = json.load(f)
else:
    old = {}

new = {}

changed = []

for name, url in URLS.items():

    txt = get_status(url)

    new[name] = txt

    if old.get(name) != txt:
        if name in old:
            changed.append(name)

with open(STATE_FILE, "w", encoding="utf8") as f:
    json.dump(new, f)

if changed:

    body = "ISO standards changed\n\n"

    for c in changed:
        body += c + "\n"

    msg = MIMEText(body)

    msg["Subject"] = "ISO Update"

    msg["From"] = os.environ["EMAIL"]
    msg["To"] = os.environ["EMAIL"]

    server = smtplib.SMTP_SSL("smtp.gmail.com",465)

    server.login(
        os.environ["EMAIL"],
        os.environ["APP_PASSWORD"]
    )

    server.send_message(msg)

    server.quit()

    os.system("git config user.name github-actions")
    os.system("git config user.email github-actions@github.com")
    os.system("git add state.json")
    os.system('git commit -m "Update state"')
    os.system("git push")