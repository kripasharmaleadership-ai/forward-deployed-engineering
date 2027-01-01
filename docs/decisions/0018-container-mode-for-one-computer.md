# 0018: Container mode, for one computer

- **Status:** Accepted for local use

**Context:** The application listened only on `127.0.0.1` and used only a database on the same computer. Inside a container, both rules break it: nobody outside the container can reach `127.0.0.1`, and the database has the name `db`.

**Options:** Remove the two checks; allow any host name by a setting; share the computer's network with the container; add a separate container mode with its own narrow rules.

**Decision:** `ASTERIA_RUNTIME=container` allows exactly two things: to listen on every address **inside** the container, and to use the database named `db`. It starts only if Docker or Podman has left its mark, so this setting cannot open a normal installation to the network. `compose.yaml` publishes each port on `127.0.0.1` only. The application does not run as root and cannot write to its own files. The tables are updated by a separate step, and the application starts only if that step succeeds.

**Consequences:** The safety of the published port now depends on `compose.yaml`. Someone who changes it can share the application, and there is still no sign-in. The password is an environment variable, so anyone who controls the container engine can read it. The setup step and the application use the same database user, who can also change tables.

**Evidence:** OPS05, and the [deployment map](../../chapters/ch09/worked-example/deployment-map.md).

**Revisit when:** Anyone else needs to reach the application. That needs real sign-in, a secret store, encrypted connections, and separate database users.
