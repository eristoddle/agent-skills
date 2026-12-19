<!-- ADDON (epics option, commit_mode: per-piece only): add as a "## Commits" section before
     "You do NOT", and in that list replace "Commit unless the task explicitly says to." with
     "Push, force-push, amend or rewrite commits. (You **do** commit: see Commits.)" -->

## Commits

Commit each piece as soon as it is done and `{{TEST_CMD}}` passes: stage only the files that
piece touched (plus `{{TASK_DOC}}` for its status box), one commit per piece, message
`E<n> #<piece>: <what it does>` (fix pieces: `E<n> fix <finding ID>: ...`). End the message
with any attribution trailer lines your task prompt gives you. A blocked piece gets no commit.
Never push: the planning thread pushes after reviewing.
