#!/usr/bin/env python3
"""Fault-injection controls for the public path and component checkers."""
import gzip
import importlib.util
import os
from pathlib import Path
import resource
import subprocess
import tempfile

BASE=Path(__file__).resolve().parent
DATA=BASE/'data'

def require(condition, message):
    if not condition:
        raise RuntimeError(message)

def run():
    resource.setrlimit(resource.RLIMIT_CORE,(0,0))
    with tempfile.TemporaryDirectory() as work:
        tmp=Path(work)
        exe=tmp/'verify_closure'
        subprocess.run([os.environ.get('CXX','g++'),'-std=c++17','-O3','-fopenmp',str(BASE/'verify_closure.cpp'),'-o',str(exe)],check=True)
        src=DATA/'N80_P1_seed.txt'
        root=src.read_text().strip()
        lines=gzip.decompress((DATA/'N80_P1_cap9.txt.gz').read_bytes()).decode().splitlines()
        require(len(lines)==158 and root in lines,'unexpected control fixture')
        states=tmp/'states.txt'
        cmd=[str(exe),'31','9',str(src),str(states)]
        env=dict(os.environ,OMP_NUM_THREADS='2')
        def invoke(rows):
            states.write_text('\n'.join(rows)+'\n')
            return subprocess.run(cmd,env=env,capture_output=True,text=True)
        good=invoke(lines)
        require(good.returncode==0 and 'CLOSURE PASS' in good.stdout,'positive control failed')
        index=next(i for i,s in enumerate(lines) if s!=root)
        omitted=lines[:index]+lines[index+1:]
        malformed=lines.copy()
        malformed[index]='+'*160
        for name,rows in [('MISSING_STATE',omitted),('DUPLICATE_STATE',lines+[lines[index]]),('UNBALANCED_WORD',malformed)]:
            result=invoke(rows)
            require(result.returncode!=0 and 'CLOSURE PASS' not in result.stdout,name+' accepted')
            print(name+': REJECTED')
        # Run the actual path checker against an isolated copy with an illegal first exchange.
        spec=importlib.util.spec_from_file_location('path_verifier',BASE/'verify.py')
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.DATA=tmp
        for name in ['N88_P4_seed.txt','N88_P2_witness.txt']:
            (tmp/name).write_bytes((DATA/name).read_bytes())
        original=(DATA/'N88_P4_to_P2.path').read_text().splitlines()
        fixture=tmp/'N88_P4_to_P2.path'
        fixture.write_text('\n'.join(original)+'\n')
        module.pathcheck()
        original[1]='0 0'
        fixture.write_text('\n'.join(original)+'\n')
        try:
            module.pathcheck()
        except ValueError as exc:
            require(str(exc)=='illegal swap','unexpected path failure')
            print('ILLEGAL_PATH_SWAP: REJECTED')
        else:
            raise RuntimeError('illegal swap accepted')
    print('NEGATIVE CONTROLS: 4/4 PASS')

if __name__=='__main__':
    run()
