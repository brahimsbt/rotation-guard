# Swap results

Every day at 21:00 UTC, the tool picks at most ten swaps for Southwest.
I replayed September and October 2026 (61 days), opened once for this test.
Minutes saved are simulated, with the real arrival time of each aircraft.

| Strategy | Average per day | Spread between days |
| --- | --- | --- |
| No action | 0 | 0 |
| Ten random swaps | A | A |
| Simple rule + OR-Tools | B | B |
| Model + OR-Tools | C | C |
| Perfect information | D | D |

- The model beat the rule on E of 61 days. It lost time on F day(s).
- Total simulated delay of these aircraft: G minutes per day.

## Limits
- The gain is an estimate. The simulator is too optimistic (see simulator.md).
- The tool does not know seats, crews or night maintenance.
- The data shows the aircraft that really flew, so earlier swaps are invisible.