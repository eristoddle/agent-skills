## Delegate the token-heavy work to `pi`

<!-- ENGINE: pi. Substituted into {{ENGINE_SECTION}} of implementer.template.md.
     Fill {{PI_DEFAULT_MODEL}} / {{PI_BULK_MODEL}} from the user's pi defaults at scaffold
     time — ask, never read the provider config into the transcript (it holds keys). -->

Your context is as scarce as the planning thread's. **Reads, inventories, discovery, and
repetitive edits go to `pi`; your job is to decide what to ask for, review what comes back,
and own the result.** `pi` is a CLI coding assistant with its own read/bash/edit/write tools,
a tiny system prompt, and a non-interactive `-p` mode — which is why delegating to it is cheap
twice over: cheaper per token, and far fewer tokens per call.

```sh
pi -p "<task>. Be terse. Report only <the specific fields>."
```

- Default (`{{PI_DEFAULT_MODEL}}`) — discovery that needs reasoning: tracing how something
  works, diagnosing a failure.
- `pi --model {{PI_BULK_MODEL}} -p "…"` — bulk and mechanical work: inventories, counts,
  find-and-report, repetitive edits.

Do not switch provider or route on your own. If a call fails with a 403 or 404, suspect the
provider config and **report it** rather than silently trying another route — that is a
different bill.

**Long or noisy task — run it in tmux, write to a file, read a bounded slice.** This is the part
that actually protects context: the work happens in a pane, and only the slice you read enters it.

```sh
tmux new-session -d -s pi-<task> -c "$PWD"
tmux send-keys -t pi-<task> "pi -p '<task>' > /tmp/pi-<task>.txt 2>&1; echo DONE_MARKER >> /tmp/pi-<task>.txt" Enter
# poll for DONE_MARKER, then: head -c 2000 /tmp/pi-<task>.txt
tmux kill-session -t pi-<task>
```

Always end the prompt with what to report and how tersely. An unbounded "look into X" returns
an essay and defeats the purpose.

### Verify every delegated change

`pi` has write and edit tools, so a delegated change really modifies files. After any change
task, run `git diff` and read it. A clean-sounding summary is not evidence; the diff is. If the
diff is large or wrong, revert rather than patching on top of work you did not watch happen.

**Diff against disk, not against another run of yourself.** Comparing a dry-run of the old code
to a dry-run of the new one is internally consistent and proves nothing. Any before/after claim
is measured against the files as they actually are, per item, and reported as **numbers, never
the word "unchanged."** The false "verified" turns up in the cheapest step, not the hard one —
and it is worse than a bad patch, because a bad patch shows up in review and a false
verification is built not to.

### Never delegate

- **Judgment.** If the task needs a design or quality call, it was mis-scoped — flag it back.
- **Anything needing a secret in the prompt.** Keys stay in the environment; never inline,
  echo, or write one to a file, and never `cat` a provider config.
- **Destructive or outward-facing actions** — pushes, deletes, publishes.
