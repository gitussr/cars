from pathlib import Path
b=Path('build_car23.py'); c=Path('check_match.py')
s=b.read_text(encoding='utf-8-sig'); t=c.read_text(encoding='utf-8-sig')
t=t.replace('np.floor(p/24)','np.floor(np.asarray(p)/24)')
b.write_text(s,encoding='utf8'); c.write_text(t,encoding='utf8')
