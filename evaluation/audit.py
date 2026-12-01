"""Independent audit and matched old/candidate score comparison."""
from collections import defaultdict,Counter
from pathlib import Path
import csv
import dataclasses
import io
import json
import sys
import zipfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import hashlib
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
from chess_student_app.controller import GameConfig,stable_id
import chess
import chess.pgn
run=ROOT/'evaluation/results'
m=json.loads((run/'manifest.json').read_text())
pgn_games={}
with (run/'games.pgn').open(encoding='utf-8') as stream:
    while (game:=chess.pgn.read_game(stream)) is not None:
        game_id=game.headers.get('GameID')
        if game_id in pgn_games:raise ValueError('Duplicate PGN GameID: '+str(game_id))
        pgn_games[game_id]=game
with zipfile.ZipFile(ROOT/'evaluation/evidence.zip') as archive:
    if archive.testzip() is not None:raise ValueError('Corrupt evidence archive')
    archived_variants={name:archive.read(name) for name in archive.namelist()
                       if name.startswith('experiments/variants/') and name.endswith('.py')}
freeze=json.loads((ROOT/'experiments/freeze.json').read_text())
included=[entry for entry in freeze['entries'] if entry['included']]
if len(included)!=70 or len(archived_variants)!=70:raise ValueError('Incomplete frozen variants')
for entry in included:
    if hashlib.sha256(archived_variants[entry['path']]).hexdigest()!=entry['sha256']:
        raise ValueError('Frozen variant hash mismatch: '+entry['entry_id'])
paths=[run/n for n in ['baseline.jsonl','retained.jsonl','lane-0.jsonl','lane-1.jsonl'] if (run/n).exists()]
records=[json.loads(line) for p in paths for line in p.read_text().splitlines()]
expected={}
for task in m.get('comparison_tasks',m['tasks']):
    for i,(pos,white) in enumerate(task['games'],1):
        fen=m['positions'][pos]['fen'];seed=m['seed']+pos*100+i
        if task['version']=='old' and m.get('baseline_reused'):
            match_id=stable_id(m['baseline_reference_id'],task['category'],task['opponent'])
        else:
            match_id=stable_id(m.get('id_namespace',m['run_id']),task['version'],task['opponent'])
        gid=stable_id(match_id,i,seed,fen)
        expected[gid]=(task['version'],task['opponent'],task['category'],task['selection_group'],white,fen,seed,i)
