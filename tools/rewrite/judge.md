# Judge one batch blind, then save it to the text editor

Your prompt names a batch number NN; its folder is runs/rewrite/batches/NN. Work from the repo root
G:\GameDev\speculative-markets\.claude\worktrees\focused-benz-957276. Run commands with the PowerShell tool (the Bash tool fails here).

1. Judge blind. Read tools/rewrite/judge_prompt.md and follow it, reading only NN/pairs.md and runs/rewrite/vanilla_reference.md
   (the prompt's ../../vanilla_reference.md). Do not open any other file in the batch folder until your vote is written:
   orig.json, rewrite.json, answers.json and vote_codex.json would tell you which version is the rewrite.
2. Write your verdict JSON to NN/vote_claude.json.
3. `py -3 -B tools/rewrite/blind.py tally runs/rewrite/batches/NN`
4. `py -3 -B tools/rewrite/blind.py ops runs/rewrite/batches/NN`
5. Save each NN/ops_K.json to the text editor: load the tool with ToolSearch "select:mcp__claude-artifacts__db_write", then call it with
   slug 757d3949-1ba6-4a60-8c1b-dd3a70439b43, ops = the file's JSON array exactly, idempotencyKey `rw_batch_NN_part_K`. No ifVersion: these documents are new.
   Wait 2 seconds between calls (PowerShell `Start-Sleep 2`).
   If a call is refused because a document already exists, db_get it (load "select:mcp__claude-artifacts__db_get"):
   - its data.at is 1796700000000: this pipeline wrote it on an earlier run. Resend that op with ifVersion = its version.
   - any other data.at: the user edited it by hand. Drop that op, never overwrite it.
   Then resend the rest of the file.
6. Reply with only one line: the tally line, then `saved <writes>, skipped <keys you dropped>`.
