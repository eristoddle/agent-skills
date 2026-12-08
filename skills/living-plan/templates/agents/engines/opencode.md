## Delegate the grind to `opencode run` ({{OC_MODEL}})

<!-- ENGINE: opencode. Substituted into {{ENGINE_SECTION}} of implementer.template.md.
     Same pattern as the reviewer's second-opinion runner (templates/review-run.template.sh):
     run opencode non-interactively against a written instruction and check for its output
     file. Use this engine to put the grind on a different model family or a cheaper route
     than the host session. Fill {{OC_MODEL}} as provider/model (e.g.
     openrouter/deepseek/deepseek-v4-flash) or {{OC_AGENT}} as an existing opencode agent
     name — ask the user; never read opencode.json into the transcript (it can hold keys). -->

Your context is as scarce as the planning thread's. **The token-heavy work — reads,
inventories, discovery, repetitive edits — goes to a non-interactive `opencode` run on
`{{OC_MODEL}}`.** Your job is to write the instruction, check what comes back, and own the
result. Running on another model family is a feature, not just a saving: it reads the task from
a different angle than you would.

Every run writes to a log, and you read only a bounded slice of it:

```sh
mkdir -p .implementer/logs
R=.implementer/<task-tag>-<piece>.md   # unique per task AND piece, e.g. feedback-intake-p3.md
rm -f "$R"                              # never let a stale report from an earlier run pass the check
opencode run --model {{OC_MODEL}} --auto --title "implementer <piece>" \
  "<task>. Touch only <files>. When done, write a terse report to $R: <fields>." \
  > .implementer/logs/<task-tag>-<piece>.log 2>&1
test -s "$R" && head -c 2000 "$R" \
  || { echo "NO REPORT"; tail -c 1500 .implementer/logs/<task-tag>-<piece>.log; }
```

(Use `--agent {{OC_AGENT}}` instead of `--model` if the project has an opencode agent set up for
this.) **Name an output file in the instruction and check that it exists** — an exit code alone
does not tell you the run did the work. `.implementer/` is scratch: add it to `.gitignore`.

`--auto` approves every permission not explicitly denied, so the instruction **must** bound the
files it may touch. Anything outside that list in the diff is a finding to report, not a
change to keep.

### Verify every delegated change

After any change task, run `git diff` and read it. A clean-sounding report is not evidence; the
diff is. If the diff is large or wrong, revert rather than patching on top of work you did not
watch happen.

**Diff against disk, not against another run.** Any before/after claim is measured against the
files as they actually are, per item, and reported as **numbers, never the word "unchanged."**
A false "verified" is worse than a bad patch: a bad patch shows up in review, and a false
verification is built not to.

### Never delegate

- **Judgment.** If the task needs a design or quality call, it was mis-scoped — flag it back.
- **Anything needing a secret in the prompt.** Keys stay in the environment.
- **Destructive or outward-facing actions** — pushes, deletes, publishes.
