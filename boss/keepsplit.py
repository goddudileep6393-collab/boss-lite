# 20 Dec owner: "stop all, keep voice". The boss is stopped (R2 cost), so this keeps ONLY the 4 voice accounts'
# Meta workers alive. A worker is started only when its account has no live run AND its inbox has a job (cheap: 1 list
# per account per 3 min). Same config as the boss used (copied from the newest config of that account).
import sys, re, json, time, urllib.request
sys.argv = ['x']
exec(open('C:/Users/goddu/eduorbex_safety_1217/live/lib/b2r.py').read())
sys.path.insert(0, 'C:/Users/goddu/eduorbex_safety_1217/live')
from unfreeze import _tok, _gh
s3, B = M.T.s3, M.T.B
import os; VOICE = [int(x) for x in os.environ.get('KV_ACC', '28,30,31,32').split(',')]; REPO = os.environ.get('KV_REPO', 'dileep143-droid/shorts-render')   # 22 Dec owner 'run as usual like before': Meta 1-20 on dileep123, 21-32 on dileep143 (like the boss lane.py)
T = _tok()[os.environ.get('KV_TOK', 'GITHUB_TOKEN')]
OTHER = [('dileep143-droid/shorts-render', _tok()['GITHUB_TOKEN']), ('dileep123-droid/shorts-render', _tok()['GITHUB_TOKEN2'])]
assert _gh(T, '/repos/' + REPO)['private'] is False
def log(*a): print(time.strftime('%H:%M'), *a, flush=True)
def last_cfg(a):
    L = s3.list_objects_v2(Bucket=B, Prefix=f's2work/ai_lane/workers/w{a}_').get('Contents', [])
    L = [o for o in L if o['Key'].endswith('.json')]
    return json.loads(s3.get_object(Bucket=B, Key=max(L, key=lambda o: o['LastModified'])['Key'])['Body'].read())
RESCUED = set()
log('keeper start: Meta', ','.join(map(str, VOICE)), 'on', REPO.split('/')[0])
while True:
    try:
        runs = [r for R_, T_ in OTHER for r in _gh(T_, f'/repos/{R_}/actions/workflows/meta_worker.yml/runs?per_page=60')['workflow_runs']]   # live check on BOTH accounts: never 2 workers for one Meta account
        live = {int(m[1]) for r in runs if r['status'] in ('in_progress', 'queued', 'waiting', 'pending')
                for m in [re.search(r'workers/w(\d+)_', r['display_title'])] if m}
        # 21 Dec: RESCUE - a crashed worker leaves jobs 'sent'/'started'; re-queue them as collect-only (same chat) so a new worker fetches the answer
        objs = s3.list_objects_v2(Bucket=B, Prefix='s2work/ai_lane/').get('Contents', [])
        recent = [o['Key'] for o in objs if o['Key'].endswith('/result.json') and '/workers/' not in o['Key'] and time.time() - o['LastModified'].timestamp() < 4 * 3600]
        for k in recent:
            try: r = json.loads(s3.get_object(Bucket=B, Key=k)['Body'].read())
            except Exception: continue
            m = re.match(r'w(\d+)_', str(r.get('worker', '')))
            if r.get('state') not in ('sent', 'started') or not m or int(m[1]) in live or int(m[1]) not in VOICE: continue
            n = r['name']
            if n in RESCUED: continue
            try: ch = json.loads(s3.get_object(Bucket=B, Key=f's2work/ai_lane/{n}/chat.json')['Body'].read())['chat']
            except Exception: ch = None
            if not ch: continue
            s3.put_object(Bucket=B, Key=f's2work/ai_lane/workers/w{m[1]}/inbox/{n}.json', Body=json.dumps({'name': n, 'prompt': '', 'chat': ch, 'out': f's2work/ai_lane/{n}/', 'max_min': 30, 'stable_s': 60, 'need': 'DONE'}).encode(), ContentType='application/json')
            RESCUED.add(n); log('rescued', n, 'on', m[1])
        mine = sum(1 for r in runs if r['status'] in ('in_progress', 'queued') and REPO in r.get('url', ''))   # 22 Dec owner: leave slots for storage jobs
        for a in VOICE:
            if a in live: continue
            if mine >= int(os.environ.get('KV_MAX', '99')): break
            inbox = s3.list_objects_v2(Bucket=B, Prefix=f's2work/ai_lane/workers/w{a}/inbox/', MaxKeys=5).get('KeyCount', 0)
            if not inbox: continue
            cfg = last_cfg(a); name = f"w{a}_{time.strftime('%d%H%M%S')}"; key = f's2work/ai_lane/workers/{name}.json'
            cfg['name'] = name; cfg.pop('clips', None); cfg['lane'] = 'drive'; cfg['idle_min'] = 15; cfg['tabs'] = 10 if a in (28, 30, 31, 32) else 20   # 21 Dec: voice tabs (video pages) crashed the browser at 20; text is fine at 20   # 21 Dec: Drive lane
            try: s3.delete_object(Bucket=B, Key=cfg['dir'] + 'STOP_ALL')
            except Exception: pass
            s3.put_object(Bucket=B, Key=key, Body=json.dumps(cfg).encode(), ContentType='application/json')
            r = urllib.request.Request(f'https://api.github.com/repos/{REPO}/actions/workflows/meta_worker.yml/dispatches', method='POST',
                                       data=json.dumps({'ref': 'main', 'inputs': {'job': key}}).encode(),
                                       headers={'Authorization': 'token ' + T, 'Accept': 'application/vnd.github+json'})
            urllib.request.urlopen(r, timeout=60)
            log('started voice worker', name, 'inbox jobs', inbox); mine += 1
    except Exception as e: log('error', type(e).__name__, str(e)[:120])
    time.sleep(90)
