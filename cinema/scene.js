
let board,zoom,pan,up;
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
 const mode=s.show, m=s.mood, prop=story.prop,focus=s.focus,side=focus==='woman'?1:-1,partner=side===1?'man':'woman';
 const v=E(.01,.97,u),a=pop(u*1.46),reveal=['shock','fear'].includes(m);
 let hand=s.action;
 board=story.rooms.indexOf(s.room);
 zoom=1.13+.075*(k%3===2?1-v:v);
 pan=19*sin(.72*t);up=-15*cos(.6*t);
 const detail=()=>{board=2+board%2;zoom=1.27+.06*v};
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
   if(prop!=='phone')item(prop,412,209,.95,-7);
   notice(story.clues[i],254,356,1.19+.16*a,i===2);return}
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
 case 'boat':case 'edge':case 'wave':case 'zoom':case 'crop':
   detail();G(261,357,2.81+.24*v,-3+5*v);r(-84,-60,168,132,2,white,ink,1.5);
   boat(['wave','zoom'].includes(mode)||(k>=13&&k<=16)||k===23);
   if(k>=7&&k<=16){
     r(-76,-53,152,107,6,'','#47505d',5);
     p('M-72 24L-10 -50L9 -50L-61 39Z M-46 48L26 -50L33 -50L-39 48Z','#ffffff59','');
     line(-71,-48,69,-48,white,1.4)
   }if(mode==='crop'||mode==='edge'){let f=mode==='crop'?(k===22?1-v:v):1-v;for(let j of [-1,1]){r(j===1?74-33*f:-74,-51,33*f,102,0,'#19112ed0');line(j*(74-33*f),-51,j*(74-33*f),51,iv,1.5)}}
   if(mode==='zoom'||mode==='wave')o(21,-23,19+5*(1-v),19+5*(1-v),'','#f23939',2);
   if(k===4||k===22){G(0,0,1,0,1,k===4?1-v:v);label('R. DIAZ',-49,64,9,ink,58);end()}end();break;
 case 'finale':
   if(n===14){actor('woman',139,344,1.34,1,u<.36?'smile':'shock','read','phone');actor('man',393-19*v,337,1.40,-1,u<.65?'doubt':'grin','point','',talk)}
   else two(focus,'reveal',prop);break;
 case 'action':
   if(['hand','walk','point'].includes(hand)||((k+n)%6===0&&k>0))two(focus,hand,hand==='point'?'':prop);
   else close(focus,m,hand,prop);break;
 case 'reaction':
   if(['open','read','inspect','reveal'].includes(hand)&&k%4!==3){detail();item(prop,258,362,2.35+.37*a,-7+11*v,true);spark(398,236,abs(sin(t*3))*1.5,19)}
   else if((k+n)%3===1)two(focus,hand,prop);
   else close(partner,reveal?'worry':m,reveal?'gasp':'react');break;
 default:throw Error('Unsupported storyboard shot '+mode);
 }
}
function frame(num,id=num){
 t=num/30;k=Math.max(0,shots.findLastIndex(s=>s.start<=t+.02));let s=shots[k],d=t-s.start;
 u=cl((d+.02)/((shots[k+1]?.start||story.frames/30)-s.start));talk=levels[num]||0;
 out='';direct(s);particles();r(0,0,540,960,0,'@vignette');
 if([8,10,12,19].includes(k)&&d<.12){G(0,0,1,0,1,.34*(1-cl((d+.02)/.14)));r(0,0,540,960,0,'#fff9cf');end()}
 const [start,words,size]=s.caps.findLast(c=>c[0]<=d+.02)||s.caps[0];
 if(d<s.length+.28){
  let sc=1-.084*(1-pop((d-start+.02)*5.1));G(255,694,sc);
  txt(words,0,4,size,'#1b0f17','#1b0f17',9,font,900);txt(words,0,0,size,'#110c10','#110c10',8,font,900);
  txt(words,0,0,size,'#ffffff','',0,font,900);end()
 }
 console.log(id+' '+board+' '+zoom+' '+pan+' '+up+' <svg xmlns="http://www.w3.org/2000/svg" width="540" height="960" stroke-linecap="round" stroke-linejoin="round">'+defs+out+'</svg>')
}
if(process.argv[2]==='stills'){
 for(let [i,s] of shots.entries())frame(Math.floor((s.start+s.length*Number(process.argv[3]||.56))*30),'f'+String(i).padStart(2,'0'))
}else for(let i=+process.argv[2];i<+process.argv[3];i++)frame(i)

