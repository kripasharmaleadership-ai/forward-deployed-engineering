# Load test plan: Arjun's version

*Written before the runs. The rate is invented, because nobody has told us how many people will use the application.*

| Item | Value |
|---|---|
| Question | Do normal actions still give useful answers when 20 start each second? And what do people see when a few drafts are slow? |
| Target | A separate copy in containers on one computer. The script refuses any other address |
| Rate and length | 20 actions each second for 30 seconds. The script allows at most 50 each second and 120 seconds |
| Why a fixed rate | New work does not wait for old work. With a fixed number of users, a slow application would receive less work and look better |
| Mix | 50% open a request, 25% open a packet, 15% open a packet and prepare its draft again, 10% are a refused person |
| Useful answer | The right status **and** the expected content, such as the right request with checked documents |
| Reported separately | Conflicts (two people change one packet), refusals, and wrong answers |
| Warm-up | 5 seconds at 5 each second, not counted |
| Data | The invented records: six requests, each with one packet |
| Measured from and to | In k6, from sending the request to receiving the whole answer. k6 runs beside the application, so there is no real network |
| Percentiles | Nearest rank, from all observations together. Not reported with fewer than 100 |
| Runs | Three normal runs, one after another, each with an empty database. Then one with a delay |
| The delay | Every 20th draft waits 3 seconds. This is not how a real model behaves |
| Stop when | More than 5% of the answers are wrong |
| Limits for this exercise | No dropped work, and less than 5% wrong. **These are not promises** |

## Commands

Start a separate copy named `asteria-load`, as in [step 1](../README.md#1-start-the-packaged-version). Use the same commands with the ports 55451 and 8021. Import the documents, but do not use `--write`. Create a folder for the results, and then:

```powershell
mkdir results
docker run --rm --user 0 --network container:asteria-load-app-1 -e RATE=20 -e SECONDS=30 -v "${PWD}/operations:/ops:ro" -v "${PWD}/results:/out" docker.io/grafana/k6@sha256:70949facc324f13a8903d24ee5b817ff32aca02bda3458389611e6aa4b38a097 run --out csv=/out/run1.csv /ops/load.js
python operations/measure.py results/run1.csv
```

Empty the database before each run, and prepare it again. This deletes the practice work in this copy:

```bash
docker compose --profile app exec app python -m asteria.cli reset --confirm asteria
docker compose --profile app exec app python -m asteria.cli setup
docker compose --profile app exec app python -m asteria.cli sync
```

For the run with a delay, set `ASTERIA_DRAFT_DELAY_MS` to `3000` in your terminal, and run the `up` command again. When you finish, delete this copy with `docker compose -p asteria-load --profile app down -v`, and the `results` folder.
