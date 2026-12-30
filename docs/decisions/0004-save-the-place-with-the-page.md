# 0004: Save the import position together with the page

- **Status:** Accepted for the synthetic source

**Context:** An import can stop at any time. It must not skip records or create copies.

**Options:** Save the position before the records; save it afterwards; save both in one transaction.

**Decision:** Store a page and the new position in one database transaction. Refuse the whole page if any record breaks the agreement. If an ID and version arrive again with the same content, skip them. If the content is different, stop.

**Consequences:** One bad record blocks the pages after it until someone resolves the problem. That is deliberate: a skipped record could look like missing evidence.

Only an unavailable source is tried again, up to three times and for at most five seconds of waiting.

**Evidence:** `tests/integration/test_sync.py` covers repeated pages, bad pages, outages, changed content, and two imports at once.

**Limits:** The import does not detect deleted documents. A real source may need a regular comparison.

**Revisit when:** A real source has different rules for order, positions, or deletion.
