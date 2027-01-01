# 0020: Timing records, with a list of allowed fields

- **Status:** Accepted for local use. Nobody has agreed who may read them, or for how long they are kept

**Context:** Each answer had a reference, but nothing showed which step was slow. Automatic instrumentation can add addresses, database statements, and error messages, and those can contain protected text.

**Options:** Only the log; automatic instrumentation with a filter; a few steps by hand, with a list of allowed fields; a full monitoring system.

**Decision:** We use the OpenTelemetry SDK and time a few steps by hand: the request, the evidence check, the draft, the save, and each part of an import. Our exporter writes one line of JSON to the output of the application, and **only** the fields on a short list. Everything else is left out, also if a library adds it. It is off by default. The reference that the user sees is the trace ID, so one value finds both.

**Consequences:** There is no dashboard, and no collector. A new field needs a change to the list. The records wait in a queue of 2,048. When it is full, or when the output fails, records are lost and the work continues. They are therefore not a history: the list of actions in the database is.

**Evidence:** OPS04.

**Revisit when:** Several copies of the application run, or someone must be warned automatically. Then choose a collector, and decide on access and a period first.
