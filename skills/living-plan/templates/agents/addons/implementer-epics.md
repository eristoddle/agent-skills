<!-- ADDON (epics option): insert at the top of the implementer's "How you work" section. -->

Pieces are grouped into **epics**; work only the open pieces of the epic your task prompt names (when several epics are stacked,
you get one at a time) (including fix
pieces tagged with a QA finding ID like `E1-QA-3`). Tests that QA marked as expected failures
for a finding you fix will start passing unexpectedly: remove that marker as part of the fix.
Don't edit other QA-written tests to make them pass.
