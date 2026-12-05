from pathlib import Path
import math, subprocess, json, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets'/'motion'; OUT.mkdir(exist_ok=True)
W,H,FPS=1280,720,24
FF=shutil.which('ffmpeg'); assert FF
# Full-bleed independent optical texture. Fixed deterministic grain and
# periodic movement make the first and last frames join seamlessly.
rng=np.random.default_rng(20261205)
x,y=np.meshgrid(np.linspace(-1,1,W,dtype=np.float32),np.linspace(-1,1,H,dtype=np.float32))
noise=rng.normal(0,1.45,(H,W,1)).astype(np.float32)
def bg(t, mode='hero'):
    a=math.tau*t
    if mode=='hero':
        u=np.exp(-((x-(.50+.22*math.sin(a)))**2/.48+(y-(-.27+.2*math.cos(a)))**2/.48))
        v=np.exp(-((x-(-.1+.35*math.cos(a)))**2/.18+(y-(.88+.09*math.sin(a)))**2/.30))
        w=np.exp(-((x-.8)**2/.30+(y+.7)**2/.8))
        base=np.array([6,13,13],np.float32)+u[...,None]*np.array([18,58,48])+v[...,None]*np.array([5,23,20])+w[...,None]*np.array([3,12,10])
    else:
        u=np.exp(-((x-.40)**2/.70+(y+.05)**2/.55))
        base=np.array([8,12,11],np.float32)+u[...,None]*np.array([13,29,22])
    return Image.fromarray(np.clip(base+noise,0,255).astype(np.uint8),'RGB').convert('RGBA')
def ease(a): a=max(0,min(1,a)); return 1-(1-a)**3
def blend(a): a=max(0,min(1,a)); return a*a*(3-2*a)
def font(size,bold=False):
    path=Path('C:/Windows/Fonts')/('segoeuib.ttf' if bold else 'segoeui.ttf')
    return ImageFont.truetype(str(path),size)
f22=font(22,True); f24=font(24); f36=font(36,True); f95=font(95,True); f134=font(134,True)
WHITE=(240,248,241,255); MINT=(159,241,200,255); MUTED=(153,180,163,255)
def cut(name):
    pic=Image.open(ROOT/'assets'/'renders'/name).convert('RGBA')
    return pic.crop(pic.getbbox())
products={
 'bottle':cut('photo-03-belinda-500-white-sp28-410.png'),
 'styx':cut('photo-00-styx-10000-clear-ber48.png'),
 'can':cut('photo-25-oberon-5000-white-ber38.png'),
 'jar':cut('photo-21-triton-750-white-atyp-bez-zoubku.png'),
 'blackjar':cut('photo-21-triton-750-black-atyp-bez-zoubku.png'),
 'bag':cut('flex-dp-xl.png'),
 'large':cut('flex-bag-gusset-xl.png'),
 'small':cut('flex-dp-xs.png'),
}
def paste_product(frame,name,cx,cy,height,angle=0,alpha=1):
    src=products[name]
    hh=max(1,int(height)); ww=max(1,int(src.width*hh/src.height))
    img=src.resize((ww,hh),Image.Resampling.LANCZOS)
    if angle:img=img.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    if alpha<1:img.putalpha(img.getchannel('A').point(lambda p:round(p*alpha)))
    frame.alpha_composite(img,(int(cx-img.width/2),int(cy-img.height/2)))
