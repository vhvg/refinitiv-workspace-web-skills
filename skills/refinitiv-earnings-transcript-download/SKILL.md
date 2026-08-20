---
name: refinitiv-earnings-transcript-download
description: "Quickly download one or many companies' earnings-call transcripts from an authenticated Refinitiv Workspace session, verify each company and event, and save the original files locally. Do not use for generic public-web transcript searches or automatic translation unless separately requested."
---

# Refinitiv Earnings Transcript Download

Use this skill when the user asks to find, download, export, or save an earnings-call transcript from Refinitiv Workspace (formerly Eikon). The output is the original Workspace transcript export, not an automatically translated or rewritten version.

## Inputs and defaults

Identify the company name, ticker/RIC, fiscal period (or `latest`), requested format, and destination. If no destination is given, save a copy in the current workspace directory. If no period is given, select the newest dated event with an actual earnings-call transcript and report the selected period/date.

Use the fast path when a valid Workspace tab already shows the requested company. When a new Workspace session is needed, enter through the user's stable Workspace home URL and use Workspace's own search; do not assume that a direct company deep link will be accepted by the Chrome client.

If the request contains multiple companies or multiple periods, use batch mode and read [references/batch-workflow.md](references/batch-workflow.md). Accept either a natural-language request or a normalized manifest with `companies`, `periods`, `format`, and `destination` fields. Keep the original request's company/period scope; do not add nearby quarters or substitute public-web sources.

## Browser and session

For browser interaction, follow the available Chrome/browser-control skill. Reuse the user's existing Refinitiv Workspace tab and authenticated session when possible. Do not inspect cookies, local storage, passwords, or profile data.

At the start of each run, inspect the user's open Chrome tabs and prefer an exact Workspace tab (title or URL) over creating a new tab. Claim that tab before interacting with it. If Chrome is not running or no Chrome browser connection is available, start Google Chrome first, wait for it to become available, reconnect, and then re-list the user's tabs.

Manual address-bar navigation and an automation `goto` are different paths. If `goto` returns `ERR_BLOCKED_BY_CLIENT` while the same URL is known to work when entered manually, treat it as an automation-path block; do not tell the user to whitelist Workspace based on that error alone. The Chrome tab-control surface may not expose the browser's omnibox, so do not claim that a tab-level keypress is a real address-bar action. For a new macOS Chrome session with no existing Workspace tab, prefer one OS-level URL open of `https://workspace.refinitiv.com/web/` (for example, `open -a 'Google Chrome' 'https://workspace.refinitiv.com/web/'`), wait, and re-list/claim the resulting Workspace tab. If that route is unavailable, make one direct browser attempt; if it is blocked and no existing Workspace tab is available, report the client-side block and stop. Do not repeatedly retry, disable extensions, or weaken browser security automatically.

If Workspace shows login, expired-session, entitlement/access, or human-verification UI, stop and ask the user to restore access in the browser. Do not bypass authentication or substitute a public transcript provider.

## Fast workflow

1. Ensure Chrome is running and connected, then inspect the user's open tabs. Claim and reuse an existing Workspace tab whenever one is available. If the current tab already shows the target company, do not reload it. If the tab is a Workspace layout/home without a visible entity search, use Workspace's own App Library: open `APPLIB`, search for `Company`/`公司`, launch the exact `Company Overview`/`公司概览` app, then activate its header entity search, enter the supplied ticker/RIC, and press Enter. If no Workspace tab exists, use the stable home-entry route described above once, then re-list and claim the resulting tab. Avoid direct company deep links because the Chrome client may block them.

2. Verify the company header before touching Events: legal name, ticker/RIC, exchange, and country must match the request. If the identifier resolves to the wrong entity or multiple entities remain plausible, stop and ask.

3. Open the visible `Events`/`事件` company section. Do not wait for or scan the entire historical event table. As soon as the event filter controls are visible, enter `Earnings Call` in the keyword filter and click `Search`/`搜索`. If that produces no rows, try one broader `earnings` search; do not loop through query variants.

