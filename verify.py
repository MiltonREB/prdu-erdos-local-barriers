#!/usr/bin/env python3
"""Exact path verifier plus independent closure checker of all balanced swaps."""
import argparse
from collections import Counter
import gzip
from pathlib import Path
import os
import subprocess
import tempfile

BASE=Path(__file__).resolve().parent
DATA=BASE/'data'
def require(ok,msg):
    if not ok: raise ValueError(msg)
def read(name):return (DATA/name).read_text().strip()
def score(s,n,t):
    require(len(s)==2*n and s.count('+')==s.count('-')==n,'invalid word')
    h=Counter(i-j for i,c in enumerate(s) if c=='+' for j,d in enumerate(s) if d=='-')
    require(sum(h.values())==n*n and h[0]==0,'mass')
    return max(h.values()),sum(max(0,v-t)**2 for v in h.values())
def pathcheck():
    s,*moves=read('N88_P4_to_P2.path').splitlines()
    require(s==read('N88_P4_seed.txt') and score(s,88,34)==(35,4),'root')
    maxp=4;first=None
    for k,line in enumerate(moves,1):
        i,j=map(int,line.split())
        require(0<=i<176 and 0<=j<176 and s[i]=='+' and s[j]=='-','illegal swap')
        a=list(s);a[i],a[j]=a[j],a[i];s=''.join(a)
        e,p=score(s,88,34);maxp=max(maxp,p)
        if p<4 and first is None:first=k
    require(len(moves)==854 and maxp==14 and first==854 and score(s,88,34)==(35,2) and s==read('N88_P2_witness.txt'),'path conclusion')
    print('PATH PASS: 854 transitions; peak P=14; terminal E=35, P=2',flush=True)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--full',action='store_true',help='also replay the 170,307-state N88 P2 component')
    ap.add_argument('--threads',type=int,default=2)
    args=ap.parse_args();require(1<=args.threads<=32,'threads')
    pathcheck()
    cases=[
        ('N88_P4',34,13,'N88_P4_seed.txt','N88_P4_cap13.txt.gz','N88_P4_reaudit.log',1378,4),
        ('N88_P5',34,13,'N88_P5_seed.txt','N88_P5_cap13.txt.gz','N88_initial_reaudit.log',260,5),
        ('N80_P1',31,9,'N80_P1_seed.txt','N80_P1_cap9.txt.gz','N80_reaudit.log',158,1)]
    if args.full:
        cases.append(('N88_P2',34,10,'N88_P2_witness.txt','N88_P2_cap10.txt.gz','N88_final_reaudit.log',170307,2))
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);exe=tmp/'verify_closure'
        subprocess.run([os.environ.get('CXX','g++'),'-std=c++17','-O3','-fopenmp',str(BASE/'verify_closure.cpp'),'-o',str(exe)],check=True)
        for name,t,cap,seed,archive,receipt,count,minimum in cases:
            states=tmp/'states.txt'
            states.write_bytes(gzip.decompress((DATA/archive).read_bytes()))
            out=subprocess.check_output([exe,str(t),str(cap),DATA/seed,states],env=dict(os.environ,OMP_NUM_THREADS=str(args.threads)),text=True)
            require(out==(BASE/'evidence'/receipt).read_text(),'receipt mismatch: '+name)
            require('CLOSURE PASS' in out and f'REACHED={count} ' in out,'closure counts')
            hist=[int(line.split()[0][2:]) for line in out.splitlines() if line.startswith('P=')]
            require(min(hist)==minimum,'component minimum')
            print(name,flush=True);print(out,end='',flush=True)
    print('PASS: exact local graph statements; no global optimality claim.')
if __name__=='__main__':main()
