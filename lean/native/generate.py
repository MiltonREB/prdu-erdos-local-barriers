#!/usr/bin/env python3
"""Translate original sign words to exact natural-number literals for Lean.
No optimization engine and no externally supplied penalty values are trusted."""
from pathlib import Path
import argparse, gzip, hashlib
HERE=Path(__file__).resolve().parent
CASES = {
    'N88P4': (88,34,13,4,1378,'N88_P4_seed.txt','N88_P4_cap13.txt.gz'),
    'N88P5': (88,34,13,5,260,'N88_P5_seed.txt','N88_P5_cap13.txt.gz'),
    'N80P1': (80,31,9,1,158,'N80_P1_seed.txt','N80_P1_cap9.txt.gz'),
    'N88P2': (88,34,10,2,170307,'N88_P2_witness.txt','N88_P2_cap10.txt.gz')
}
def word(s,n):
    if len(s)!=2*n or s.count('+')!=n or s.count('-')!=n:
        raise ValueError('invalid balanced word')
    return sum(1<<i for i,c in enumerate(s) if c=='+')
def check_path(data):
    lines=(data/'N88_P4_to_P2.path').read_text().splitlines()
    s=lines[0]; x=word(s,88)
    assert s==(data/'N88_P4_seed.txt').read_text().strip()
    moves=[tuple(map(int,line.split())) for line in lines[1:]]
    assert len(moves)==854
    for i,j in moves:
        assert 0<=i<176 and 0<=j<176 and (x>>i)&1 and not (x>>j)&1
        x^=(1<<i)|(1<<j)
    assert x==word((data/'N88_P2_witness.txt').read_text().strip(),88)
    return moves

def generate(data,out,case):
    moves=check_path(data)
    n,t,cap,p,count,seedname,listname=CASES[case]
    seed=word((data/seedname).read_text().strip(),n)
    raw=gzip.decompress((data/listname).read_bytes())
    words=[word(s,n) for s in raw.decode('ascii').splitlines()]
    assert len(words)==count and len(set(words))==count and seed in words
    # Separate chunks bound the parser's depth even for the 170307-state set.
    chunks=[words[i:i+512] for i in range(0,len(words),512)]
    parts=['import BarrierCore','set_option maxHeartbeats 0',
           'set_option maxRecDepth 100000','namespace LocalBarrier',
           f'-- SHA256 of decompressed oriented states: {hashlib.sha256(raw).hexdigest()}',
           f'def root : Word := {seed}']
    for j,c in enumerate(chunks):
        parts+=[f'def chunk{j} : List Word := [',',\n'.join(map(str,c)),']']
    parts+=['def states : List Word := List.flatten ['+', '.join(f'chunk{j}' for j in range(len(chunks)))+']']
    parts += [
        f'theorem root_metrics : balanced {2*n} root ∧ energy {2*n} root = {t+1} ∧ penalty {2*n} {t} root = {p} := by native_decide',
        'theorem root_member : root ∈ states := by native_decide',
        f'theorem count_exact : states.length = {count} := by native_decide',
        f'#eval "ROOT AND {count} STATES LOADED: {case}"',
        f'theorem rows_checked : closureOK {2*n} {t} {cap} {p} states = true := by native_decide',
        f'theorem closed_certificate : Closed {2*n} {t} {cap} (penalty {2*n} {t} root) states := by',
        f'  have h : penalty {2*n} {t} root = {p} := root_metrics.2.2',
        '  rw [h]',
        '  exact closure_sound rows_checked',
        f'theorem lower_barrier : ¬ ImprovesAt {2*n} {t} {cap} root := closed_excludes root_member closed_certificate',
        '#print axioms lower_barrier',
        f'#eval "CLOSED SET AND LOWER BARRIER: {case} >= {cap+1} PASS"']
    if case=='N88P4':
        parts+=['import_dummy_marker'] # path is checked in its separate module first
        parts.pop()
        parts += ['def moves : List Move := [', ',\n'.join(f'({i},{j})' for i,j in moves),']',
                  'theorem moves_count : moves.length = 854 := by native_decide',
                  'theorem legal_path : pathOK 176 34 14 root moves = true := by native_decide',
                  'theorem end_metrics : energy 176 (endWord root moves) = 35 ∧ penalty 176 34 (endWord root moves) = 2 := by native_decide',
                  'theorem improvement : ImprovesAt 176 34 14 root := by',
                  '  refine ⟨endWord root moves, path_sound legal_path, ?_⟩',
                  '  rw [end_metrics.2, root_metrics.2.2]',
                  '  decide',
                  'theorem N88_P4_exact : ExactBarrier 176 34 14 root := exact_from_bounds lower_barrier improvement',
                  '#print axioms N88_P4_exact',
                  '#eval "N88 P4 EXACT BARRIER = 14 PASS"']
    parts += ['end LocalBarrier','']
    out.write_text('\n'.join(parts))

def path_only(data,out):
    n=88;t=34
    moves=check_path(data)
    seed=word((data/'N88_P4_seed.txt').read_text().strip(),88)
    goal=word((data/'N88_P2_witness.txt').read_text().strip(),88)
    parts=['import BarrierCore','set_option maxHeartbeats 0','set_option maxRecDepth 100000',
           'namespace LocalBarrier',
           f'def pathRoot : Word := {seed}',f'def pathGoal : Word := {goal}',
           'def pathMoves : List Move := [',',\n'.join(f'({i},{j})' for i,j in moves),']',
           'theorem path_root_metrics : balanced 176 pathRoot ∧ energy 176 pathRoot = 35 ∧ penalty 176 34 pathRoot = 4 := by native_decide',
           'theorem path_goal_metrics : balanced 176 pathGoal ∧ energy 176 pathGoal = 35 ∧ penalty 176 34 pathGoal = 2 := by native_decide',
           'theorem path_moves_count : pathMoves.length = 854 := by native_decide',
           'theorem path_legal : pathOK 176 34 14 pathRoot pathMoves = true := by native_decide',
           'theorem path_endpoint : endWord pathRoot pathMoves = pathGoal := by native_decide',
           'theorem path_upper_barrier : ImprovesAt 176 34 14 pathRoot := by',
           '  refine ⟨pathGoal, ?_, ?_⟩',
           '  · rw [← path_endpoint]',
           '    exact path_sound path_legal',
           '  · rw [path_goal_metrics.2.2, path_root_metrics.2.2]',
           '    decide',
           '#print axioms path_upper_barrier',
           '#eval "N88 UPPER IMPROVEMENT BARRIER <= 14: PASS"',
           'end LocalBarrier','']
    out.write_text('\n'.join(parts))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--data',type=Path,required=True)
    ap.add_argument('--out',type=Path,required=True)
    ap.add_argument('--case',choices=['Path']+list(CASES),required=True)
    a=ap.parse_args()
    a.out.parent.mkdir(parents=True,exist_ok=True)
    if a.case=='Path':path_only(a.data,a.out)
    else:generate(a.data,a.out,a.case)
    print('GENERATED',a.case,a.out.stat().st_size,'bytes')
