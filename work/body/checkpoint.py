"""Run in bundled Python, from root. Commit the candidate only after Blender succeeds."""
import sys,os,subprocess,shutil,json
from pathlib import Path
D=Path(__file__).resolve().parent
n,note=sys.argv[1:]
out=D/'compare'/('round'+n)
out.mkdir(exist_ok=True)
assert int(n)>=27 and not (out/'build_snapshot.txt').exists()
b=D.parents[1]/'tools/blender/blender-4.5.18-windows-x64/blender.exe'
subprocess.run([str(b),'--background','--factory-startup','-t','3','--python-exit-code','1','--python',str(D/'candidate.py'),'--',n,'stage'],check=True)
for src,target in [('pending.blend','body.blend'),('pending.csv','topology.csv'),('candidate.py','build_body.py')]:
 os.replace(D/src,D/target)
shutil.copyfile(D/'build_body.py',out/'build_snapshot.txt')
p=D/'report.md'
a,sep,c=p.read_text(encoding='utf-8').partition('\n---\n')
p.write_text(a.rstrip()+f'\n\n[Round {n}](compare/round{n}/build_snapshot.txt) saved both the source and scene. '+note+'\n'+sep+c,encoding='utf-8')
