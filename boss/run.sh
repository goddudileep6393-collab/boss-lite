#!/usr/bin/env bash
# boss-lite (22 Dec 2026 owner): the boss on a NEW public repo, careful: ONE job only (limit on this account = 5), NOT 24/7:
# each run works RUN_MIN minutes (default 240) and stops; the schedule starts it every 6 h -> about 2 h rest per cycle.
# Restores code+data pack from the Drive lane, runs the keepers (Meta 1-26 -> dileep123, 27-32 -> dileep143) and the
# listener-check jobs in boss/jobs.txt, then saves the changed results back to Drive. Public log = counts only.
set -u
O="$(cd "$(dirname "$0")" && pwd)"; export MB_DATA="$HOME/mb" PYTHONPATH="$O/.." PYTHONUTF8=1 PYTHONIOENCODING=utf-8 LANE=drive
RUN_MIN="${RUN_MIN:-240}"; T0=$(date +%s); L="$MB_DATA/logs"; mkdir -p "$L"
say() { echo "$(TZ=Asia/Kolkata date +%H:%M) $*"; }
cd "$MB_DATA"
python "$O/lane_io.py" get pack.tgz /tmp/pack.tgz > /dev/null && tar xzf /tmp/pack.tgz -C "$MB_DATA" || { say "pack restore FAILED"; exit 1; }
python "$O/lane_io.py" get state.tgz /tmp/state.tgz > /dev/null && tar xzf /tmp/state.tgz -C "$MB_DATA" && say "state restored" || say "no saved state yet"
E="$MB_DATA/C/Users/goddu/.gemini/antigravity/scratch/eduorbex"; mkdir -p "$E"
printf 'GITHUB_TOKEN=%s\nGITHUB_TOKEN2=%s\nCF_R2_ENDPOINT=%s\nCF_R2_ACCESS_KEY_ID=%s\nCF_R2_SECRET_ACCESS_KEY=%s\n' "$GH143" "$GH123" "$CF_R2_ENDPOINT" "$CF_R2_ACCESS_KEY_ID" "$CF_R2_SECRET_ACCESS_KEY" > "$E/.env"
export MB_ENV_FILE="$E/.env"
say "restored | files: $(find "$MB_DATA" -type f | wc -l)"
P=(); n=0
while IFS='|' read -r name envs cmd; do
  [ -z "$name" ] || [ "${name:0:1}" = "#" ] && continue
  ( cd "$O" && env $envs bash -c "$cmd" >> "$L/$name.log" 2>&1 ) & P+=($!); n=$((n+1))
done < "$O/jobs.txt"
say "jobs started: $n"
save() { tar czf /tmp/state.tgz -C "$MB_DATA" C/Users/goddu/eduorbex_safety_1217/live/lang/listen C/Users/goddu/eduorbex_safety_1217/live/lang/out2 C/Users/goddu/eduorbex_safety_1217/live/lang/out2_bak_listen 2>/dev/null; python "$O/lane_io.py" put state.tgz /tmp/state.tgz > /dev/null && say "state saved"; }
k=0
while [ $(( $(date +%s) - T0 )) -lt $((RUN_MIN * 60)) ]; do
  sleep $([ "${DEBUG:-0}" = "1" ] && echo 60 || echo 300); k=$((k+1)); [ $((k % 6)) -eq 0 ] && save
  alive=0; for p in "${P[@]}"; do kill -0 "$p" 2>/dev/null && alive=$((alive+1)); done
  say "minute $(( ($(date +%s) - T0) / 60 )) | jobs alive $alive of $n | listener files $(ls "$MB_DATA"/C/Users/goddu/eduorbex_safety_1217/live/lang/listen/*.json 2>/dev/null | wc -l)"
  [ "$alive" -eq 0 ] && break
done
for p in "${P[@]}"; do kill "$p" 2>/dev/null; done   # only the PIDs this run started
sleep 5; save
[ "${DEBUG:-0}" = "1" ] && for f in "$L"/*.log; do echo "== $(basename $f): $(wc -l < $f) lines"; grep -E "Error|Traceback|No such|not found|denied|Exception" "$f" | sed -E "s/[A-Za-z0-9_-]{30,}/<x>/g" | tail -n 6; done
say "run end"
