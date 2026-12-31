
let board;
function particles(){for(let i=0;i<31;i++){let seed=i*178222,x=(seed*1.737+540+14*sin(t*.75+i)+6*t)%540,y=(seed*2.115+960-t*(4+i%7))%960;G(x,y,1,0,1,.23+.18*sin(2*t+i*5));o(0,0,1+i%4*.48,1+i%4*.48,'#fffdda');end()}}
function laundry(x,y,z,live=false){
 G(x,y,z);
 actor('woman',0,-61,1.95,1,live?'still':'worry','work');
 r(-320,195,640,540,5,'@desk',ink,3);r(-320,188,640,29,3,'@scroll',ink,3);
 for(let j=0;j<4;j++)r(-215,164-25*j,135,26,10,[iv,sea,white,'#f69384'][j],ink,3)
 if(live){let fold=E(.02,.89,u);G(50,138,1-.48*fold,7-7*fold,1-.57*fold);shirt(false);end()}else item('shirt',50,138,1.21,7,false);
 if(!live){G(23+41*cos(t*12),146+7*sin(t*12),1,-15);
 r(-35,-13,70,22,6,'@brass',ink,3);o(0,-18,21,12,'@skin',ink,3);end();
 for(let i=0;i<7;i++)o(70+26*sin(i*43+t),140-(t*75+i*42)%65,5+i,5+i,'#fff9ee88','#d3f7fe',2);}
 end()
}
function chat(mode){
 phone(263,369,1.32+.075*u,-3+u*3);
 label('BOSS',0,-141,22);line(-101,-118,100,-118,'#aea19a',1.5);
 G(0,mode==='send'?56-116*E(.04,.61,u):-60,1);
 r(-76,-31,166,65,12,sea);label('Friday LIVE',5,-4,20,white,146);label('8 AM – 4 PM',5,17,15,iv,135);end();
 if(mode==='typing'){
  r(-86,13,101,46,22,'#dadbe0');
  for(let j=0;j<3;j++)o(-63+27*j,38-7*sin(10*t-1.5*j),6,6,ink)
 }
 if(mode==='beg'){
  G(0,15,.85+.15*pop(u*2));r(-103,-28,201,110,14,'#ffe0ce');
  label('Delete it.',-3,13,25,ink,174);label('Please.',-2,52,26,red,170);end()
 }
 end()
}
function liveVideo(){
 if(k===12){
   phone(269,363,1.28+.08*u,-4);
   r(-96,-167,192,74,5,red);label('FRIDAY LIVE',0,-121,24,white,178);
   G(0,0,.45);r(-212,-175,424,341,4,'#b7e7e2');actor('woman',0,-67,1.03,1,'still','work');r(-212,65,424,112,1,'@desk');item('shirt',22,58,.63,4,true);end();
   label('8 AM – 4 PM',0,137,20,ink,180);end();return
 }
 board=0;
 laundry(252+(k-14)*14,361+5*sin(t),1.05+.06*u,true);
 r(35,90,449,544,15,'',white,3);r(47,109,116,43,9,red);
 o(65,130,7,7,sin(t*9)>-.35?white:gold);label('LIVE',112,140,26,white);
 r(286,108,181,46,9,ink);label(['8:00 AM','12:00 PM','4:00 PM'][k-13],377,140,27,iv,168);
 let bar=cl((k-13+u)/3);line(54,608,463,608,iv,6);line(54,608,54+409*bar,608,'#f04437',6);o(54+409*bar,608,9,9,white,red,2)
}
function direct(s){
 const mode=s.show, m=s.mood, prop=s.prop??story.prop,focus=s.focus,side=focus==='woman'?1:-1,partner=side===1?'man':'woman';
 const v=E(.01,.97,u),a=pop(u*1.46),reveal=['shock','fear'].includes(m);
 let hand=s.action;
 board=story.rooms.indexOf(s.room);
 const detail=()=>{board=2+board%2};
 const close=(role,emotion,move='',object='',delta=0,sp=0)=>{
   let facing=role==='woman'?1:-1;
   actor(role,265-facing*(object?47:8)+delta,309+7*sin(t*2),2.32+.15*v,facing,emotion,move,object,sp)
 };
 const two=(who=focus,pose='read',held=prop)=>{
   let left=who==='woman';
   actor('woman',143+6*v,347,1.31,1,left?m:reveal?'shock':'worry',left?pose:'react',left?held:'');
   actor('man',385-6*v,335,1.36,-1,left?reveal?'shock':'doubt':m,left?'react':pose,left?'':held)
 };
 if(mode.startsWith('proof')){detail();let i=+mode.at(-1)-1;

   if(n>=17)evidence(story.clues[i],prop,i);
   else notice(story.clues[i],254,356,1.19+.16*a,i===2);
   return}
 switch(mode){
 case 'hero':close('woman',m,'read',n===14?'phone':n===15?'':'photo');if(k===0&&n===14){G(312,165-12*a,.84+.16*a,-5);r(-111,-44,222,83,20,'#b9243a',ink,4);label('−$120',0,18,56,white,205);end()}break;
 case 'poster':detail();poster(268,359,1.15+.24*a,-5+5*v);break;
 case 'stub':detail();notice(story.clues[0],265,361,1.24+.1*v);break;
 case 'loss':close('woman',v<.65?'worry':'shock','gasp');
   G(265,546,1-.55*E(.71,.99,u),-4,1-.5*E(.71,.99,u),1-E(.78,1,u));r(-127,-46,254,89,14,red,ink,4);label('−$120',0,19,58,white,226);end();break;
 case 'work':laundry(258,366,1+.09*v);break;
 case 'stain':detail();item('shirt',271,368,2.83+.28*v,7);spark(176,310,abs(sin(t*4))*1.75,12);break;
 case 'mate':close('man',m,k===6?'point':'react','',0,n===14&&k===22?talk:0);break;
 case 'both':two('woman','read',n===14?'phone':n===15?'letter':'photo');break;
 case 'wall':poster(365,342,1.05+.05*v,1);actor('woman',121+27*v,398,1.14,1,'curious','point');break;
 case 'scanmark':detail();poster(198-116*v,269-92*v,1.75+v,0);break;
 case 'code':detail();code(263,365,3.59+.25*v);spark(414,207,a*2,12);break;
 case 'scan':poster(307,295,1.23,-2);G(-88+90*a,109-111*a,1);phone(265,437,.95,6);r(-94,-169,188,333,13,'#f2cd82');code(0,0,1.73);line(-83,-81+163*v,83,-81+163*v,sea,6);end();end();break;
 case 'film':case 'shift':liveVideo();break;
 case 'type':close('woman','doubt','read','phone');break;
 case 'send':case 'typing':case 'beg':detail();chat(mode);break;
 case 'credit':detail();notice(story.clues[2],261,361,1.15+.2*a,true);break;
 case 'walk':actor('woman',108+148*v,363,1.37,1,m,'walk');actor('man',331+104*v,363,1.35,1,'still','walk');break;
 case 'rack':case 'portrait':close('woman',m,'react');break;
 case 'case':detail();item('suitcase',257,385,k===15?2.55:2.89+.3*v,5-11*v,k===15&&u>.3);break;
 case 'tape':case 'play':detail();item('cassette',258,371,2.75+.29*v,-6+4*v);if(mode==='play')for(let j=0;j<20;j++)line(84+18*j,560,84+18*j,552-29*(1+sin(t*12+j)),iv,7);break;
 case 'laugh':close('woman','smile','read','cassette');for(let j=0;j<3;j++)label('♪',355+j*42,190+27*sin(t*4+j),55,iv);break;
 case 'pen':two('woman','hand','letter');G(252,452,1,26);r(-6,-53,12,97,3,gold,ink,2);p('M-6 43L0 54L6 43Z',ink);end();break;
 case 'finale':
   if(n===14){actor('woman',139,344,1.34,1,u<.36?'smile':'shock','read','phone');actor('man',393-19*v,337,1.40,-1,u<.65?'doubt':'grin','point','',talk)}
   else two(focus,'reveal',prop);break;
 default:throw Error('Unsupported storyboard shot '+mode);
 }
}
// Stage dialogue on a fixed axis. Actor, lens and far wall move independently.
function performance(s){
 const m=s.mood,mode=s.show,a=s.action;
 const isRosa=n===16,hero=s.focus,who=hero==='woman'?1:-1;
 const turn=mode==='reaction',move=mode==='walk'?'walk':a;
 // An explicit owner is independent of focus. A handoff starts with the
 // giver, while the following reaction names the new owner. Never infer
 // custody from the direction the camera happens to face.
 const staged=s.owner!==undefined;
 const owner=s.owner==='woman'?1:s.owner==='man'?-1:0;
 const insert=mode==='insert'||(!staged&&turn&&['inspect','read','reveal','open'].includes(move)&&k%4!==3);
 const isPair=mode==='both'||mode==='finale'||mode==='walk'||(staged&&owner!==0&&owner!==who)||
              !turn&&['point','hand','walk'].includes(move)&&!isRosa;
 const walk=move==='walk'&&isPair;
 const transfer=move==='hand'&&!turn&&isPair&&(!staged||owner!==0);
 const lead=!staged&&turn&&!insert&&!isPair?-who:who;
 const keeper=staged?owner:lead;
 const object=s.prop??story.prop;
 const v=ramp((u-.045)/.87),f=E(0,1,u);
 const travel=walk?154*(.06*u+.94*f):0;
 const x=side=>264-side*118+(walk?travel-77:0);
 const y=side=>side===1?332:325;
 let pose=isRosa?(mode==='mate'?'react':mode==='portrait'?'point':mode==='finale'?'reveal':'read'):turn&&!isPair?'react':move;
 const received=turn&&move==='hand';
 if(received)pose='inspect';
 const carries=staged?keeper!==0:
   (!turn||insert||isPair||received)&&!['portrait','mate'].includes(mode)&&!['point','walk'].includes(pose);
 const prop=carries?object:'';
 const shocking=['shock','fear','mad'].includes(m);
 const pivot=x(lead)+lead*(prop&&keeper===lead?25:0);
 const tight=focusOn(pivot,y(lead),shocking?2.10:1.86,255-lead*14,313,lead*76,shocking?62:-31);
 const waist=focusOn(x(lead)+lead*24,y(lead),1.32,247,311,-lead*28,27);
 const wide=focusOn(264,385,.98,257,389,0,-40);
 let path;
 if(walk){
   path=focusOn(262+travel-77,390,1.01+.055*f,251+16*f,385,72-143*f,28);
 }else if(mode==='finale'){
   path=between(focusOn(264,385,1.32,257,372,40,35),wide,v);
 }else if(isPair){
   path=between(wide,focusOn(264+lead*22,360,1.14,258,367,lead*57,34),f);
 }else if(k===0){
   // Hook: start with the face and follow the lifted object.
   path=between(tight,waist,E(.04,.78,u));
 }else if(insert){
   path=between(focusOn(265,361,1,260,365,-52,-20),focusOn(265,361,1.38,254,357,63,46),v);
 }else if(turn||shocking){
   path=between(waist,tight,E(.03,shocking?.54:.86,u));
 }else{
   path=between(waist,tight,.12+.72*((k+n)%3===1?1-v:v));
 }
 const cam=camera(path);
 setView(cam);
 if(insert){
   const h=cam.project(265,361);
   cam.blur=1;
   glow(h.x,h.y,271,.35);
   // Reserve the rightmost rail and the bottom caption band in portrait.
   const ix=237+4*(1-v),iy=359-7*v;
   if(object==='phone'||object==='ticket')propInsert(s,object,ix,iy,v);
   else item(object,ix,iy,2.13+.37*v,-6+8*v,move==='open'||move==='reveal');
   if(move==='reveal')spark(ix+98,iy-107,1.6*sin(PI*f),31+50*f);
   return cam
 }
 const palms={};
 for(const side of (isPair?[-lead,lead]:[lead])){
   const on=side===lead, role=side===1?'woman':'man';
   let act=walk?'walk':on?pose:'react';
   let emotion=on?m:shocking?'worry':mode==='finale'?'smile':'doubt';
   if(isRosa&&mode==='finale'&&side===-1)act='react';
   if(isRosa&&k===20&&side===-1)act='react';
   const pos=cam.project(x(side),y(side),on?0:.052);
   const sc=pos.z*(side>0?1.29:1.33);
   if(isRosa&&k===0&&u>.1&&u<.98){
     G(365,158-12*v,.87+.13*pop((u-.1)*3),-5,1,E(.1,.23,u)*(1-E(.75,.98,u)));
     r(-80,-35,160,70,18,'#126653',ink,3);label('$500',0,15,46,white,135);end()
   }
   const held=side===keeper&&!transfer&&(staged||mode!=='walk')?prop:'';
   if(transfer)act='hand';
   else if(staged&&!walk){
     if(held){
       if(!on||turn||act==='point'||act==='react')act='inspect';
     }else if(['read','hide','inspect','open','reveal','hand'].includes(act))act='react';
   }
   palms[side]=actor(role,pos.x,pos.y,sc,walk?1:side,emotion,act,held,
     (isRosa&&k===17)||(on&&s.speaker)?talk:0,travel/(side>0?1.29:1.33));
 }
 if(transfer){
    // Both actors reach the meeting point before ownership changes.
    const hand=between(palms[keeper],palms[-keeper],E(.52,.77,u));
    item(prop,hand.x,hand.y-9*hand.z,hand.z*(prop==='suitcase'?.53:.45),keeper*(8-14*v))
 }
 if(!isPair&&turn&&!received&&['react','point','hide','walk'].includes(move)){
    let listening=lead===1?'man':'woman';
    shoulder(listening,lead,haircolor(listening),costume(listening),.77+.23*v,-lead*14*f)
 }
 return cam
}

