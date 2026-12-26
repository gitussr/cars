"""Build the master with its studio, then render one camera. Example -- 6 17."""
from pathlib import Path
import sys,runpy
D=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
if len(args)!=2 or not args[0].isdigit() or int(args[0])<1:
 raise ValueError('Supply one round number (positive integer) and one photo ID, e.g. -- 6 17')
stage,view=args
runpy.run_path(str(D/'build_body.py'),run_name='__main__')
runpy.run_path(str(D/'single.py'),run_name='__main__')
runpy.run_path(str(D/'compare.py'))['measure'](stage,[view])
