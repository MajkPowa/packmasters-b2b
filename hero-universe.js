import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const host=document.querySelector('.hero-universe'), hero=host?.closest('.hero');
const reduced=matchMedia('(prefers-reduced-motion: reduce)'),desktop=matchMedia('(min-width:1024px)');
let started=false, visible=false, scene, renderer, camera, group, clock=0, raf=0, last=0, observer;
let objects=[],pointer={x:0,y:0},pointerSmooth={x:0,y:0},disposed=false;
const entries=[
 ['photo-03-belinda-500-white-sp28-410',[-.10,.15,.9],3.5,-.27,.20,.0],
 ['photo-25-oberon-5000-white-ber38',[2.0,1.95,-.3],2.6,.20,-.3,1.2],
 ['flex-dp-xl',[-2.15,1.75,-.25],2.45,-.22,.15,2.0],
 ['photo-00-styx-10000-clear-ber48',[-1.55,-2.02,-.25],2.15,.27,-.4,3.4],
 ['photo-21-triton-750-white-atyp-bez-zoubku',[2.25,-1.58,.40],1.85,-.24,.35,4.7],
 ['flex-bag-gusset-xl',[.45,-2.6,-.7],1.65,.14,-.18,5.8]
];
function stop(){if(raf)cancelAnimationFrame(raf);raf=0;last=0}
function shouldRun(){return started&&renderer&&visible&&!document.hidden&&!reduced.matches&&desktop.matches&&!hero.classList.contains('motion-paused')&&!disposed}
function frame(t){raf=0;if(!shouldRun())return;if(last&&t-last<32){raf=requestAnimationFrame(frame);return;}const dt=last?Math.min(.05,(t-last)/1000):0;last=t;clock+=dt;
 pointerSmooth.x+=(pointer.x-pointerSmooth.x)*.045;pointerSmooth.y+=(pointer.y-pointerSmooth.y)*.045;
 group.rotation.y=pointerSmooth.x*.12;group.rotation.x=-pointerSmooth.y*.09;
 for(const o of objects){const phase=o.phase+clock*.45;const [x,y,z]=o.position;
 o.pivot.position.set(x+Math.cos(phase)*.16,y+Math.sin(phase)*.19,z+Math.sin(phase*.7)*.14);
 o.pivot.rotation.set(Math.sin(phase*.7)*.12,o.yaw+Math.sin(phase*.8)*.27,o.tilt+Math.sin(phase*.52)*.09)}
 renderer.render(scene,camera);raf=requestAnimationFrame(frame)}
function resume(){if(!raf&&shouldRun())raf=requestAnimationFrame(frame);else if(!shouldRun())stop()}
function resize(){if(!renderer)return;const box=host.getBoundingClientRect();if(box.width<2||box.height<2)return;
 const a=box.width/box.height,hh=Math.max(7.7,7.4/a)/2;camera.left=-hh*a;camera.right=hh*a;camera.top=hh;camera.bottom=-hh;camera.updateProjectionMatrix();renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));renderer.setSize(box.width,box.height,false);renderer.render(scene,camera)}
function fallback(){stop();host?.classList.remove('is-live');if(renderer){renderer.dispose();renderer.domElement.remove();renderer=null;}disposed=true}
async function begin(){if(started||disposed||!desktop.matches||reduced.matches||!visible)return;started=true;
 try{scene=new THREE.Scene();camera=new THREE.OrthographicCamera(-4,4,4,-4,.1,50);camera.position.set(0,0,15);camera.lookAt(0,0,0);
 renderer=new THREE.WebGLRenderer({alpha:true,antialias:true,powerPreference:'low-power'});renderer.setClearColor(0,0);renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=0.86;
 host.querySelector('.universe-canvas').append(renderer.domElement);renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();fallback()},{once:true});
 const pmrem=new THREE.PMREMGenerator(renderer), room=new RoomEnvironment();scene.environment=pmrem.fromScene(room,.04).texture;room.dispose();pmrem.dispose();
 group=new THREE.Group();scene.add(group);
 scene.add(new THREE.HemisphereLight(0xd5ffe9,0x263d34,1.3));
 const key=new THREE.DirectionalLight(0xffffff,1.8);key.position.set(-4,6,7);scene.add(key);
 const rim=new THREE.DirectionalLight(0x87ffc3,1.6);rim.position.set(6,2,-3);scene.add(rim);
 const fill=new THREE.DirectionalLight(0xccddff,.75);fill.position.set(-3,-3,-1);scene.add(fill);
 const loader=new GLTFLoader();
 await Promise.all(entries.map(async ([name,position,height,tilt,yaw,phase])=>{
  const gltf=await loader.loadAsync('assets/models/'+name+'.glb');const model=gltf.scene;const box=new THREE.Box3().setFromObject(model),size=box.getSize(new THREE.Vector3()),center=box.getCenter(new THREE.Vector3());const scale=height/Math.max(size.x,size.y,size.z);
  model.position.sub(center);const sized=new THREE.Group();sized.add(model);sized.scale.setScalar(scale);
  const pivot=new THREE.Group();pivot.add(sized);pivot.position.set(...position);pivot.rotation.set(.03,yaw,tilt);group.add(pivot);objects.push({pivot,position,tilt,yaw,phase});
 }));
 if(disposed)return;resize();host.classList.add('is-live');host.dataset.models=String(objects.length);new ResizeObserver(resize).observe(host);resume()
 }catch(e){fallback()}}
if(host&&hero){observer=new IntersectionObserver(es=>{visible=es[0].isIntersecting;if(visible)begin();resume()},{threshold:.12});observer.observe(hero);
 hero.addEventListener('pointermove',e=>{const r=hero.getBoundingClientRect();pointer.x=(e.clientX-r.left)/r.width*2-1;pointer.y=(e.clientY-r.top)/r.height*2-1},{passive:true});hero.addEventListener('pointerleave',()=>{pointer.x=pointer.y=0},{passive:true});
 new MutationObserver(resume).observe(hero,{attributes:true,attributeFilter:['class']});
 document.addEventListener('visibilitychange',resume);desktop.addEventListener('change',()=>{if(desktop.matches)begin();host.classList.toggle('is-live',desktop.matches&&objects.length===entries.length&&!reduced.matches);resize();resume()});reduced.addEventListener('change',()=>{if(!reduced.matches)begin();host.classList.toggle('is-live',!reduced.matches&&desktop.matches&&objects.length===entries.length);resume()});
}