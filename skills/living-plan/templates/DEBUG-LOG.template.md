# Debug log — {{PROJECT}}

> Things that broke and how they got fixed, **indexed by symptom**. The session log records
> the same events by date; this file is how you find them again when the symptom comes back.
> Newest first. Before debugging anything, grep this file for the error text.
>
> An entry is **copied** here, not moved: the session entry stays where it is, and the two link
> to each other. Add one when the fix was non-obvious, took more than one attempt, or is likely
> to recur. A typo fix does not need an entry.
>
> If an entry's **Seen** count reaches 3, the fix belongs in a runbook, the conductor, or the
> agent definition, so it stops happening rather than getting faster to look up.

<!-- Entry format:

## {{symptom, written the way you would search for it: the error text or what you saw}}
- **Seen:** {{DATE}} ([[session or task link]]) · count: 1
- **Cause:** {{the actual root cause, not the first guess}}
- **Fix:** {{what fixed it, with the command or file}}
- **Not the fix:** {{what looked right and wasn't (optional, often the most useful line)}}
- **Related:** {{[[Dxx]], [[runbook]]}}

-->
