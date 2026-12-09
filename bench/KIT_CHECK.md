# Local Kit Check

The entry is built and committed, but **full kit readiness is not achieved**.
This installed CLI exposes 26 rows, not the older 13-row check described in the
task. No submission, account operation, GitHub repository creation, or push ran.
All commands below run from the sibling `kit/` directory with network disabled.

## Unmodified Command

```sh
MAKEFUN_OFFLINE=1 node cli/makefun.mjs check --kit . --repo ../entry
```

The unmodified checker runs and reaches the checks. (An earlier sandbox
`spawnSync git EPERM` error is historical: at that time the checker died
right after `verified 17 files`; on re-run by Hermes the unmodified command
reached the real checks and reported the transcript failure below. The
system `/usr/bin/node` 24.22.1 behaves the same as the default Node 26.14.0.)

The local repository path is accepted; this is not a GitHub-URL requirement.

## Compatibility Check (historical)

For diagnosis only, a temporary preload normalised the then-spurious
spawnSync error when a completed child had an integer exit status. It changed
no child status or output and left real spawn errors untouched. Tests
preserved exit codes 0 and 7, and a missing executable still reported ENOENT
with null status. The kit itself was unchanged. The temporary preload was
removed after checking; no shim file remains in the entry or the bounty
directory.

Its entire implementation is:

```js
const childProcess = require('node:child_process');
const originalSpawnSync = childProcess.spawnSync;
childProcess.spawnSync = function (...arguments_) {
  const result = originalSpawnSync.apply(this, arguments_);
  if (result.error?.code === 'EPERM' && Number.isInteger(result.status)) {
    delete result.error;
  }
  return result;
};
require('node:module').syncBuiltinESMExports();
```

Running without transcripts reaches all checks but reports 6 pass, 1 fail
(`transcripts_present`), 14 skipped, and 5 checked only at submission.
The authentic harness log is available and was then checked directly:

```sh
MAKEFUN_OFFLINE=1 node --require ../.makefun-spawn-compat.cjs cli/makefun.mjs check --kit . --repo ../entry --transcripts /home/hatch/.codex/sessions/2026/12/09/rollout-2026-12-09T04-37-00-01a25917-2b9e-72f2-b1ee-afac124ed99a.jsonl --json
```

Result: **15 pass, 1 fail, 5 skipped, 5 checked only at submission**.
The sole failure is **`transcripts_run_record`**:

```text
the upload carries no run record (a bundle's manifest.run, or makefun-run.json
beside loose transcripts), which an entry received from 17 November 2026
(00:00 UTC) must
```

The passing gates include the root entrypoint selecting Python 3.13, MIT
license, size, source-only contents, transcript presence/provenance,
well-formedness, timing window, code reproduction, turns, revisions,
priced usage, and own work. Repository ownership, visibility, creation time,
pushed commit, and duplicate-entry comparison are submission-time checks;
they are deliberately not performed here.

Automatic bundle discovery was also attempted with `--dry-run` and
`--no-superbot-attest`. It found genuine session logs, but reported missing
run-record declarations, including startup instructions, original-prompt
provenance, MCP declarations, provider, and effort. No synthetic transcript,
invented usage, or guessed run declarations were created to hide that gap.
The current session's recorded usage itself passes `thinking_priced`.

Consequently this is **not** a 13/13 pass or the permitted sole
`thinking_priced` failure. A complete authentic run record is still needed
before the entry can be described as kit-ready.
