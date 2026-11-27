# Skills

Procedures this repo's agents follow. Ported from Matt Pocock's skill library so that any agent —
any product — can read them as plain markdown: no `Skill` tool, no subagent requirement, no
absolute paths.

| Skill | Source | Port |
|---|---|---|
| `wayfinder` | Matt Pocock, `wayfinder` | edited: Skill-tool calls, subagent steps optional, tracker pointed at `docs/agents/tracker.md` |
| `research` | Matt Pocock, `research` | edited: background-agent step optional, output path fixed |
| `grill-with-docs` | ditto | edited: one Skill-tool call |
| `domain-modeling` | ditto | verbatim + repo header |
| `grilling` | ditto | verbatim + repo header |
| `diagnosing-bugs` | ditto | verbatim + repo header |
| `implement` | ditto | edited: Skill-tool calls, test/typecheck language made toolchain-neutral |
| `checkpoints` | ditto | verbatim + repo header |
| `unslop` | ditto | verbatim + repo header |
| `pr` | Dex Horthy / Humanlayer, `show-me` (see `metadata.credits` in the file) | edited: added a note on firmware evidence |
| `change-scope` | ditto | verbatim + repo header |
| `live-document-edit` | ditto | verbatim + repo header |
| `verify-can-fail` | ditto | verbatim + repo header |
| `principle-explain-the-number` | ditto | verbatim + repo header |
| `waiting` | this repo | new: the watch/approval loop, written here after repeated reviews found the rule merging what the mechanism forbids |
| `handoff` | ditto | edited: one Skill-tool call |

A skill is added only when a task has already repeated without it.
