from pathlib import Path
import bpy, json, numpy as np
root=Path(__file__).resolve().parents[1]
read=lambda f:json.loads((root/f).read_text(encoding='utf-8'))
products=read('public-data.json')+read('pouches.json')
photo=read('photo-data.json')['products']; tech=read('technical-data.json')['products']
names=sorted({photo.get(p['sku'],{}).get('geometry') or tech[p['sku']].get('geometry') or p['model'] for p in products})
out=root/'assets'/'previews';out.mkdir(exist_ok=True)
scene=bpy.context.scene;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=94
scene.view_settings.view_transform='Standard'
N=640
Y,X=np.mgrid[0:N,0:N].astype(np.float32)
for i,name in enumerate(names):
 source=bpy.data.images.load(str(root/'assets'/'renders'/(name+'.png')),check_existing=False)
 w,h=source.size
 arr=np.asarray(source.pixels[:],dtype=np.float32).reshape(h,w,4)
 ys,xs=np.where(arr[:,:,3]>.035)
 if not len(xs):raise ValueError(name)
 crop=arr[max(0,ys.min()-4):min(h,ys.max()+5),max(0,xs.min()-4):min(w,xs.max()+5)].copy()
 ch,cw=crop.shape[:2];scale=492/max(ch,cw);nw,nh=max(1,round(cw*scale)),max(1,round(ch*scale))
 temp=bpy.data.images.new('crop',width=cw,height=ch,alpha=True,float_buffer=True);temp.pixels.foreach_set(crop.flatten());temp.scale(nw,nh)
 a=np.asarray(temp.pixels[:],dtype=np.float32).reshape(nh,nw,4)
 base=np.ones((N,N,4),np.float32); x=(N-nw)//2;y=(N-nh)//2+8
 shadow=.09*np.exp(-(((X-N/2)/max(21,nw*.32))**2+((Y-(y-5))/11)**2))
 base[:,:,:3]-=shadow[:,:,None]
 region=base[y:y+nh,x:x+nw];alpha=np.clip(a[:,:,3:4],0,1)
 region[:,:,:3]=np.clip(a[:,:,:3],0,1)*alpha+region[:,:,:3]*(1-alpha)
 img=bpy.data.images.new('preview',width=N,height=N,alpha=False,float_buffer=True);img.pixels.foreach_set(base.flatten());img.save_render(str(out/(name+'.jpg')),scene=scene)
 for im in (source,temp,img):bpy.data.images.remove(im)
 print('PREVIEW',i+1,len(names),name,flush=True)
assert len(names)==138
