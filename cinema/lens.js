// Camera coordinates are in a 540 x 960 gate. Positive depth goes away from us.
// Translate the lens in depth instead of enlarging a rasterised frame.
const bound=(x,a,b)=>max(a,min(b,x));
const ramp=x=>{x=cl(x);return x*x*x*(10+x*(6*x-15))};
function focusOn(x,y,size,cx=255,cy=334,orbit=0,pitch=0){
 return {x,y,size,cx,cy,orbit,pitch}
}
function between(a,b,v){
 const result={};
 for(const key of Object.keys(a))result[key]=ler(a[key],b[key],v);
 return result
}
function camera(c){
 const near=1/c.size;
 function project(x,y,depth=0){
  const scale=1/max(.16,near+depth);
  return {x:c.cx+(x-c.x+c.orbit*depth)*scale,
          y:c.cy+(y-c.y+c.pitch*depth)*scale,z:scale}
 }
 // A deep set has a longer field of view. Protect the four edges when panning.
 const bg=project(270,480,1.65);
 const z=bound(bg.z*3.10,1.12,1.86);
 const x=bound(bg.x-270,-268*(z-1),268*(z-1));
 const y=bound(bg.y-480,-477*(z-1),477*(z-1));
 return {project,z,x,y,blur: E(1.04,1.92,c.size),angle:bound(c.orbit/125,-1,1),pitch:c.pitch}
}
function emitFrame(id,board,soft,cam){
 const args=[board,cam.z,cam.x,cam.y,soft,cam.blur];
 if(!args.every(Number.isFinite)||!Number.isInteger(board)||!Number.isInteger(soft)
    ||/NaN|undefined|Infinity/.test(out)||cam.blur<0||cam.blur>1
    ||cam.z*270-abs(cam.x)<270||cam.z*480-abs(cam.y)<480)throw Error('Invalid camera at '+id);
 console.log(id+' '+args.join(' ')+' <svg xmlns="http://www.w3.org/2000/svg" width="540" height="960" stroke-linecap="round" stroke-linejoin="round">'+defs+out+'</svg>')
}
let angle=0, elevation=0, glance=0;
function setView(cam){
 angle=cam.angle;elevation=bound(cam.pitch/100,-1,1);glance=0
}
// A foreground listener from behind, never a second copy of the speaker.
function shoulder(role,side,hair,shirt,amount,drift){
 if(amount<.01)return;
 const x=(side>0?540:0)+side*(139-76*amount)+drift;
 G(x,393+75*(1-amount),3.06,side*7,3.06,amount);
 p('M-49 246L-46 122Q-47 61 -20 44L14 44Q51 55 58 122L63 246Z',shirt,ink,3);
 p('M-44 101Q-43 69 -20 59L17 59L32 76Z','#00001828','');
 o(0,0,60,61,'@skin',ink,3);
 p(role==='woman'?'M-54 -13Q-53 -68 3 -70Q62 -69 64 1L69 70Q53 99 -33 90L-65 84Q-52 57 -54 -13Z':
   'M-56 7Q-71 -46 -35 -52L-47 -65L-18 -60Q-5 -75 34 -64L49 -70L47 -56Q72 -38 58 21L38 49Q-4 59 -44 39Z',hair,ink,3);
 p('M-50 -16Q-41 -52 -11 -57','','#ffcc8a4a',3);
 o(0,0,60,61,'#21172d29');
 end()
}
// Two segment ink stroke, joint bend constrained by the hand target.
function reachArm(sx,sy,x,y,bend,w=6){
 let dx=x-sx,dy=y-sy,d=Math.hypot(dx,dy)||1;
 let lift=bend*min(29,sqrt(max(0,46*46-.25*d*d)));
 const ex=(sx+x)/2+lift*dy/d,ey=(sy+y)/2-lift*dx/d;
 p('M'+sx+' '+sy+' Q'+((sx+ex)/2-bend*1.6)+' '+((sy+ey)/2)+' '+ex+' '+ey+' L'+x+' '+y,'',ink,w);
 o(x,y,5.2,5.2,ink);o(x-1.5,y-1.8,1.65,1.15,'#ffffff52')
}
// Distance-driven gait. Pin the support foot, lift the other one on the return.
function gait(j,dx,z,side,rise,walking,seated=false){
 const step=49, phase=((dx*side/(z*step*2)+(j===1?.5:0)+10)%1);
 const swing=phase>=.5?sin(PI*(phase-.5)*2):0;
 const local=phase<.5?step*(.5-2*phase):step*(ramp((phase-.5)*2)-.5);
 const foot=seated?side*37+j*14:j*(walking?7:15)+side*(walking?local:0);
 const fy=248-(walking?swing*19:0);
 const knee=seated?foot-3*side:(foot+j*10)*.5+side*(4+(walking?18*swing:0));
 const ky=seated?174:(fy+143+rise)/2-3;
 p('M'+j*10+' '+(143+rise)+' L'+knee+' '+ky+' L'+foot+' '+fy,'',ink,6.3);
 line(foot-3*side,fy,foot+10*side,fy,ink,7);
 line(foot+2*side,fy+3,foot+10*side,fy+3,'#b07153',1.3)
}
function coatLight(){
 p('M-35 71L-28 134Q5 150 34 119L33 149Q0 157 -33 149Z','#160f2b33','');
 p('M-31 77L-30 117M-31 121L-30 126','','#fff6ca68',2.6);
 p('M32 86L31 111','','#fff7cf3d',1.6)
}
function beatMark(x,y,side,phase,z){
 if(phase<=0||phase>=1)return;
 const v=1-(1-phase)**3;
 G(x,y,z*side,-7,z,sin(PI*phase));
 for(let i=-1;i<=1;i++){
  G(0,0,1,28*i);
  line(7+v*6,0,11+v*(i?14:21),0,ink,4.3);
  line(7+v*6,0,11+v*(i?14:21),0,'#ffe895',2);
  end()
 }
 end()
}
