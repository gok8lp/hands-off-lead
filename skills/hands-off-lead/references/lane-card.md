# Lane card

Copy this into the sub-agent's prompt. Leave nothing empty.

```text
Lane:        short unique name
Goal:        one result that can be seen
Inputs:      full paths to read, and the decisions already made, with reasons
Owns:        the only files or folders it may write
Do not touch: everything else, by name: the files of the other lanes, configuration, secrets
Depends on:  the lane that must finish first, or "nothing"
Done when:   command -> expected result (one line each)
Stop when:   time limit reached, access missing, or the goal needs a file it does not own
Way back:    commit or backup, and the command that returns to it
Report:      changed files, commands run with their results, open problems. At most 30 lines
Checked by:  a sub-agent that did not write it
```

Example:

```text
Lane:        api-pagination
Goal:        GET /orders returns 50 rows per page and a next link
Inputs:      src/api/orders.py, docs/api.md (section Paging). Decided: cursor, not page numbers, because rows are added all the time
Owns:        src/api/orders.py, tests/test_orders.py
Do not touch: src/api/auth.py (lane api-login), migrations/
Depends on:  nothing
Done when:   pytest tests/test_orders.py -> all pass, including a new test for the last page
Stop when:   20 minutes, or a schema change is needed
Way back:    git restore --source=4f2a91c src/api/orders.py tests/test_orders.py
Report:      see above
Checked by:  lane review
```
