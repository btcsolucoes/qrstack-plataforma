# Analytics validation — 2026-11-13

Published menu commits: 7c7b455 and a92f15a (GitHub Pages successful).
Published Worker version: 6648a4c2-a878-40c3-aa7e-2af42a90cda4.
Amaro Apps Script production deployment updated to version 15; same endpoint and permissions.

- 22 menu tests passed; HTML/CSS outside script elements compared unchanged.
- 138 platform tests passed before deployment, including failed-storage acknowledgement, queued dish observation and cached-report refresh.
- Production reserve test (source codex_test, excluded from business metrics): first write confirmed; one retry hit lock timeout, subsequent replay returned duplicate=true with the same ID.
- The same event submitted through the Worker returned HTTP 202, ok=true, storage=google_sheets, sheets_saved=true and replay_queued=true in 3.73 seconds.
- Old Sheets rows were not deleted or moved. New events go to monthly tabs; reporting reads both old and monthly data and deduplicates logical event IDs.
- No UI markup, stylesheet, permissions, credentials or paid resources changed.

Limits: Sheets can still return lock/temporary errors; they must not be treated as acknowledgements. D1 replay and historical reconciliation depend on available quota. Events that were never emitted by the old broken observer cannot be reconstructed. Local browser storage can be cleared by the user or the browser; no absolute zero-loss claim is made.
