#!/usr/bin/env bash
set -euo pipefail
git config user.name 'github-actions[bot]'
git config user.email '41898282+github-actions[bot]@users.noreply.github.com'
git add -- loop_queue.json
git commit --only -m "Mystery Loop: $1 (run $GITHUB_RUN_ID, attempt $GITHUB_RUN_ATTEMPT)" -- loop_queue.json
# Never overwrite another run or a human edit. A reservation must actually land.
receipt=$(git push --porcelain origin HEAD:refs/heads/main)
printf '%s\n' "$receipt"
grep -q '^ ' <<< "$receipt" || exit 1
