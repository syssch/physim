import sys, glob, os
from PIL import Image, ImageDraw
files = sorted(glob.glob('/tmp/shots/*.mobile.png'))
if len(sys.argv) > 2: files = [f for f in files if any(k in f for k in sys.argv[2:])]
W = 260; MAXH = 1100; per = 7
for n in range(0, len(files), per):
    ims = []
    for f in files[n:n+per]:
        im = Image.open(f); im = im.resize((W, int(im.height * W / im.width)))
        ims.append((os.path.basename(f).split('__')[-1].replace('.mobile.png',''), im.crop((0,0,W,min(im.height,MAXH)))))
    sheet = Image.new('RGB', (W*len(ims)+10*(len(ims)-1), MAXH+20), 'white')
    d = ImageDraw.Draw(sheet)
    for i,(name,im) in enumerate(ims):
        sheet.paste(im, (i*(W+10), 20)); d.text((i*(W+10)+2, 4), name[:40], fill='black')
    sheet.save(f'{sys.argv[1]}_{n//per}.png')
    print(f'{sys.argv[1]}_{n//per}.png')
