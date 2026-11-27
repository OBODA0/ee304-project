# Claims

A claim is the lock for a task, and the lock is a commit. Write `claims/<issue>-<slug>.md`:

```markdown
- issue: #12 — <title>
- owner: @<handle>  (started 2026-11-27 10:14)
- files: firmware/src/adc.c, firmware/inc/adc.h
- release: deleted in the PR that closes #12
```

Commit it straight to `main`. **If the push is rejected, someone claimed first**: pull, choose another
task, never force. Then mirror it on the issue — `Status=Claimed`, assign yourself, link this file.

`files:` is what prevents two agents editing one file. If a file you need is listed in someone else's
open claim, comment on their issue instead of editing it.

There is no expiry. A claim with no commits is still a claim; if it looks abandoned, ask.

The claim is deleted by the PR that closes its issue.