scenes=[
 ('01','LAHVE','Pro každý typ plnění.','KUMO / KATALOGOVÁ LINIE',[('styx',920,355,515,-5),('bottle',770,418,330,8)]),
 ('02','KANYSTRY','Pro větší odběry.','KUMO / KATALOGOVÁ LINIE',[('can',895,357,525,-4)]),
 ('03','DÓZY','Přehledné balení.','KUMO / KATALOGOVÁ LINIE',[('blackjar',997,369,460,-7),('jar',794,393,420,8)]),
 ('04','DOYPACKY','Flexibilní formáty na poptávku.','NÁVRHOVÁ LINIE / KONCEPT',[('large',1005,350,510,-7),('bag',826,405,365,6),('small',696,476,220,12)]),
]
D=3.0; total=D*len(scenes)
static=bg(0,'product')
def scene(idx,t):
    num,title,desc,label,items=scenes[idx]
    frame=static.copy()
    d=ImageDraw.Draw(frame)
    # Grid, oversized ordinal, fine hairlines and index dots form the visual
    # language while letting the original product illustrations dominate.
    d.line((54,76,1226,76),fill=(50,68,58,255),width=1)
    d.line((54,644,1226,644),fill=(50,68,58,255),width=1)
    d.text((55,34),'HIGH'+'PACK /  OBALY PRO FIRMY',font=f22,fill=MINT)
    d.text((1100,34),f'{num} / 04',font=f22,fill=MUTED)
    d.text((705,125),num,font=f134,fill=(25,43,34,255))
    for i in range(4):
        d.ellipse((55+i*24,670,63+i*24,678),fill=MINT if i==idx else (65,78,69,255))
    d.text((985,665),'CZ / SK',font=f22,fill=MUTED)
    for j,(key,cx,cy,height,angle) in enumerate(items):
        p=ease((t-.13-j*.09)/.92)
        paste_product(frame,key,cx+95*(1-p),cy+42*(1-p),height*(.87+.13*p)*(1+.015*math.sin(t*1.7)),angle=angle*(.8+.2*p),alpha=p)
    # Reveal text by movement and mask, rather than disappearing titles.
    p=ease(t/.68)
    q=ease((t-.16)/.68)
    if p:
        layer=Image.new('RGBA',(W,H)); draw=ImageDraw.Draw(layer)
        draw.text((55,208+int(25*(1-p))),label,font=f22,fill=MINT[:3]+(int(255*p),))
        draw.text((52,258+int(40*(1-p))),title,font=f95,fill=WHITE[:3]+(int(255*p),))
        layer=Image.alpha_composite(layer,Image.new('RGBA',(W,H)))
        frame=Image.alpha_composite(frame,layer)
    if q:
        draw=ImageDraw.Draw(frame); draw.text((58,390+int(22*(1-q))),desc,font=f36,fill=WHITE[:3]+(int(255*q),))
    return frame
def show(t):
    idx=int(t//D)%len(scenes); u=t%D
    fr=scene(idx,u)
    # Last 0.40s of each chapter deliberately dissolve to the next opening
    # frame. Each repeated product sequence remains motion-continuous.
    if u>D-.40:
        n=(idx+1)%len(scenes); w=blend((u-(D-.40))/.40)
        fr=Image.blend(fr,scene(n,0),w)
    return fr
def encode(name,duration,fn,poster_at):
    target=OUT/(name+'.mp4')
    args=[FF,'-hide_banner','-loglevel','warning','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-preset','fast','-crf','25','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(target)]
    proc=subprocess.Popen(args,stdin=subprocess.PIPE)
    for i in range(round(FPS*duration)):
        proc.stdin.write(fn(i/FPS).convert('RGB').tobytes())
    proc.stdin.close()
    assert proc.wait()==0
    fn(poster_at).convert('RGB').save(OUT/(('hero' if name.startswith('hero') else 'product')+'-poster.webp'),quality=89)
    print(target.name, target.stat().st_size, flush=True)
encode('hero-loop',8,lambda t:bg(t/8),1.5)
encode('product-showreel',total,show,1.4)
manifest={'reference':'https://www.eloqwnt.com/','fidelity':'mixed, original HighPack product visuals; optical background / showcase pacing inspired by visible reference, not a copy','fps':FPS,'resolution':[W,H],'hero_duration':8,'showreel_duration':total,'motion':{'hero':'periodic radial optical mint light, fixed deterministic grain','showreel':'four 3s scenes, eased title reveal .68s, product entrance .92s stagger .09s; 0.40s chapter dissolve'},'scene_titles':[s[1] for s in scenes],'note':'3D illustrative product reconstructions and flexible concepts, not technical drawings. No audio.'}
(OUT/'motion-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
# Save a contact sheet for inspection; no reference assets are included.
sheet=Image.new('RGB',(960,540),(12,12,12))
for i,t in enumerate([.25,1.4,2.8,4.4,7.4,10.4,11.8,0]):
    fr=(bg(t/8) if i==7 else show(t)).convert('RGB').resize((240,135))
    sheet.paste(fr,((i%4)*240,(i//4)*270))
    ImageDraw.Draw(sheet).text(((i%4)*240+8,(i//4)*270+140),f'{t:.2f}s'+(' hero' if i==7 else ''),fill='white',font=f22)
sheet.save(OUT/'motion-contact-sheet.webp',quality=90)