// A real push through the edge of Rosa's print into the reflection in the glass.
function reflection(s){
 const v=ramp(u),q=s.show;
 const view=(x,y,z)=>focusOn(x,y,z,258,354,0,0);
 let a=view(0,0,2.74),b=view(0,0,3.04);
 if(k===4||k===5){a=view(0,0,2.83);b=view(k===4?-25:25,0,3.65)}
 if(k===6||k===7){a=view(23,0,3.6);b=view(49,-5,5.2)}
 if(k===9){a=view(31,-4,3.7);b=view(48,-11,5.28)}
 if(k>=12&&k<=16){
   const marks=[[0,0,2.8],[39,-1,4.55],[44,-6,5.65],[47,-8,7.4],[48,-13,9.1],[48,-13,11.7]];
   a=view(...marks[k-12]);b=view(...marks[k-11])
 }
 if(k===22){a=view(31,0,4);b=view(0,0,2.72)}
 const path=between(a,b,k>=12&&k<=16?u:v),cam=camera(focusOn(253+(path.x-20)*2,368,1.4+path.size*.15,255,365,48-86*(k>=12&&k<=16?(k-12+u)/5:v)));
 cam.blur=1;
 setView(cam);
 const z=path.size;
 G(258,354,z,k>=12&&k<=16?0:-3+4*v);
 G(-path.x,-path.y);
 r(-85,-59,170,129,2,white,ink,1.35);
 r(-79,-53,158,107,1,'#85d9ed');
 o(-53,-26,14,14,'#fff2b4');
 p('M-79 2L-60 -9L-42 -2L-26 -13L6 0L78 -16V45H-79Z','#5a98a1','');
 r(-79,1,158,53,0,'#128598');
 for(let j=0;j<13;j++){
  let xx=-74+(j*31)%127;
  line(xx,6+j*3.6,xx+10+j%9,6+j*3.6,'#aceddf',.96)
 }
 G(-29,4,.64);boat(false);end();
 // The reflection lives in the rightmost strip of the print.
 r(18,-53,60,105,2,'#21384d',ink,1.2);
 r(21,-49,54,95,3,'#609cb4');
 r(23,-47,50,91,2,'#b9e1e9');
 r(23,3,50,40,0,'#4d97ae');
 p('M23 0H73L65 14H30Z','#d9443a',ink,.72);
 line(30,6,66,6,iv,2);
 for(let j=0;j<4;j++)line(25+j*6,19+j*6,43+j*6,19+j*6,'#f2fcff',.8);
 G(48,-16,.126);
 r(-38,48,76,78,12,'@royal',ink,6);
 p('M-31 62L-4 104L28 60L8 51Z','#f7bd45',ink,3);
 G(32,66,1,k>=9?sin(t*9)*18:-7);
 line(0,0,40,-32,ink,9);line(40,-32,44,-88,ink,9);o(44,-92,8,8,iv,ink,4);
 end();face('boss','smile',0,1,0,0,false,0);end();
 p('M23 12L50 -47H59L23 29Z M26 43L69 -47H73V-34L36 43Z',k>=9?'#ffffff42':'#fff8eab0','');
 if(k<=9){
   G(0,0,1,0,1,k===9?1-E(.05,.45,u):.94);
   r(23,-47,50,90,1,'#dceff8b0');
   p('M23 5L48 -47H73V-41L31 43H23Z','#f5fffddd','');
   end()
 }
 if(k>=9){
  const e=k===9?E(.32,.93,u):k===16?1-E(.55,.98,u):k===14?E(0,.55,u):k===15?1:0;
  if(e>0){
   G(48,-14,1,0,1,e);
   o(0,0,13,13,'','#fffaeb',1.4);o(0,0,13,13,'','#dc3034',.78);end()
  }
 }
 label('R. DIAZ',-54,64,8,ink,46);
 const mask=k===4?v:k===5?1:k===6?1-v:k===22?1-v:0;
 if(mask>0)for(let side of [-1,1]){
   let w=60*mask,xx=side>0?79-w:-79;
   r(xx,-53,w,120,0,'#13162ee8');line(79*side-side*w,-53,79*side-side*w,67,iv,1.25)
 }
 end();end();
 return cam
}
function shoot(s){
 board=story.rooms.indexOf(s.room);
 const mode=s.show;
 if(n===16&&['boat','wave','zoom','crop','edge'].includes(mode))return reflection(s);
 if(n>=16&&!mode.startsWith('proof'))return performance(s);
 const proof=mode.startsWith('proof');
 const cam=camera(between(focusOn(255,362,.97,252,362,-45,0),
   focusOn(255,355,proof?1.14:1.03,258,356,42,18),E(.02,.93,u)));
 setView(cam);
 const pin=cam.project(0,0);
 // Keep written clues steady while the camera moves behind them.
 if(n>=17&&proof)direct(s);
 else{G(pin.x,pin.y,pin.z);direct(s);end()}
 if(board>=2){cam.blur=1;board-=2}
 return cam
}

