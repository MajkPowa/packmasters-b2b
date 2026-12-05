from pathlib import Path
import math, subprocess, shutil, json
from PIL import Image, ImageChops, ImageDraw
root=Path(__file__).resolve().parents[1]; out=root/'assets'/'motion'; ai=root/'assets'/'previews'/'ai'
w,h,fps,duration=720,480,24,4
ff=shutil.which('ffmpeg'); assert ff
spec={
 'bottles':'AI-belinda.png',
 'canisters':'AI-oberon.png',
 'jars':'AI-triton.png',
 'doypacks':'PM-DP-XL-AI.webp',
 'spouts':'PM-DP-SP-L-AI.webp',
 'bags':'PM-BAG-GUSSET-XL-AI.webp',
}
def crop_packshot(source):
    image=Image.open(source).convert('RGB')
    # Only remove exterior studio whitespace, never alter product geometry.
    diff=ImageChops.difference(image,Image.new('RGB',image.size,'white')).convert('L')
    bbox=diff.point(lambda n: 255 if n>29 else 0).getbbox()
    if bbox:
        x0,y0,x1,y1=bbox; pad=int(max(x1-x0,y1-y0)*.14)
        bbox=max(0,x0-pad),max(0,y0-pad),min(image.width,x1+pad),min(image.height,y1+pad)
        image=image.crop(bbox)
    return image
def frame(src,t):
    u=2*math.pi*t/duration
    im=Image.new('RGB',(w,h),'white')
    # One periodic slow push/pull orbit, no distortion of the photo.
    height=int(395+16*math.cos(u)); width=round(src.width*height/src.height)
    if width>w-40: width=w-40;height=round(src.height*width/src.width)
    p=src.resize((width,height),Image.Resampling.LANCZOS)
    im.paste(p,((w-width)//2+round(10*math.sin(u)),(h-height)//2+round(4*math.sin(u))))
    return im
for key,name in spec.items():
    src=crop_packshot(ai/name)
    target=out/f'tile-{key}.mp4'
    proc=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-c:v','libx264','-preset','fast','-crf','24','-pix_fmt','yuv420p','-an','-movflags','+faststart',str(target)],stdin=subprocess.PIPE)
    for i in range(fps*duration):proc.stdin.write(frame(src,i/fps).tobytes())
    proc.stdin.close();assert proc.wait()==0
    frame(src,0).save(out/f'tile-{key}.webp',quality=88)
    print(target.name,target.stat().st_size,flush=True)
manifest=out/'motion-manifest.json'; data=json.loads(manifest.read_text(encoding='utf-8')); data['tiles']={'resolution':[w,h],'fps':fps,'duration':duration,'motion':'continuous slow scale and offset, photographic studio source preserved','source_images':spec}; manifest.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
