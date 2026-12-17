# taxi-events

Public feed of tonight's large events in Bangkok, refreshed daily at 17:00 (Asia/Bangkok) by a
scheduled Claude task. Read by the "ผู้ช่วยแท็กซี่" Android app to suggest where to wait for passengers.

- `events.json` – tonight's events (see `AGENT.md` for the format)
- `venues.json` – the places the app knows, with ids
- `AGENT.md` – instructions for the daily update task

Contains public event information only.

## 14-day events database

`upcoming.json` holds public events for the next 14 days (name, dates, venue, crowd-leaving time, source link), merged daily at 17:00 by the same task. See AGENT.md.

## Hourly live alerts
`alerts.json` is refreshed every hour from 18:00 to 03:00 (Bangkok) by a cloud task following `ALERTS.md`: train disruptions, heavy rain, crowds leaving events, late arrival waves, road closures.
