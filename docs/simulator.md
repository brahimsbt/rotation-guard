# Simulator check

The simulator follows a delay along the route of an aircraft.
I tested it without any swap on July and August 2026 (Southwest).
It starts from every aircraft that landed at least 30 minutes late.

| Flights ahead | Simulated delay | Observed delay | Average error |
| --- | --- | --- | --- |
| 1 | 57.8 min | 73.8 min | 17.3 min |
| 2 | 41.6 min | 67.3 min | 28.4 min |
| 3 | 30.0 min | 60.4 min | 33.6 min |
| 4 | 22.1 min | 54.4 min | 35.7 min |

## What it means
- Average error: 23.6 minutes. If the delay never changed: 27.6 minutes.
- The simulator is too optimistic, and the gap grows with each flight.
- It only follows delays that already exist. It cannot create new ones (weather, crew, traffic).
- So every gain computed with it is an estimate, not a promise.