from __future__ import annotations

SCENARIOS = {
    "team-sync": {
        "title": "Weekly Team Sync",
        "duration_minutes": 30,
        "work_day_start": "2026-08-05T15:00:00+00:00",
        "work_day_end": "2026-08-05T19:00:00+00:00",
        "participants": [
            {
                "name": "Ada",
                "time_zone": "America/Los_Angeles",
                "offset_hours": -7,
                "busy": [
                    ("2026-08-05T15:00:00+00:00", "2026-08-05T15:30:00+00:00"),
                    ("2026-08-05T18:00:00+00:00", "2026-08-05T18:30:00+00:00"),
                ],
            },
            {
                "name": "Byron",
                "time_zone": "Europe/London",
                "offset_hours": 1,
                "busy": [
                    ("2026-08-05T16:30:00+00:00", "2026-08-05T17:00:00+00:00"),
                ],
            },
            {
                "name": "Curie",
                "time_zone": "UTC",
                "offset_hours": 0,
                "busy": [
                    ("2026-08-05T15:30:00+00:00", "2026-08-05T16:00:00+00:00"),
                ],
            },
        ],
    },
    "no-overlap": {
        "title": "Impossible Scheduling Scenario",
        "duration_minutes": 60,
        "work_day_start": "2026-08-06T15:00:00+00:00",
        "work_day_end": "2026-08-06T17:00:00+00:00",
        "participants": [
            {
                "name": "Ada",
                "time_zone": "America/Los_Angeles",
                "offset_hours": -7,
                "busy": [("2026-08-06T15:00:00+00:00", "2026-08-06T17:00:00+00:00")],
            },
            {
                "name": "Byron",
                "time_zone": "Europe/London",
                "offset_hours": 1,
                "busy": [("2026-08-06T15:00:00+00:00", "2026-08-06T17:00:00+00:00")],
            },
        ],
    },
}
