# Runbook: {{TITLE}}

> How to run one recurring procedure in {{PROJECT}}. A runbook is **standing reference**, not
> cooled material: it never archives, it gets edited in place when the procedure changes.
> The planning doc carries one line per runbook (title + link) under `## Runbooks`.
>
> Write one the **second** time a procedure is done by hand, not the first. Once is a task;
> twice is a procedure someone will get wrong on the third run.

**When to run it:** {{TRIGGER — e.g. "before each release", "when a client sends a new brief", "every Monday"}}
**Last run:** {{DATE}} — {{one line: what happened}}

## Before you start

- {{prerequisites: tools installed, files present, credentials in the environment (never in this file)}}

## Steps

1. {{exact command or action — copy-pasteable where possible}}
2. …

## Check it worked

- {{what "done" looks like, measured against files on disk, not a summary}}

## If it fails

Look in `docs/debug-log.md` for the symptom first. Anything new that breaks here gets an
entry there, and a link back to this runbook.

- {{known failure}} → [[debug-log#{{entry}}]]
