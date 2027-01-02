# Release checklist: version 0.4.0, rehearsed

- **Can say yes:** nobody has been named for a real release. In the rehearsal, the builder decided
- **Can say stop:** anyone

| Step | Command | Expected | Observed | Result |
|---|---|---|---|---|
| Tests and labelled cases | `python evaluations/run.py --name ch09-run` | PROCEED | PROCEED, 274 tests | PASS |
| Install and start | `podman compose --profile app up -d --wait --build` | All healthy | Healthy | PASS |
| Journey **before** the import | `python operations/journey.py --url ...` | It fails, because there are no documents | It failed, while every health check was green | PASS |
| Import | `asteria sync`, in the container | 20 documents | 20 | PASS |
| Permitted journey | `journey.py --write` | Every check passes | 15 of 15 | PASS |
| Refused | In the same command | Team B sees nothing. Nina cannot review her own packet | As expected | PASS |
| Replace the containers | `down`, then `up`, without `-v` | The same work | 19 of 19 tables the same | PASS |
| Failed setup | A wrong option for the setup step | The application does not start | It was created but not started | PASS |
| Another computer cannot connect | `curl` to the network address | No connection | No connection | PASS |
| Backup and restore | See [recovery evidence](recovery-evidence.md) | The same content | First attempt FAIL, second PASS | PASS |
| Checks in GitHub Actions | [checks.yml](../../../.github/workflows/checks.yml) | Green | Both jobs green on 1 January 2027, after the rehearsal, on commit `1879120`: [the run](https://github.com/kripasharmaleadership-ai/forward-deployed-engineering/actions/runs/53167656921) | PASS |
| Docker on Linux | The `container` job in the same file | The journey passes | It passed in [the same run](https://github.com/kripasharmaleadership-ai/forward-deployed-engineering/actions/runs/53167656921), on Ubuntu 24.04 | PASS |
| macOS | | | | **NOT RUN** |

## Stop if

| We see | Then we |
|---|---|
| The setup step fails | Keep the old version. The tables are unchanged. Do not try again without a reason |
| The journey fails after the import | Do not let anyone in. Go back if the old version is compatible |
| Team B can see anything | Stop the application, and tell the security owner |
| A table has changed and nobody can explain it | Stop, and keep everything as evidence |

## Going back

| Question | Answer |
|---|---|
| Does the previous version work with these tables? | Yes, for `8a3df74` and `bb503c1`, in a copy |
| What do we lose? | With `8a3df74`: clear messages when the database stops, and limits on waiting. With `bb503c1`, also the Chapter 8 protections. See [recovery evidence](recovery-evidence.md#going-back) |
| Who may accept lost work? | **Nobody has been named** |
