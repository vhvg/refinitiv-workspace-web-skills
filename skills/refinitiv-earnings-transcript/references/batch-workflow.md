# Batch workflow

Use this reference when the user requests more than one company or more than one quarter. The browser work remains sequential and UI-driven; the manifest makes the work resumable and auditable.

## Input normalization

Accept natural language, but normalize it before opening Workspace:

```json
{
  "format": "pdf",
  "destination": "/absolute/output/path",
  "companies": [
    {"identifier": "DECK", "periods": ["latest", "Q4 2026"]},
    {"identifier": "LULU", "periods": ["Q1 2026", "Q4 2025"]}
  ]
}
```

- `identifier` may be a ticker, RIC, or unambiguous company name.
- `periods` may contain `latest` or exact fiscal-quarter labels. Preserve the fiscal label shown by Workspace; do not infer a calendar quarter from the date.
- Default format is the native Workspace PDF. Default destination is the current workspace. For a batch with no explicit destination, use a `Refinitiv Transcripts/<ticker>/` subdirectory inside the workspace to avoid collisions and clutter; preserve a user-specified directory exactly.
- Deduplicate identical company/period requests before browser work.

## Run phases

### 1. Preflight

- Ensure Chrome is running and connected; use one stable Workspace home entry and one claimed Workspace tab.
- Create or reuse a batch manifest next to the output files. Give each request a stable item key such as `DECK|Q4 2026`.
- Snapshot the Downloads folder before the first export. Do not delete or rename unrelated files.
- If a previous manifest exists, skip items marked `verified` only when the saved file still exists, is non-empty, and passes the PDF checker. Recheck `pending`, `matched`, `downloaded`, and `failed` items.

### 2. Resolve each company once

For each company, use Company Overview and Workspace's entity search. Record and verify:

- legal name;
- header ticker/RIC;
- exchange and country;
- company OAPermID when visible; and
- the Events URL/state after opening the company Events section.

If the identifier resolves to the wrong legal entity, an ambiguous entity, or a login/entitlement screen, fail or stop according to the main skill rules. Do not silently switch to a similarly named company.

### 3. Build an event index

- Enter `Earnings Call` in the Events keyword filter and click `Search` once for the company. Keep relevance sorting off for `latest` requests.
- Read the visible event grid as an index of date, time, event type, event RIC, and exact event title. Prefer the grid state over a full historical scan.
- For `latest`, choose the newest row whose title explicitly contains `Earnings Call` and whose event detail exposes a transcript.
- For an explicit period, match the requested fiscal label in the exact event title. Do not choose `Earnings Release`, filings, shareholder meetings, prepared remarks, or news.
- If an older requested period is not in the visible result set, perform one targeted search/date-range adjustment for that period. Do not loop through broad query variants or scroll the entire history speculatively.
- Save the matched title, event date/time, event RIC, and a transcript-availability result in the manifest before export.

### 4. Export sequentially

For each matched item, in a deterministic order (company order, then newest-to-oldest period):

1. Double-click the exact event-name cell.
2. If the detail/status view appears, click the `Transcript`/`文字实录` access link.
3. Wait for actual transcript text and verify the viewer header matches the cached company and selected period/date.
4. Snapshot Downloads again immediately before choosing the transcript-specific PDF export.
5. Choose `Download Transcript to PDF`/`下载文字实录到 PDF`.
6. Poll briefly for a new or modified non-empty candidate. Match the candidate using filename/RIC/date and then run the PDF checker with expected company and period.
7. Copy the original file to the destination without overwriting; record the final path, byte count, page count, SHA-256, and source metadata. Mark the item `verified` only after all checks pass.

Do not use screenshots, webpage printing, or the browser's generic page export as a substitute for the transcript-specific export.

## Failure and resume policy

- A single item-level mismatch should be recorded as `failed` and the batch should continue to the next item.
- If the transcript viewer has only audio, an incomplete body, or no usable export, record the limitation and do not mark success.
- If the Downloads snapshot contains multiple plausible new PDFs, do not guess; record the ambiguity for that item.
- After one browser reconnect/re-target attempt, stop for a persistent connection failure. Stop immediately for login expiry, entitlement, CAPTCHA, or human verification and ask the user to restore access.
- Do not overwrite a destination file. If a same-named file exists but has a different hash, create a unique suffix and record both paths.
- Save the manifest after every completed or failed item so an interrupted run can resume without repeating verified downloads.

## Manifest and final report

Each item should retain at least:

```json
{
  "item_key": "DECK|Q4 2026",
  "requested_identifier": "DECK",
  "requested_period": "Q4 2026",
  "status": "verified",
  "legal_name": "Deckers Outdoor Corporation",
  "header_ric": "DECK.K",
  "event_ric": "DECK.N",
  "exchange": "NYSE Consolidated",
  "country": "United States",
  "matched_title": "Q4 2026 Deckers Outdoor Corp Earnings Call",
  "workspace_event_datetime": "2026-05-22 04:30",
  "source_pdf_datetime_utc": "2026-05-21 20:30",
  "saved_path": "/absolute/path/file.pdf",
  "bytes": 269595,
  "pages": 17,
  "sha256": "...",
  "error": null
}
```

The final handoff should show total requested, verified, failed, and skipped counts; link the manifest/report; and list failed item keys with concise reasons.
