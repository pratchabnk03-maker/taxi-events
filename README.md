# taxi-events

Public feed of tonight's large events in Bangkok, refreshed daily at 17:00 (Asia/Bangkok) by a
scheduled Claude task. Read by the "ผู้ช่วยแท็กซี่" Android app to suggest where to wait for passengers.

- `events.json` – tonight's events (see `AGENT.md` for the format)
- `venues.json` – the places the app knows, with ids
- `AGENT.md` – instructions for the daily update task

Contains public event information only.

## Hourly live alerts
`alerts.json` is refreshed every hour from 18:00 to 03:00 (Bangkok) by a cloud task following `ALERTS.md`: train disruptions, heavy rain, crowds leaving events, late arrival waves, road closures.
