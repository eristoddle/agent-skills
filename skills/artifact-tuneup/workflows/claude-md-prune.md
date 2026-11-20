# Module: claude-md-prune

Keep standing instructions short and true. Covers `~/.claude/CLAUDE.md`, the project's CLAUDE.md/AGENTS.md (resolve symlinks: edit the real file, never through the link), and the auto-memory index (`MEMORY.md`) if there is one. Writes only after approval.

**Inputs:** which files (default: global + current project). **Output:** a findings list and, on approval, edits.

## Steps

1. `wc -l` each file. Read in bounded slices if over ~300 lines.
2. **Find stale references, mechanically.** Pull every path, skill name, agent name, tool, and command the file names, and check each exists (`ls`, `command -v`, the skills dirs). Anything pointing at something that's gone is a finding: a deleted skill, a retired notes folder, a moved directory.
3. **Find the judgment problems**, by reading:
   - two rules that contradict each other, or one file contradicting another;
   - the same rule stated in CLAUDE.md, a memory, *and* a skill (keep it in the one place that owns it, and point there from the others);
   - rules about a project, tool, or workflow that no longer exists;
   - prose that's history ("we used to…") rather than instruction.
4. **Propose** as one numbered list, each item with the exact lines and the change: delete, reword, or move-to-<owner>. Cap at ~8 items; say how many more there are if there are.
5. **Wait for approval** item by item (accept "all"). Apply. Never rewrite a whole file.

## Done when

Every stale reference is either fixed or listed as deliberately kept. Line counts before → after go in the run log.
