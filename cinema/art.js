const {sin,cos,PI,abs,min,max,sqrt,pow}=Math,cl=x=>min(1,max(0,x)),ler=(a,b,k)=>a+(b-a)*k,
ease=x=>cl(x)**2*(3-2*cl(x)),E=(a,b,u)=>ease((u-a)/(b-a)),pop=x=>1-Math.cos(cl(x)*PI*2.42)*Math.exp(-6*cl(x)),osc=(a,f=1)=>a*sin(t*f);
let t=0,k=0,u=0,out='',talk=0;
let ink='#211b2c',iv='#fff6df',gold='#f2b33e',red='#a12939',wine='#661737',sea='#127482',white='#fffdf4';
const stop=(colors)=>colors.map((c,j)=>'<stop offset="'+(j/(colors.length-1))+'" stop-color="'+c+'"/>').join('');
let defs='<defs>';
for(let [n,cols] of Object.entries({skin:['#fffefa','#fffdf6','#eee5dc'],royal:['#611539','#b52041','#ed5341','#a31439'],bake:['#0f455d','#127481','#2fa2a5','#164862'],blouse:['#faf3d4','#fffdf3','#d2c6ae'],brass:['#924119','#f5a536','#fff5a0','#ffc846','#ac5b28'],navy:['#192543','#344d85','#557abe'],cup:['#6f301d','#e39243','#fbd087','#b95b29','#793820'],scroll:['#eabf7b','#fff4c9','#fff7d3','#dfaa66'],desk:['#5a2923','#a4532b','#ce7747','#823b21'],light:['#fff7cd','#ffd083','#fab971']})){
 defs+='<linearGradient id="'+n+'" x1="0" x2="'+(n==='skin'?'.55':'1')+'" y1="0" y2="'+(n==='skin'?1:'.24')+'">'+stop(cols)+'</linearGradient>'}
