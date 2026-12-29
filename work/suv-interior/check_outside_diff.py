import sys
from pathlib import Path
from PIL import Image,ImageChops
D=Path(__file__).resolve().parent/'outside_check'
for n in('side','top','q'):
    a,b=[Image.open(D/f'{t}_{n}.png').convert('RGBA') for t in sys.argv[1:3]]
    d=ImageChops.difference(a,b).convert('RGB').convert('L');m=d.point(lambda v:255*(v>25))
    print(n,'changed pixels',sum(d.histogram()[26:]),m.getbbox())
    o=b.convert('RGB').point(lambda v:v//2);o.paste((255,40,40),mask=m);o.save(D/f'diff_{n}.png')
