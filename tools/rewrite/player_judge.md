# Judge one player-read folder blind

Your prompt names a folder NN; it is runs/rewrite/player/NN. Work from the repo root
G:\GameDev\speculative-markets\.claude\worktrees\focused-benz-957276. Run commands with the PowerShell tool (the Bash tool fails here).

1. Read tools/rewrite/player_judge_prompt.md and follow it, reading only NN/pairs.md and runs/rewrite/vanilla_reference.md.
   Do not open any other file in the folder until your vote is written: orig.json, rewrite.json, why.json, answers.json and
   vote_codex.json would tell you which version is new.
2. Write your verdict JSON to NN/vote_claude.json.
3. `py -3 -B tools/rewrite/blind.py tally runs/rewrite/player/NN`
4. Reply with only the tally line.