defs+='<radialGradient id="glow"><stop stop-color="#ffed94" stop-opacity=".94"/><stop offset="1" stop-color="#ffae41" stop-opacity="0"/></radialGradient><radialGradient id="vignette" r=".71"><stop offset=".46" stop-color="#2d1123" stop-opacity="0"/><stop offset="1" stop-color="#190921" stop-opacity=".36"/></radialGradient></defs>';
const c=n=>n&&n[0]=='@'?'url(#'+n.slice(1)+')':n||'none';
function pen(fill,stroke,w){return ' fill="'+c(fill)+'" stroke="'+c(stroke)+'" stroke-width="'+w+'"'}
function p(d,f='',s=ink,w=3){out+='<path d="'+d+'"'+pen(f,s,w)+'/>'}
function o(x,y,rx,ry,f='',s='',w=2){out+='<ellipse cx="'+x+'" cy="'+y+'" rx="'+rx+'" ry="'+ry+'"'+pen(f,s,w)+'/>'}
function r(x,y,a,b,d,f,s='',w=2){out+='<rect x="'+x+'" y="'+y+'" width="'+a+'" height="'+b+'" rx="'+d+'"'+pen(f,s,w)+'/>'}
function line(x,y,X,Y,s=ink,w=3){p('M'+x+' '+y+'L'+X+' '+Y,'',s,w)}
function G(x=0,y=0,sc=1,deg=0,sy=sc,alpha=1){out+='<g transform="translate('+x+' '+y+') rotate('+deg+') scale('+sc+' '+sy+')" opacity="'+cl(alpha)+'">'}
function end(){out+='</g>'}
function txt(str,x,y,size,f=ink,st='',w=0,font='Fraunces',weight=700){out+='<text x="'+x+'" y="'+y+'" text-anchor="middle" font-family="'+font+'" font-weight="'+weight+'" font-size="'+size+'"'+pen(f,st,w)+'>'+escapeXML(str)+'</text>'}
function glow(x,y,z,a){G(x,y,z,0,z,a);o(0,0,1,1,'@glow');end()}
function gem(x,y,s,col='#057187'){G(x,y,s);p('M0 -10L7 0 0 10 -7 0Z',col,'#ffe59d',2);o(-1,-3,1.7,2.3,white);end()}
function spark(x,y,z,angle=0){G(x,y,z,angle);p('M0 -12Q1 -2 9 0Q1 1 0 12Q-1 2 -9 0Q-1 -2 0 -12','#fffbc8','');end()}
function face(role,m,side,b,sp,tilt,blink,look){
 const turn=bound(side*.54+angle*.42,-1,1);
 const down=glance+elevation*.44;
 const lift=sin(PI*E(.05,.53,u));
 G(0,0,1,tilt+turn*lift*2);
 o(0,0,61,61,'@skin',ink,3);
 p('M-55 14Q-31 57 12 50Q42 44 58 8Q55 45 20 55Q-34 72 -55 14','#a896a53b','');
 p('M-54 6Q-56 -22 -32 -41','','#fffef9',3.5);
 p('M-44 -11Q13 1 39 -29L53 -17L38 -37L-49 -20Z','#58312920','');
 hairline(role,turn);
 G(14*turn,3+7*down,1-.085*abs(turn),-turn*2);
 const surprise=['shock','fear','gasp'].includes(m),mad=['mad','smug','laugh'].includes(m),happy=['grin','laugh','smug','smile'].includes(m);
 for(let j of [-1,1]){
  let x=j*(surprise?18:16),y=2+down*2;
  G(x,y,1-.11*j*turn);
  if(blink||m==='laugh'||m==='grin'||m==='chew'){p(m==='chew'?'M-8 0Q0 6 8 0':'M-8 2Q-1 -6 8 2','',ink,4.5)}
  else if(surprise){o(0,0,11,13,white,ink,2);o(look*3,1+down*2,4.5,6,ink);o(look*3+1.5,down*2-1.3,1.45,1.6,white)}
  else if(m==='smug'||m==='doubt'){o(look*2,2,4.4,4.5,ink);line(-8,-1,8,-1,ink,4)}
  else if(m==='sad'||m==='worry'){
   o(look*1.5,2,4.6,5.5,ink);o(look*1.5-1,.4,1.4,1.6,white);
   if(m==='sad')p('M-6 6 Q0 9 6 6','','#63abc6',1.6)
  }else{o(look*2,0,4.7,6.3,ink);o(look*2-1,-2.3,1.5,1.8,white)}
  if(role==='woman'){G(j*10,12,1,0,1,.34);o(0,1,8.5,3.6,'#ee8a64');end()} let brow=(mad?-j*20:surprise||m==='worry'||m==='sad'?j*19:m==='doubt'&&j===1?21:j*-3);
  G(0,surprise?-19:(m==='doubt'&&j===1?-20:-12)+sin(b)*1.1-lift*2,1,brow);p('M-9 1Q-2 -4 9 0Q2 2 -9 1Z',ink,ink,role==='boss'?3.3:1.7);end();
  end()
 }
 const king=role==='boss';
 G(0,king?28:22,1);
 if(m==='mad' && sp<.15){p('M-11 0L8 -2Q15 -1 10 5L-8 6Q-12 4 -11 0Z',white,ink,2);line(-1,0,0,5,ink,1.5)}else if(m==='curious'){o(1,2,4.8,5.7,ink)} else if(m==='eat'){o(0,0,21,14,ink);p('M-13 8Q-6 -1 13 7Q2 16 -13 8','#e57772','')}
 else if(m==='chew'){o(0,0,6,3.3,ink);p('M-17 1q-7 4 0 9M17 1q7 4 0 9','',ink,2.5)}
 else if(m==='laugh'||m==='grin'){p('M-17 -2Q0 1 17 -3Q15 16 0 16Q-14 16 -17 -2Z',ink);p('M-15 -2Q0 2 15 -3L12 3Q0 6 -12 3Z',white,'');o(1,11,7,3,'#e57674')}
 else if(sp>.16||surprise){let rx=surprise?6:10;G(0,2,1);o(0,0,rx,2+sp*7+(surprise?3:0),ink);if(sp>.5)o(0,3,rx*.52,1.9,'#ff9074');end()}
 else p(happy?'M-10 0Q-1 10 12 -2':m==='doubt'?'M-8 3L6 -1':m==='still'?'M-7 1Q0 3 7 1':'M-10 4Q0 -4 10 4','',ink,3.6);
 end()
 if(king)p('M0 15Q-8 5 -17 13Q-20 18 -26 15Q-20 27 0 19Q18 28 25 14Q19 18 15 13Q7 7 0 15',ink,ink,1); if(m==='fear'){p('M33 -15Q48 3 42 9Q32 14 32 4Z','#78cddd','#42709d',1.4);o(36,2,1.5,3,white)}
 end();end();
}

