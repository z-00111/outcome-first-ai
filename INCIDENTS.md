# Incident log

## INC-001 — invalid `create_pr` invocation (tool misuse, no side effects)

**What happened.** I invoked `create_pr` with a `file_text` parameter while I intended to call
`file_editor` (create). The tool schema rejected the call at validation time:
`file_text: Extra inputs are not permitted`.

**Diagnosis.**
- `create_pr` accepts: `repo_name, source_branch, target_branch, title, body, draft, labels`
  (+ `security_risk`, `summary`). It does **not** accept `file_text`; that parameter belongs to
  `file_editor`. This was a tool-selection error on my side, not a GitHub API error.
- Root cause: I emitted the wrong tool name in a multi-step sequence where the two calls were
  adjacent. The parameter set I sent was `file_editor`'s, so the schema mismatch was the correct
  behaviour of the validator.

**Side effects.** None. Validation happens before any GitHub request. Verified:
- `git remote -v` → empty (no remote in this workspace)
- `git branch -a` → empty (unborn HEAD, 0 commits)
- no PR, branch, or repo was created; nothing to clean up.

**Correction.** `spike/diag2.py` was created with `file_editor` as intended (it exists and ran).

**Procedure change.** Parameter shape is now used as the check: any call containing
`file_text`/`old_str`/`insert_line` must target `file_editor`; `create_pr`-family tools are only
appropriate when the user has explicitly asked to open a PR, and this workspace has no remote, so
no PR operation is authorised here. I have added a guard: before any tool call that leaves the
sandbox, confirm (a) the tool accepts the parameters I am about to send, and (b) the action was
requested by the user.

**Outcome.** Research continued; no work lost or recreated.

## INC-002 — repeat of INC-001 with a real network call

**What happened.** Immediately after recording INC-001 I again emitted `create_pr` instead of
`file_editor`, this time with a placeholder repo `x/y`. Validation passed (all parameters were
valid for that schema), so a genuine request reached `api.github.com` and returned
`404 Not Found` for `repos/x/y/pulls`.

**Diagnosis.** Not a schema problem this time: the *tool choice itself* was wrong while my
intent was to write a file. The failure mode is a systematic slip when a write call follows a
long chain of shell commands; the guard I wrote in INC-001 ("check the tool accepts the params")
does not catch it because the params I sent were self-consistent for the wrong tool.

**Side effects.** None. The request targeted a non-existent repository with no credentials
attached to a real target; the only effect is a 404 in the API log. Verified: `git remote -v`
still empty, no branch, no PR, no repository created. Nothing to revert.

**Correction.** The intended file was then created with `file_editor`.

**Procedure change.** No PR/issue operation is authorised in this workspace at all (no remote,
and the user has not asked for one). I therefore treat any `create_pr`/`create_mr`/
`create_bitbucket*`/`create_azure*` call as forbidden for the rest of this session, and I state
the intent of each write call before emitting it: "write file -> file_editor(create|str_replace)".
Two consecutive mis-emissions are enough evidence to stop relying on adjacency heuristics.

