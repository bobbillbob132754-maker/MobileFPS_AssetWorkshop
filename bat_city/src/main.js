import * as THREE from 'three';
const scene=new THREE.Scene();scene.background=new THREE.Color(0x080f20);scene.fog=new THREE.FogExp2(0x0b1424,.012);
const camera=new THREE.PerspectiveCamera(62,innerWidth/innerHeight,.1,500);
const renderer=new THREE.WebGLRenderer({antialias:true,powerPreference:'high-performance'});renderer.setPixelRatio(Math.min(devicePixelRatio,1.7));renderer.setSize(innerWidth,innerHeight);renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;renderer.outputColorSpace=THREE.SRGBColorSpace;renderer.toneMapping=THREE.ACESFilmicToneMapping;renderer.toneMappingExposure=1.15;document.querySelector('#game').prepend(renderer.domElement);
scene.add(new THREE.HemisphereLight(0x8ca8d4,0x101522,1.15));const moon=new THREE.DirectionalLight(0x8daedc,2.2);moon.position.set(-35,65,25);moon.castShadow=true;moon.shadow.mapSize.set(1024,1024);moon.shadow.camera.left=-65;moon.shadow.camera.right=65;moon.shadow.camera.top=65;moon.shadow.camera.bottom=-65;scene.add(moon);
const mat=(c,r=.7,m=0)=>new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:m});
const asphalt=mat(0x171e2a,.95),dark=mat(0x090d15,.42,.6),armor=mat(0x111722,.28,.72),edge=mat(0x354154,.32,.65),gold=mat(0xc49a4a,.3,.7),glass=new THREE.MeshPhysicalMaterial({color:0x142c3d,metalness:.55,roughness:.12,transparent:true,opacity:.84}),rubber=mat(0x05070a,.94),brick=mat(0x293449,.8),windowMat=new THREE.MeshBasicMaterial({color:0x42647d});
function cube(parent,x,y,z,w,h,d,material,bevel=0){const g=new THREE.BoxGeometry(w,h,d);const o=new THREE.Mesh(g,material);o.position.set(x,y,z);o.castShadow=true;o.receiveShadow=true;parent.add(o);return o}
const ground=cube(scene,0,-.6,0,220,1,220,asphalt);ground.receiveShadow=true;
// road markings
for(let z=-100;z<100;z+=12)cube(scene,0,-.085,z,.22,.025,5,mat(0x657080));
for(let x of [-7,7])cube(scene,x,-.08,0,.18,.03,210,mat(0x9b824c));
// Gotham skyline: varied modular towers with lit windows
let seed=21;const rand=()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296};
for(let i=0;i<90;i++){const side=i%2?1:-1,x=side*(18+rand()*65),z=(rand()-.5)*190,w=5+rand()*10,h=12+rand()*55,d=6+rand()*10;cube(scene,x,h/2-.1,z,w,h,d,brick);cube(scene,x,h+.15,z,w+.5,.3,d+.5,edge);for(let yy=3;yy<h-2;yy+=4)for(let xx=-w/2+1;xx<w/2-0.5;xx+=2.5){if(rand()>.37)cube(scene,x+xx,yy,z+d/2+.02,.75,1.35,.06,rand()>.5?mat(0xe5c77b,.4):windowMat)}} 
// distant gothic spires
for(let i=0;i<12;i++){let x=(i%2?1:-1)*(24+rand()*30),z=-90+i*16;cube(scene,x,35,z,7,70,7,mat(0x182337));const sp=new THREE.Mesh(new THREE.ConeGeometry(4,13,4),edge);sp.position.set(x,76,z);scene.add(sp)}
// street lamps
for(let x of [-10,10])for(let z=-90;z<100;z+=28){cube(scene,x,3,z,.18,6,.18,edge);cube(scene,x,6,z,.9,.16,.45,gold);const l=new THREE.PointLight(0xffd78b,1.4,13);l.position.set(x,5.7,z);scene.add(l)}
// car: original bat-inspired brick-built armored coupe
const car=new THREE.Group();scene.add(car);const body=cube(car,0,1,0,3.5,.72,6.5,armor);cube(car,0,1.48,-.25,2.65,.42,3.5,dark);cube(car,0,1.75,.1,2.45,.22,2.1,glass);cube(car,0,1.55,-2.65,2.8,.35,1.1,armor);cube(car,0,1.65,-3.35,3.9,.16,.35,edge);
for(let s of [-1,1]){cube(car,s*1.62,1.15,.25,.35,.48,4.7,edge);cube(car,s*1.79,1.28,2.2,.08,.2,.7,mat(0x58d7ef,.2));cube(car,s*1.79,1.22,-2.7,.08,.2,.6,mat(0xf02e37,.2));cube(car,s*1.65,1.8,-2.8,.28,.55,.7,armor); // fins
const fin=cube(car,s*1.35,2.05,-2.8,.12,.85,1.1,dark);fin.rotation.z=s*-.22;
cube(car,s*1.77,.92,0,.12,.12,5,gold)}
// bonnet armour ribs and bat emblem
for(let x of [-.85,-.42,0,.42,.85])cube(car,x,1.42,2.15,.09,.08,1.15,edge);
const emblem=cube(car,0,1.52,2.0,.55,.035,.35,gold);
const wheels=[];for(let x of [-1.75,1.75])for(let z of [-2.05,2.05]){const wheel=new THREE.Mesh(new THREE.CylinderGeometry(.62,.62,.42,16),rubber);wheel.rotation.z=Math.PI/2;wheel.position.set(x,.72,z);wheel.castShadow=true;car.add(wheel);wheels.push(wheel);const hub=new THREE.Mesh(new THREE.CylinderGeometry(.27,.27,.44,12),gold);hub.rotation.z=Math.PI/2;hub.position.copy(wheel.position);car.add(hub);for(let k=0;k<8;k++){const spoke=cube(car,x+(x>0?.23:-.23),.72+Math.sin(k*Math.PI/4)*.19,z+Math.cos(k*Math.PI/4)*.19,.07,.07,.07,edge)}}
for(let x of [-1.1,1.1]){const lamp=new THREE.SpotLight(0xb6e7ff,30,48,.32,.5,1.5);lamp.position.set(x,1.35,3);lamp.target.position.set(x,0,22);car.add(lamp,lamp.target);const glow=new THREE.PointLight(0x8bdcff,2,5);glow.position.set(x,1.3,3.1);car.add(glow)}
// reactor glow
const reactor=new THREE.PointLight(0x36d9f0,3,9);reactor.position.set(0,1,-3.5);car.add(reactor);cube(car,0,1.1,-3.55,.65,.16,.22,mat(0x35e6ff,.2,.5));
// stars
const starGeo=new THREE.BufferGeometry(),pts=[];for(let i=0;i<900;i++)pts.push((rand()-.5)*300,35+rand()*90,(rand()-.5)*300);starGeo.setAttribute('position',new THREE.Float32BufferAttribute(pts,3));scene.add(new THREE.Points(starGeo,new THREE.PointsMaterial({color:0xc9d9ff,size:.45})));
car.position.set(0,0,0);let speed=0,steer=0,heading=0;const keys={};addEventListener('keydown',e=>keys[e.key.toLowerCase()]=true);addEventListener('keyup',e=>keys[e.key.toLowerCase()]=false);
function bind(id,key){const el=document.getElementById(id);el.addEventListener('pointerdown',e=>{e.preventDefault();keys[key]=true;el.classList.add('active')});for(const ev of ['pointerup','pointercancel','pointerleave'])el.addEventListener(ev,()=>{keys[key]=false;el.classList.remove('active')})}
bind('left','a');bind('right','d');bind('drive','w');bind('brake','s');bind('boost','shift');
const clock=new THREE.Clock();function animate(){requestAnimationFrame(animate);const dt=Math.min(clock.getDelta(),.04);const forward=keys.w||keys.arrowup,back=keys.s||keys.arrowdown,left=keys.a||keys.arrowleft,right=keys.d||keys.arrowright,boost=keys.shift;speed+=(forward?24:0)*dt;speed-=(back?35:0)*dt;speed*=Math.pow(.985,dt*60);if(boost&&forward)speed+=20*dt;speed=THREE.MathUtils.clamp(speed,-12,boost?55:38);const steerInput=(right?1:0)-(left?1:0);heading-=steerInput*dt*(.9+Math.abs(speed)*.018)*Math.sign(speed||1);car.rotation.y=heading;car.position.x+=Math.sin(heading)*speed*dt;car.position.z+=Math.cos(heading)*speed*dt;wheels.forEach(w=>w.rotation.x+=speed*dt*1.8);const target=new THREE.Vector3(car.position.x-Math.sin(heading)*10,6.2,car.position.z-Math.cos(heading)*10);camera.position.lerp(target,1-Math.exp(-3*dt));camera.lookAt(car.position.x,1.2,car.position.z+Math.cos(heading)*5);document.querySelector('#speed').textContent=String(Math.round(Math.abs(speed)*3.2)).padStart(3,'0');renderer.render(scene,camera)}animate();document.querySelector('#loading').style.display='none';addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight)});