const escapeXML=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const story=require('./story.json'), levels=require('./levels.json'), n=story.n, shots=story.shots;
const font='DejaVu Sans';
function label(w,x,y,size,color=ink,len=440){
 const width=[...String(w)].reduce((v,ch)=>v+('I1il. ,.:\'!'.includes(ch)?.4:'MmwW@'.includes(ch)?1.06:/[A-Z]/.test(ch)?.82:.72),0);
 txt(w,x,y,Math.min(size,len/width),color,'',0,font,800)
}
function haircolor(role){
 return role==='woman'?['#522536','#502f29','#36273d','#703932','#342130','#7d3d2d'][n%6]:role==='boss'?'#493040':['#252435','#532c35','#443044','#652d23','#352034','#302b49'][n%6]
}
function hairline(role,turn){
 let woman=role==='woman',h=haircolor(role),variation=n%4;
 if(woman){
  p('M-61 15 Q-78 -50 -27 -66Q20 -86 52 -50Q75 -30 60 20Q48 -5 33 -37Q9 -12 -46 -19Q-53 -1 -61 15Z',h,ink,3);
  p('M-58 -24Q-40 -57 5 -60Q-29 -51 -42 -22Z','#ffd4a82b','');
  p('M-51 -31Q-19 -26 15 -48M6 -26L-11 -25M41 -42L51 -23','','#a45847',2.3);
  if(n%2===0){
   p('M-60 -20Q-46 -78 23 -58Q49 -50 60 -20Q41 -70 -3 -70Q-53 -70 -60 -20Z',n%3?'#f57b60':'#fbbe41',ink,1.9);
   G(-35,-55,1,18);p('M1 0Q-19 -22 -25 -13L-22 2L-24 12Q-12 13 1 0L12 10Q26 23 23 -1Q31 -16 15 -11Z','#ed6043',ink,2.5);o(0,0,6,6,gold,ink,2);end()
  }
  for(let j of [-1,1])o(56*j,21,3.7,4.9,gold,ink,1.8)
 }else{
  p(variation===1?'M-59 3Q-74 -61 -21 -58Q-25 -69 -9 -75Q5 -62 43 -71Q42 -58 35 -58Q72 -54 60 2L43 -30Q-4 -22 -34 -34Z':
    'M-60 3Q-76 -42 -40 -54L-51 -67Q-34 -65 -26 -61Q-8 -80 25 -70L54 -77L48 -61Q72 -56 57 -36Q66 -28 61 2L43 -28Q15 -11 -25 -27L-42 -31Z',h,ink,3);
  p('M-56 -23Q-38 -59 -5 -55Q-30 -49 -41 -22Z','#ffd4a82e','');
  p('M-39 -44Q-4 -57 22 -53M18 -38Q39 -41 47 -50','','#875552',2.8);
  if(variation===3||role==='boss'){
   G(14*turn,7*(glance+elevation*.44),1-.085*abs(turn));
   for(let j of [-1,1]) o(j*20,4,16,15,'',ink,2.6);
   line(-4,2,4,2,ink,2.5);end()
  }
 }
}
function costume(role){
 return role==='boss'?'@royal':role==='woman'?['#c74743','#67499b','@bake','#ac365c','#e68c28','@navy'][n%6]:['@navy','#267585','#e79025','#25776c','#ae3647','#ac5641'][n%6]
}
function actor(role,x,y,sc,side,m,move='',prop='',f=0,travel=0){
 const girl=role==='woman',boss=role==='boss',b=t*3+(girl?.7:1.9),walk=move==='walk';
 const stride=walk?cos(PI*travel/49):0, rise=walk?-abs(stride)*5:0;
 const surprise=['shock','fear'].includes(m);
 const jump=surprise?sin(PI*E(.04,.47,u)):0;
 const reach=E(.08,.61,u)-.1*sin(PI*E(0,.16,u))+.055*sin(PI*E(.51,.8,u));
 const bounce=sin(b)*1.65+rise-jump*5;
 const color=costume(role);
 G(x,y,sc);
 G(0,252,1,0,1,.25);o(6,0,56,9,'#563654');o(16,1,35,4,'#462542');end();
 for(let j of [-1,1])gait(j,travel,1,side,bounce,walk);
 const lean=side*(walk?4:move==='hide'?-6:move==='point'||move==='hand'?4*reach:sin(b)*1.15)-side*jump*3;
 G(0,143+bounce,1,lean);G(0,-143);
 if(girl){
   let h=haircolor(role);
   if(n%2===0){o(-35,-60,29,26,h,ink,3);p('M-32 -56Q-89 -57 -75 33Q-74 48 -91 63Q-61 70 -47 46L-20 -11Z',h,ink,3)}
   else p('M-61 -15Q-77 48 -67 79Q-44 108 7 91Q63 102 73 59L59 -15Z',h,ink,3)
 }
 p('M-38 70Q-28 48 5 48Q35 49 39 70L35 152Q0 161 -34 151Z',color,ink,3);
 p('M-29 65Q-5 85 29 65L14 54L-19 54Z','@blouse',ink,2.3);
 if(boss){p('M0 67L10 79L6 86L11 125L0 137L-12 125L-5 86L-10 79Z','@brass')}
 else if(n===14){
   p('M-20 62L-18 87L18 87L20 62L26 65L24 123L31 161Q0 168 -31 161L-26 123L-26 64Z','@blouse',ink,2);
   p('M-17 126Q0 130 17 126L15 142Q0 150 -16 142Z','#f6d18f','#715348',1.6);
   r(-22,94,44,18,3,girl?'#157986':'#b53837',ink,1.2);label(girl?'NINA':'JOEL',0,107,12,white,38)
 }else{
   p('M-39 58Q3 76 38 56L38 68L1 80L-39 66Z',girl?'#ffd04b':'#fff3d2',ink,2.5);
   line(0,80,0,148,ink,2);r(8,86,18,10,2,'@scroll',ink,1.3);
   if(girl&&n%3){p('M-34 128L-48 183Q0 192 46 183L34 128Z','@navy',ink,2);line(-32,133,32,133,gold,3)}
   for(let j=0;j<3;j++)o(-5,89+15*j,1.8,1.8,gold)
 }
 coatLight();
 const prep=E(.04,.62,u),hold=prop!==''&&move!=='point'&&(move!=='hide'||u<.64);
 const hands=[[-47,144],[48,144]];
 const hi=side>0?1:0,lo=1-hi;
 hands[hi]=[side*(48+stride*32),139+8*stride];
 if(hold)hands[hi]=[side*(48+7*reach),116-29*reach+osc(1.6,4)];
 if(move==='hand'||move==='reveal')hands[hi]=[side*(54+42*prep),110-51*prep];
 if(move==='point')hands[hi]=[side*(66+36*prep),87-54*reach];
 if(move==='hide')hands[hi]=[side*(58-48*reach),77+60*reach];
 if(move==='react')hands[hi]=[side*(47-28*reach),144-51*reach];
 if(move==='inspect')hands[hi]=[side*(55+12*reach),116-44*reach];
 if(move==='gasp')hands[lo]=[-side*(52-30*prep),93-55*reach];
 if(move==='open'||move==='read')hands[lo]=[side*(5+16*prep),101-9*prep];
 if(move==='work'){hands[lo]=[-side*40,114];hands[hi]=[side*(6+20*cos(t*12)),102+4*sin(12*t)]}
 if(walk&&!hold)hands[lo]=[-side*47+stride*36,140-max(0,stride)*30];
 function arm(idx){
    let j=idx?1:-1,[ax,ay]=hands[idx];
    reachArm(j*34,72,ax,ay,j)
 }
 arm(lo);
 const blink=((t+(girl?.34:boss?1.26:2.29))%3.17)<.092;
 const tilt=side*(2*sin(b)+ (move==='read'?7:move==='react'?-6:0)+(m==='shock'?-7*(1-prep):0));
 const prev=glance;
 glance=hold?.82*E(0,.3,u)*(1-E(.72,1,u)):0;
 face(role,m,side,b,f,tilt,blink,side*(1-.76*glance));
 glance=prev;
 arm(hi);
 if(surprise)beatMark(-side*66,-13,-side,(u-.05)*2.4,.92);
 if(hold){let [ax,ay]=hands[hi];item(prop,ax,ay-9,prop==='suitcase'?.53:.45,side*6+2*sin(t*4),move==='open'&&u>.45);o(ax-side*11,ay,5,5,'@skin',ink,2)}
 if(move==='point'){let [xx,yy]=hands[hi];line(xx,yy,xx+side*9,yy-5,ink,5)}
 end();end();end()
 // Project the leading palm through the very same torso pivot used above.
 const [hx,hy]=hands[hi],theta=lean*PI/180;
 return {x:x+sc*(hx*cos(theta)-(hy-143)*sin(theta)),
         y:y+sc*(143+bounce+hx*sin(theta)+(hy-143)*cos(theta)),z:sc}
}
