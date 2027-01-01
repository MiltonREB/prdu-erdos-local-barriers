#!/usr/bin/env python3
from pathlib import Path
import argparse, gzip, hashlib
from generate import CASES, word

p=argparse.ArgumentParser()
p.add_argument('--data',type=Path,required=True)
p.add_argument('--case',choices=['N80P1','N88P2'],required=True)
p.add_argument('--parts',type=int,required=True)
p.add_argument('--out',type=Path,default=Path('.'))
p.add_argument('--pilot',type=int,default=0,help='generate a separate prefix-only proof of closure rows against the full set')
a=p.parse_args()
assert 1<=a.parts<=64
n,t,c,p,count,seedname,listname=CASES[a.case]
root=word((a.data/seedname).read_text().strip(),n)
raw=gzip.decompress((a.data/listname).read_bytes())
words=[word(w,n) for w in raw.decode('ascii').splitlines()]
assert len(words)==count and len(set(words))==count and root in words
assert 0<=a.pilot<=count
N=a.parts
chunks=[words[(k*count)//N:((k+1)*count)//N] for k in range(N)]
assert sum(map(len,chunks))==count and all(chunks)
L=2*n
out=a.out;out.mkdir(exist_ok=True,parents=True)
header='import ShardedCore\nset_option maxHeartbeats 0\nset_option maxRecDepth 100000\nnamespace LocalBarrier\n'
# Decimal strings avoid elaborating hundreds of thousands of numeral ASTs.
lines=[header,f'-- SHA256 decompressed source {hashlib.sha256(raw).hexdigest()}',
       'def decodeWords (s : String) : List Word := (s.splitOn " ").filterMap String.toNat?',
       f'def largeRoot : Word := {root}']
for k,rows in enumerate(chunks):
    # smaller literal chunks keep elaboration memory bounded
    names=[]
    for j in range(0,len(rows),512):
        name=f'part{k:02}chunk{j//512:03}'
        names.append(name)
        lines += [f'def {name} : List Word := decodeWords "'+' '.join(map(str,rows[j:j+512]))+'"']
    lines += [f'def part{k:02} : List Word := List.flatten ['+', '.join(names)+']']
lines += ['def parts : List (List Word) := ['+', '.join(f'part{k:02}' for k in range(N))+']',
          'def allWords : List Word := parts.flatten',
          f'theorem full_count : allWords.length = {count} := by native_decide',
          f'theorem large_root_metrics : balanced {L} largeRoot ∧ penalty {L} {t} largeRoot = {p} := by native_decide',
          'theorem large_root_member : largeRoot ∈ allWords := by native_decide',
          f'#eval "DATA {a.case} {count} WORDS: PASS"','end LocalBarrier','']
(out/'LargeData.lean').write_text('\n'.join(lines))
for k,rows in enumerate(chunks):
    name=f'Shard{k:02}'
    (out/(name+'.lean')).write_text(f'''import LargeData
set_option maxHeartbeats 0
set_option maxRecDepth 100000
namespace LocalBarrier
theorem shard{k:02}_count : part{k:02}.length = {len(rows)} := by native_decide
theorem shard{k:02}_checked : rowsOK {L} {t} {c} {p} allWords part{k:02} = true := by native_decide
theorem shard{k:02}_valid : RowsValid {L} {t} {c} {p} allWords part{k:02} := rows_sound shard{k:02}_checked
#print axioms shard{k:02}_valid
#eval "SHARD {k:02}/{N:02} ROWS={len(rows)}: PASS"
end LocalBarrier
''')
parts=['import '+f'Shard{k:02}' for k in range(N)]
parts += ['set_option maxHeartbeats 0','set_option maxRecDepth 100000','namespace LocalBarrier',
    f'theorem all_parts_valid : ∀ rows ∈ parts, RowsValid {L} {t} {c} {p} allWords rows := by',
    '  intro rows hmem',
    '  simp only [parts, List.mem_cons, List.not_mem_nil, or_false] at hmem',
    '  rcases hmem with '+' | '.join('rfl' for _ in range(N)),
]
parts += [f'  · exact shard{k:02}_valid' for k in range(N)]
parts += [f'theorem full_closed : Closed {L} {t} {c} (penalty {L} {t} largeRoot) allWords := by',
          '  rw [large_root_metrics.2]',
          '  exact closed_of_shards all_parts_valid',
          f'theorem full_lower_barrier : ¬ ImprovesAt {L} {t} {c} largeRoot := closed_excludes large_root_member full_closed',
          '#print axioms full_lower_barrier',
          f'#eval "ALL SHARDS ASSEMBLED; {a.case} LOWER BARRIER >= {c+1}: PASS"',
          'end LocalBarrier','']
(out/'Aggregate.lean').write_text('\n'.join(parts))
if a.pilot:
    (out/'Pilot.lean').write_text(f'''import LargeData
set_option maxHeartbeats 0
set_option maxRecDepth 100000
namespace LocalBarrier
def pilotRows : List Word := allWords.take {a.pilot}
theorem pilot_count : pilotRows.length = {a.pilot} := by native_decide
theorem pilot_checked : rowsOK {L} {t} {c} {p} allWords pilotRows = true := by native_decide
theorem pilot_valid : RowsValid {L} {t} {c} {p} allWords pilotRows := rows_sound pilot_checked
#print axioms pilot_valid
#eval "PILOT {a.case}: {a.pilot}/{count} ROWS CHECKED; NOT FULL CLOSURE"
end LocalBarrier
''')
# Build exactly the generated module names.
with (out/'lakefile.lean').open('w') as f:
    f.write('import Lake\nopen Lake DSL\npackage «local_barrier» where\n  precompileModules := true\n  moreLeancArgs := #["-O3", "-march=native"]\n')
    f.write('lean_lib BarrierCore\nlean_lib ShardedCore\nlean_lib LargeData\n')
    for k in range(N): f.write(f'lean_lib Shard{k:02}\n')
    f.write('lean_lib Aggregate\n')
    if a.pilot:f.write('lean_lib Pilot\n')
print('GENERATED',a.case,N,'SHARDS:',count,'ROWS')
