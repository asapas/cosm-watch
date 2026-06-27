#!/usr/bin/env python3
"""
One-shot Cosm ticket check, designed to run on GitHub Actions (or any cron).
Checks the page once and posts to the Telegram group ONLY IF tickets are available.
Reads the bot token from the BOT_TOKEN environment variable (a GitHub secret).
No Mac required - this runs in the cloud.
"""
import json
import os
import re
import urllib.request
import urllib.parse

EVENT_URL = "https://www.cosm.com/los-angeles/events/wc-quarter-filnal-hwp-2026-07-15-1200"
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
CHAT_ID = os.environ.get("CHAT_ID", "-5544609418")  # "Tickets" group

_UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                     "AppleWebKit/537.36 (KHTML, like Gecko) Safari/537.36"}


def fetch_event():
    req = urllib.request.Request(EVENT_URL, headers=_UA)
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "replace")
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', html, re.S)
    if not m:
        raise RuntimeError("could not find event data on page")
    return json.loads(m.group(1))["props"]["pageProps"]["event"]


def is_tbd(ev):
    return "sale_tbd" in [str(x).lower() for x in ev.get("labels", [])]


def send(text):
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN env var is not set")
    if EVENT_URL not in text:
        text = text + "\n" + EVENT_URL
    url = "https://api.telegram.org/bot%s/sendMessage" % BOT_TOKEN
    body = urllib.parse.urlencode({"chat_id": CHAT_ID, "text": text}).encode()
    urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=30).read()


def main():
    ev = fetch_event()
    if is_tbd(ev):
        print("still TBD - no message sent")
        return
    print("AVAILABLE - posting alert to Telegram")
    send("TICKETS MAY BE LIVE at Cosm!\n%s\nlabels=%s availability=%s"
         % (ev.get("title"), ev.get("labels"), ev.get("availability")))


if __name__ == "__main__":
    main()
