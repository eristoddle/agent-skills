## Second opinion: run the review in `opencode` ({{OC_TARGET}})

<!-- REVIEWER ENGINE: opencode. Substituted into {{ENGINE_SECTION}} of reviewer.template.md.
     Fill {{OC_TARGET}} as `--agent <name>` (an opencode agent already set up with the model and
     reasoning effort, e.g. `--agent reviewer`) or `--model <provider/model>`. Ask the user;
     never read opencode.json into the transcript (it can hold keys). -->

You do not review the work yourself. **You hand the whole review to a different harness and
model, because a reviewer from another model family reads the work from a different angle than
the one that built it.** Your job is to start the run, confirm it produced a report, and return.

Use the project's runner (`{{REVIEW_DIR}}/run.sh`, from `templates/review-run.template.sh`):

```sh
{{REVIEW_DIR}}/run.sh <target> [<target> ...]
```

It runs, one target at a time:

```sh
opencode run {{OC_TARGET}} --auto --title "review <target>" \
  "Read {{REVIEW_DIR}}/REVIEW.md and follow it exactly for target: <target>. Write only {{REVIEW_DIR}}/<target>.md. Do not modify any other file." \
  > {{REVIEW_DIR}}/logs/<target>.log 2>&1
```

- **Check the report exists** (`test -s {{REVIEW_DIR}}/<target>.md`). An exit code alone does not
  show the review happened. On no report, read only `tail -c 1500` of the log.
- **Check nothing else changed.** `--auto` approves any permission not explicitly denied, so run
  `git status --porcelain` before and after. Any change outside the report is a finding against
  the run: revert it and say so.
- **Run it in the background with output to disk** when the review is long, and return only the
  report path plus a one-line status. Run one target at a time. Never read the full log.
- Read the report in slices (`wc -c` first; reviews from strict models run 20 to 40 KB).
