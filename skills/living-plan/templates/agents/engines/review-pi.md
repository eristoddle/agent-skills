## Second opinion: run the review in `pi` ({{PI_REVIEW_MODEL}})

<!-- REVIEWER ENGINE: pi. Substituted into {{ENGINE_SECTION}} of reviewer.template.md.
     Fill {{PI_REVIEW_MODEL}} with a model from a different family than the one that builds the
     work (ask the user; never read pi's provider config into the transcript, it holds keys).
     Less tested than the opencode engine as of 2026-11-28. -->

You do not review the work yourself. **You hand the whole review to `pi` on a different model,
because a reviewer from another model family reads the work from a different angle than the one
that built it.** Your job is to start the run, confirm it produced a report, and return.

Use the project's runner (`{{REVIEW_DIR}}/run.sh`, from `templates/review-run.template.sh`). For
pi it runs:

```sh
pi -p --no-session --model {{PI_REVIEW_MODEL}} --tools read,bash \
  "Read {{REVIEW_DIR}}/REVIEW.md and follow it exactly for target: <target>. Print the full report to stdout and nothing else. Do not modify any file." \
  > {{REVIEW_DIR}}/<target>.md 2> {{REVIEW_DIR}}/logs/<target>.log
```

- **pi prints the report and the shell saves it**, so pi never needs `write` or `edit`. If the
  contract needs no web or command checks, drop `bash` too (`--tools read`) and the review is
  read-only by construction.
- **With `bash` allowed, check nothing else changed:** `git status --porcelain` before and after.
  Any change outside the report is a finding against the run: revert it and say so.
- **Check the report is real** (`test -s`, and that it starts with the contract's report heading).
  On failure read only `tail -c 1500` of the log.
- Run long reviews in the background (or tmux) with output to disk; return only the report path
  plus a one-line status. One target at a time.
