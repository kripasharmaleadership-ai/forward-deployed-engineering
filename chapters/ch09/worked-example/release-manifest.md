# Release manifest: the rehearsed version

*These values are real. They describe the version that we rehearsed on 1 January 2027.*

| Part | Exact value | How to check it |
|---|---|---|
| Code | Commit `8a3df74`, plus the Chapter 9 changes before they were committed. Code identifier `5bd2b556aeadd52f` | The [scorecard](../../../evaluations/reports/ch09-run.md). We calculated the same identifier inside the image |
| Application version | 0.4.0 | `asteria status` |
| Installed packages | `requirements-app.lock`. Every version in it is also in `requirements.lock`, which the tests used | `test_the_image_installs_the_same_versions_that_were_tested` |
| Image | ID `fa38857adcfe`, built on this computer. Builds from earlier the same day, which we used for the load test and the outage, have other IDs and the same application code | `podman image inspect localhost/asteria:practice` |
| Base image | `python:3.13.18-slim@sha256:493c6c74...` | First line of the [Dockerfile](../../../Dockerfile) |
| Database | `postgres:17.5@sha256:aadf2c06...` | [compose.yaml](../../../compose.yaml) |
| Tables | Version 0004. This release does not change them | `asteria status` |
| Sample data | Included in the code identifier. Cases `769b7b6a1a06c2bf` | The scorecard |
| Draft provider | `mock`, `template-1`. No AI model | Shown on every packet |
| Settings that differ | Container mode is on. Timing records were on for the outage rehearsal and off for the load test | `compose.yaml` |
| Evaluation | 274 tests pass, and 27 workflow cases match | The scorecard |

- **Built by, and when:** the project's builders, on 1 January 2027
- **Previous release:** there is no earlier image, and no Git tag. Earlier versions exist only as commits

**What is weak here.** The image was built before the code was committed, so its label says `unknown`. For a real release, commit first and then build with `ASTERIA_REVISION` set to the commit. The image also exists only on one computer. Building it again can give a different ID, even from the same files.
