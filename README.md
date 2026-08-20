# Refinitiv Workspace Web Skills

Reusable Codex/Claude Code skills for operating the Refinitiv Workspace web interface.

## Included skills

- `refinitiv-earnings-transcript-download`: Download and verify one or more companies' earnings-call transcripts from an authenticated Refinitiv Workspace session.

## Repository layout

```text
skills/
  refinitiv-earnings-transcript-download/
```

Additional Refinitiv Workspace web skills can be added under `skills/` later.

## CC Switch

Add this repository in CC Switch with:

- Owner: `vhvg`
- Repository: `refinitiv-workspace-web-skills`
- Branch: `main`
- Subdirectory: `skills`

## Notes

- The transcript skill requires an authenticated Refinitiv Workspace session.
- Downloaded transcript PDFs and batch manifests are local artifacts and are not part of this repository.
- The PDF verification helper is included under the transcript skill's `scripts/` directory.
