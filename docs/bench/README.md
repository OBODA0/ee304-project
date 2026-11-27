# Bench logs

One file per bench session: `YYYY-MM-DD.md`. Append-only, English only — this is evidence, not prose.

```markdown
## 2026-12-03 — ADC oversampling check

- Build: firmware @ 4a1b2c3 (or `.hex` name)
- Flashed to: board 1
- Setup: signal generator 1 kHz 1 Vpp into PA0
- Observed: <what the instrument or the terminal showed>
- Measured: <numbers, with the instrument that produced them>
- Not verified: <what this session did not establish>
```

Evidence is a line here, or a capture linked from the PR (`skills/pr/SKILL.md` accepts either). A PR
that changes firmware appends here, or states in the body why there was nothing to run.
