# Module: logs

Read what the automated parts wrote this week and find the misfires. Read-only. This module is only as good as the logs the setup actually writes. Where nothing logs, the finding is "this runs unobserved."

**Inputs:** window (default 7 days). **Output:** a findings list; any misfire becomes the input for `tighten-rule`.

## Steps

1. **Find what writes logs.** Bounded, no file contents yet:
   - hook commands in `~/.claude/settings.json` (and the project's): note any `>>`/`>` redirect or log path inside the script they call;
   - scheduled jobs: `crontab -l 2>/dev/null | grep -v '^#'`, `ls ~/Library/LaunchAgents` on macOS, `systemctl --user list-timers` on Linux, and Claude Code routines if the schedule tool is available;
   - anything the user names.
2. **For each log**, check size first (`wc -l`), then read only the window: `tail -n 200` or a `grep` for the date range. Never `cat` a log.
3. **Group and count**: per source, runs vs. failures (non-zero exit, `error`, `Traceback`, `denied`), and anything that fired when it shouldn't have, or didn't fire when it should.
4. **Report** in under 15 lines: per source, `ok N / failed N / suspicious N`, with the single worst misfire quoted in one or two lines. Sources with no log at all go in a separate "unobserved" line.

## Done when

Every hook and scheduled job is either counted or listed as unobserved. One misfire is named as the `tighten-rule` candidate (or "none this week"). Append to the run log.