4. Keep relevance sorting off for a `latest` request. Choose the newest visible date whose event name explicitly contains `Earnings Call`/`收益电话会议`; do not choose `Earnings Release`, a filing, a shareholder meeting, news, or prepared remarks. Confirm the row's company RIC, date, event title, and transcript indicator.

5. Open the event by double-clicking its event-name cell (a single click may only select the row). If this first opens an event detail/status view, click the visible `Transcript`/`文字实录` access link and wait for the transcript text viewer. Confirm the viewer header shows the same company and period/date and that transcript text is present. Prefer targeted DOM/state checks; use a screenshot only when an icon or cell is ambiguous.

6. In the transcript viewer toolbar, click the download/export control and choose the visible transcript-specific PDF option, typically `Download Transcript to PDF` or `下载文字实录到 PDF`. If the user requested another format, choose Word or Text instead. Do not save the surrounding Workspace webpage and do not make screenshots into a transcript.

## Batch mode

When batch mode applies, process one Workspace tab sequentially. Group requests by company and reuse the resolved company identity, Events view, and keyword filter for all requested periods before moving to the next company. Do not open parallel transcript tabs or start parallel downloads; that makes the authenticated session and Downloads-folder matching ambiguous.

Maintain a per-item state such as `pending`, `matched`, `downloaded`, `verified`, or `failed`, and persist the state after each item so a later run can skip verified files and resume failed/pending items. Continue after an item-level event/file mismatch, but stop and ask the user if Workspace requires login, entitlement restoration, CAPTCHA/human verification, or cannot be reconnected after one recovery attempt.

For the detailed manifest shape, event-indexing strategy, resume rules, and batch report fields, read [references/batch-workflow.md](references/batch-workflow.md) before operating in batch mode.

### Download handling on macOS

Workspace's transcript export may write a file to the browser's Downloads folder without emitting a reliable Playwright `download` event. After choosing the export:

- before each export, snapshot non-empty files in the Downloads folder; after choosing the export, wait briefly and identify a newly created or newly modified non-empty transcript-like file, rather than relying only on a browser download event;
- copy it to the requested destination, preserving the original filename when meaningful;
- never overwrite an existing destination file; add a unique suffix when necessary; and
- do not repeatedly wait for a browser download event if the UI has already confirmed the export choice.

In batch mode, match the candidate against the expected event date/RIC/title and verify it before marking the item complete. If more than one new candidate is plausible, mark that item failed for review instead of guessing.

## Verification

Complete only after:

- the saved file exists and is non-empty;
- `file` or an equivalent check confirms the expected file type;
- the content identifies the requested company and event period/date; and
- a PDF/Text export contains transcript text, not only an audio player, event metadata, or an earnings release.

For PDFs, inspect the page count and first one or two pages with available local tools, preferably `pypdf` or `pdfplumber` if `pdftotext` is unavailable. A native export commonly identifies itself as an LSEG/Refinitiv edited transcript and includes the event title and conference-call text. Preserve the raw source unchanged; do not correct transcription errors in this file.

For repeated batch checks, use `scripts/verify_transcript_pdf.py` with the bundled Python runtime when available; it reports JSON checks for PDF type, page count, LSEG/edited-transcript markers, expected company/period/date, text presence, and SHA-256. A successful check is evidence for file integrity, not a substitute for the visible Workspace company/event verification.

If the viewer exposes only audio, an incomplete/lazy-loaded excerpt, or no usable transcript export, report the limitation and do not claim success. If no matching event is found, report that no matching Workspace record was found rather than substituting another source.

## Final handoff

Report concisely:

- verified company and ticker/RIC;
- selected period and both the Workspace event date and source-file date/time when time zones differ;
- saved file path and format; and
- whether it was a native Workspace transcript export or a print/export fallback, plus any limitation.

For batch mode, also report a compact success/failure summary and the saved manifest/report path. Include each failed item and its reason; do not present a partially completed batch as fully successful.

Do not paste the full transcript into chat unless requested. Do not automatically translate, summarize, or create a Chinese earnings-minutes document; preserve the raw transcript for a separately requested downstream task.
