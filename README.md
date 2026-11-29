# Daily Printer

A pink pixel typewriter that prints your day (AIESEC calendar + Notion calendar + to-dos).
It prints with animation the **first time you open it each day**; later opens show the receipt instantly.

## 1. Preview locally
    python -m http.server 8000     # then open http://localhost:8000
(Opening index.html by double-click can't read data.json; use the command above or GitHub Pages.)

## 2. Put it online + sync
1. New GitHub repo, upload these files. Settings > Pages > deploy from `main` (root).
2. Settings > Secrets > Actions, add:
   - `CAL_FEEDS` = `[{"url":"<AIESEC calendar secret iCal link>","type":"work"},{"url":"<personal calendar iCal link>","type":"personal"}]`
     (Google Calendar: Settings > your calendar > "Secret address in iCal format". Outlook: Publish calendar > ICS.)
   - `NOTION_TOKEN` (notion.so/my-integrations, then "Connect" the integration to your pages)
   - `NOTION_EVENTS_DB`, `NOTION_TODO_DB` = database ids (optional)
3. Actions tab > "sync-daily" > Run workflow. It then runs every morning at ~6:15 Nepal time.

## 3. Open it when you first open your laptop (Windows)
Win+R, type `shell:startup`, add a shortcut whose target is:
    "C:\Program Files\Google\Chrome\Application\chrome.exe" --app=https://YOURNAME.github.io/REPO/
Because the page only animates once per day, restarting later is harmless.

## Icons
heart = work, bow = personal. Edit the `ICON` map in index.html.
