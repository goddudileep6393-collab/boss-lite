#!/usr/bin/env bash
# boss-lite, 26 Dec 2026: ONE job at a time on this account. Progress lives on Google Drive, so a new run continues where the last one stopped.
# Public log = counts only.
set -u
O="$(cd "$(dirname "$0")" && pwd)"; export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
RUN_MIN="${RUN_MIN:-240}"; export HOURS=$(python -c "print(round(($RUN_MIN-6)/60,3))")
cd "$O"; rc=0
while IFS='|' read -r name envs cmd; do
  [ -z "$name" ] || [ "${name:0:1}" = "#" ] && continue
  echo "job $name"
  env $envs bash -c "$cmd" || rc=1
done < "$O/jobs.txt"
echo "run end"; exit $rc
