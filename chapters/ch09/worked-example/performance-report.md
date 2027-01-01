# Performance report: this computer only

*These are real measurements of invented work. They are **not** a promise, a capacity, or a result for a real model.*

- **Plan:** [load test plan](load-test-plan.md)
- **Release:** 0.4.0, code `5bd2b556aeadd52f`. Timing records off
- **Computer:** Intel i7-12650H, 16 GB. Podman 5.8.5 on Windows 11, with 16 processors and 8 GB for containers. k6 2.4.0 shared them with the application
- **Date:** 1 January 2027, 16:18 to 16:22 UTC

## Was the work done?

| Run | Planned | Started | Useful | Conflicts | Wrong | Dropped |
|---|---|---|---|---|---|---|
| Normal 1 | 600 | 601 | 599 | 2 | 0 | 0 |
| Normal 2 | 600 | 600 | 598 | 2 | 0 | 0 |
| Normal 3 | 600 | 600 | 598 | 2 | 0 | 0 |
| With a delay | 600 | 600 | 595 | 5 | 0 | 0 |

An action can need two requests, so there are more requests than actions. A conflict is a correct answer: someone else changed the packet first, and nothing was overwritten. There were no timeouts.

## How long did people wait?

Three normal runs together, in milliseconds:

| Action | Number | Average | p50 | p95 | p99 | Slowest |
|---|---|---|---|---|---|---|
| Open a packet | 688 | 31 | 30 | 43 | 53 | 121 |
| Open a request | 932 | 47 | 44 | 74 | 96 | 131 |
| Prepare a draft | 275 | 62 | 60 | 89 | 125 | 141 |
| Refused | 181 | 22 | 21 | 35 | 49 | 50 |
| **All** | 2,076 | 42 | 40 | 71 | 96 | 141 |

The run with a delay, in milliseconds:

| Action | Number | Average | p50 | p95 | p99 | Slowest |
|---|---|---|---|---|---|---|
| Open a packet | 244 | 30 | 29 | 39 | 45 | 74 |
| Open a request | 294 | 45 | 43 | 63 | 74 | 133 |
| Prepare a draft | 99 | 212 | 61 | 3,048 | too few | 3,071 |
| Refused | 62 | 23 | 20 | 30 | too few | 136 |
| **All** | 699 | 61 | 37 | 70 | 136 | 3,071 |

## The wait that the summary hid

In the run with a delay, five people waited more than three seconds for a draft. Look at the last line: the p95 is 70 and the p99 is 136. **Both look healthy.** The five drafts are only 0.7% of all requests, so even the p99 does not reach them.

Only the line for drafts shows the problem. One in 20 drafts was slow. Measure each kind of work separately, and always look at the slowest one.

The refusals are the fastest answers. If more people were refused, the line for "all" would improve, and nobody would be better off.

## How different were the runs?

| | p50 | p95 | p99 | Slowest |
|---|---|---|---|---|
| Normal 1 | 39 | 82 | 116 | 141 |
| Normal 2 | 40 | 71 | 97 | 131 |
| Normal 3 | 39 | 63 | 73 | 77 |

The p50 hardly moves. The p99 went from 116 to 73 without any change to the application, and the runs became faster in order. We did not look for the reason. So a difference of 40 milliseconds in the p99 does not show that a change helped.

## Cost

There were no charges for a model, because there is no model. We did not measure the cost of the computer or of people, so there is no cost for each packet.

## What these numbers do not show

- How many people the application can serve. We used one rate, and did not look for the limit
- Anything after 30 seconds, or with many records. There were six requests
- A real network, a real model, or another computer
- How long Nina needs for her task. That includes reading and thinking
