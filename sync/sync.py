import json, os, datetime as dt, urllib.request
from zoneinfo import ZoneInfo

TZ = ZoneInfo(os.environ.get("TZ_NAME", "Asia/Kathmandu"))
now = dt.datetime.now(TZ)
today = now.date()
start_day = dt.datetime.combine(today, dt.time.min, TZ)
end_day = start_day + dt.timedelta(days=1)
events, todos = [], []

def hhmm(d): return d.astimezone(TZ).strftime("%H:%M")

def read_ics(url, typ):
    import icalendar, recurring_ical_events
    raw = urllib.request.urlopen(url, timeout=30).read()
    cal = icalendar.Calendar.from_ical(raw)
    for c in recurring_ical_events.of(cal).between(start_day, end_day):
        s, e = c.get("DTSTART").dt, c.get("DTEND").dt if c.get("DTEND") else None
        item = {"title": str(c.get("SUMMARY", "(no title)")), "type": typ}
        if isinstance(s, dt.datetime):
            item["start"] = hhmm(s)
            if e: item["end"] = hhmm(e)
        else:
            item["allDay"] = True
        link = str(c.get("URL", "")) or None
        if link: item["link"] = link
        events.append(item)

for feed in json.loads(os.environ.get("CAL_FEEDS") or "[]"):
    try: read_ics(feed["url"], feed.get("type", "work"))
    except Exception as ex: print("calendar feed failed:", ex)

TOKEN = os.environ.get("NOTION_TOKEN")
def notion(db, body):
    req = urllib.request.Request(f"https://api.notion.com/v1/databases/{db}/query",
        data=json.dumps(body).encode(), method="POST",
        headers={"Authorization": f"Bearer {TOKEN}", "Notion-Version": "2022-06-28", "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=30))["results"]

P = lambda k, d: os.environ.get(k) or d
def title_of(page):
    for v in page["properties"].values():
        if v["type"] == "title": return "".join(t["plain_text"] for t in v["title"]) or "(untitled)"
def type_of(page):
    p = page["properties"].get(P("NOTION_TYPE_PROP", "Type"))
    if p and p.get("select"): return "work" if p["select"]["name"].lower() == "work" else "personal"
    return "personal"

if TOKEN and os.environ.get("NOTION_TODO_DB"):
    done = P("NOTION_DONE_PROP", "Done")
    try:
        for pg in notion(os.environ["NOTION_TODO_DB"], {"filter": {"property": done, "checkbox": {"equals": False}}}):
            todos.append({"id": pg["id"], "title": title_of(pg), "type": type_of(pg), "done": False})
    except Exception as ex: print("notion failed:", ex)

out = {"title": P("PAGE_TITLE", "My silly day"), "date": today.isoformat(),
       "generated_at": now.isoformat(), "events": events, "todos": todos}
json.dump(out, open("data.json", "w"), indent=2)
print(f"wrote data.json: {len(events)} events, {len(todos)} todos")