issues=[];seen=set()
stats=defaultdict(lambda:dict(games=0,wins=0,draws=0,losses=0,points=0.,faults=0,opponent_faults=0))
timings=defaultdict(list);memory=defaultdict(list);commits=defaultdict(list)
terminations=defaultdict(Counter)
for record in records:
    r=record['result'];gid=r['game_id'];version=record['version'];opponent=record['opponent']
    if gid in seen:issues.append([gid,'duplicate'])
    seen.add(gid)
    actual=(version,opponent,record['category'],record['selection_group'],r['white_id']=='agent001',r['starting_fen'],r['seed'],r['match_game_index'])
    if expected.get(gid)!=actual:issues.append([gid,'schedule mismatch'])
    if record['game_config']!=dataclasses.asdict(GameConfig()):issues.append([gid,'config mismatch'])
    b=chess.Board(r['starting_fen'])
    for uci in r['moves']:
        move=chess.Move.from_uci(uci)
        if move not in b.legal_moves:issues.append([gid,'illegal recorded move']);break
        b.push(move)
    pgn=pgn_games[gid]
    if (pgn.errors or [x.uci() for x in pgn.mainline_moves()]!=r['moves']
        or pgn.board().fen()!=r['starting_fen'] or pgn.end().board().fen()!=b.fen()
        or pgn.headers['Result']!=r['result']):issues.append([gid,'PGN mismatch'])
    if r['fault_agent_id'] is None and r['termination_code']!='double_forfeit':
        outcome=b.outcome(claim_draw=True)
        if r['termination_code']=='maximum_plies':
            valid=len(r['moves'])==500 and r['result']=='1/2-1/2'
        else:valid=outcome is not None and outcome.result()==r['result'] and outcome.termination.name.lower()==r['termination_code']
        if not valid:issues.append([gid,'ending mismatch'])
    clocks={r['white_id']:30.,r['black_id']:30.}
    for call in record['move_callbacks']:
        who=call['agent_id'];elapsed=call['elapsed_seconds']
        if elapsed>min(5.,clocks[who])+.005:issues.append([gid,'callback cap exceeded'])
        clocks[who]-=elapsed
        if call['ply']<=len(r['moves']):clocks[who]+=.3
        if who=='agent001':timings[version].append(elapsed)
    for color in ['white','black']:
        if abs(max(0,clocks[r[color+'_id']])-r[color+'_time'])>1e-6:issues.append([gid,'clock mismatch'])
    for audit in record['process_audits']:
        if (audit['affinity_mask']!=m['core_masks'][record['lane']] or audit['memory_limit_bytes']!=512*1024**2
            or audit.get('tree_commit_limit_bytes')!=512*1024**2 or len(audit.get('worker_tree_pids',[]))!=1):
            issues.append([gid,'resource attachment mismatch'])
    memory[version].extend(x['peak_rss_bytes']/1024**2 for x in record['resources'] if x['role']=='agent001')
    commits[version].extend(x['peak_commit_bytes']/1024**2 for x in record['resources'] if x['role']=='agent001')
    score=r['white_score'] if r['white_id']=='agent001' else r['black_score']
    theirs=r['black_score'] if r['white_id']=='agent001' else r['white_score']
    row=stats[(version,opponent)]
    row['games']+=1;row['points']+=score
    row['wins']+=int(score>theirs);row['draws']+=int(score==theirs==.5)
    row['losses']+=int(score<theirs or r['termination_code']=='double_forfeit')
    faults=record['initialization_faults']+record['hook_faults']
    for who,field in [('agent001','faults'),(opponent,'opponent_faults')]:
        row[field]+=sum(f['agent_id']==who for f in faults)
        row[field]+=int(r['fault_agent_id']==who and not any(f['agent_id']==who for f in record['initialization_faults']))
    terminations[version][r['termination_code']]+=1
totals={}
opponent_group={t['opponent']:(t['category'],t['selection_group']) for t in m['tasks']}
for version in ['old','candidate']:
    groups={}
    for group in ['all','benchmark','student','challenge','additional']:
        rows=[row for (v,n),row in stats.items() if v==version and (group=='all' or group in opponent_group[n])]
        total={k:sum(r[k] for r in rows) for k in ['games','wins','draws','losses','points','faults','opponent_faults']}
        total['percentage']=100*total['points']/total['games'] if total['games'] else None
        groups[group]=total
    totals[version]=groups
checks={name:(hashlib.sha256(archived_variants[info['path']]).hexdigest() if info['path'] in archived_variants else digest(ROOT/info['path']))==info['sha256']
        for name,info in m['sources'].items()}
if not all(checks.values()):issues.append(['sources','hash mismatch'])

if set(expected)!=seen:issues.append(['schedule','missing or extra records'])
assert len(records)==360 and len(stats)==86
assert len(pgn_games)==360 and set(pgn_games)==seen
published=json.loads((run/'summary.json').read_text())
if totals!=published['totals']:issues.append(['summary','recomputed score mismatch'])
with (run/'scores.csv').open(newline='',encoding='utf-8') as f:
    score_rows=list(csv.DictReader(f))
if len(score_rows)!=86:issues.append(['scores','wrong row count'])
for row in score_rows:
    actual=stats[(row['version'],row['opponent'])]
    for field,value in actual.items():
        if float(row[field])!=value:issues.append(['scores',row['version'],row['opponent'],field])
validation=json.loads((run/'final-validation.json').read_text())
if not validation['submission_ready'] or not all(c['passed'] for c in validation['checks']):
    issues.append(['validation','historical final validation did not pass'])
print(json.dumps({'passed':not issues,'records':len(records),'opponents':len(stats)//2,
 'source_hashes_verified':len(checks),'frozen_variants_verified':len(included),'totals':{v:totals[v]['all'] for v in totals},
 'issues':issues},indent=2))
if issues:raise SystemExit(1)