function frame(num,id=num){
 t=num/30;k=Math.max(0,shots.findLastIndex(s=>s.start<=t+.02));let s=shots[k],d=t-s.start;
 u=cl((d+.02)/((shots[k+1]?.start||story.frames/30)-s.start));talk=levels[num]||0;
 out='';const cam=shoot(s);particles();r(0,0,540,960,0,'@vignette');
 if(n<16&&[8,10,12,19].includes(k)&&d<.12){G(0,0,1,0,1,.34*(1-cl((d+.02)/.14)));r(0,0,540,960,0,'#fff9cf');end()}
 const [start,words,size]=s.caps.findLast(c=>c[0]<=d+.02)||s.caps[0];
 if(d<s.length+.28){
  // Keep the caption to the left of the action rail, above the Shorts title.
  let sc=.935+.025*E(0,.1,d-start+.02);G(237,677,sc);
  txt(words,0,4,size,'#1b0f17','#1b0f17',9,font,900);txt(words,0,0,size,'#110c10','#110c10',8,font,900);
  txt(words,0,0,size,'#ffffff','',0,font,900);end()
 }
 emitFrame(id,board,board+2,cam)
}
if(process.argv[2]==='stills'){
 for(let [i,s] of shots.entries())frame(Math.floor((s.start+s.length*Number(process.argv[3]||.56))*30),'f'+String(i).padStart(2,'0'))
}else for(let i=+process.argv[2];i<+process.argv[3];i++)frame(i)

