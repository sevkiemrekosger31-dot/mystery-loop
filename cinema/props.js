function phone(x,y,z=1,a=0){
 G(x,y,z,a);r(-111,-212,222,424,30,'@navy',ink,5);r(-103,-204,206,408,25,'#fffaea',ink,3);
 r(-36,-197,72,11,6,ink);r(-37,188,74,5,3,ink);line(112,-116,112,-73,ink,6);
}
function shirt(stain=true){
 p('M-25 -50L-57 -39L-79 -2L-48 12L-38 -3L-39 62L39 62L38 -3L49 12L79 -2L57 -39L25 -50Z','@blouse',ink,3.4);
 p('M-25 -50L-17 -60L16 -60L24 -50L19 -23L0 -38L-20 -23Z','#e4e5de',ink,2.5);
 line(0,-37,0,62,'#9a9792',2);for(let j=0;j<4;j++)o(1,-20+j*21,2.5,2.5,ink);
 if(stain){G(-26,-7,.9,-26);p('M-17 0Q-4 -11 1 -6Q6 -12 17 0Q2 16 -17 0Z','#ce3544','#d42d3e',1);line(-8,0,10,0,iv,1.9);end()}
}
function cassette(){
 r(-66,-41,132,82,7,ink,ink,3);r(-60,-34,120,57,4,iv);r(-60,-13,120,29,0,'#ec6250');r(-40,-11,80,25,12,ink);
 for(let j of [-1,1]){let h=j*27;o(h,1,10,10,'#faf1d1');G(h,1,1,t*150);for(let i=0;i<3;i++){G(0,0,1,i*60);line(-7,0,7,0,ink,2.8);end()}end()}
 label(n===15?'IVY TURNS 30':'SIDE A',0,-18,14,ink,111);p('M-34 39L-27 25L27 25L34 39Z','#775768',ink,1.4)
}
function boat(waving){
 r(-75,-52,150,104,1,'#83d9ed');o(48,-31,11,11,'#fff69a');r(-75,4,150,48,0,sea);
 p('M-56 -3L64 -3L34 26L-36 26Z','#e54842',ink,2);
 line(-37,8,42,8,iv,5);r(-40,-26,38,22,1,iv,ink,2);r(-35,-22,27,12,1,sea);line(-28,-26,-28,-41,ink,2);
 for(let i=0;i<4;i++)line(-58+i*31,33+5*sin(t*4+i),-38+i*31,33+5*sin(t*4+i),iv,2);
 if(waving){G(22,-25,.87);r(-9,9,17,15,4,red,ink,2);G(6,15,1,24*sin(t*9));line(0,0,17,-13,ink,3);line(17,-13,17,-24,ink,3);o(17,-25,3,3,iv,ink,1);end();G(0,0,.235);face('boss','smile',1,1,0,0,false,1);end();end()}
}
function item(what,x,y,z=1,rot=0,open=false){
 G(x,y,z,rot);
 switch(what){
 case 'key':o(0,-27,24,24,'@brass',ink,3.2);o(0,-27,10,10,ink);p('M-7 -4L-7 54L23 54L23 41L10 41L10 33L20 33L20 24L7 24L7 -4Z','@brass',ink,3);break;
 case 'ring':o(0,6,34,34,'','@brass',12);gem(0,-31,2.1,'#39dfe6');spark(10,-37,1.2,40*t);break;
 case 'clock':o(0,0,51,51,'@brass',ink,3);o(0,0,43,43,iv,ink,2);for(let d=0;d<12;d++){G(0,0,1,d*30);line(0,35,0,39,ink,3);end()}line(0,0,18,0,ink,6);G(0,0,1,t*23);line(0,0,0,-33,red,3);end();break;
 case 'flower':line(0,-9,5,57,sea,6);p('M2 29Q-36 28 -39 6Q-4 6 2 29Z','#51bd71');for(let i=0;i<7;i++){G(0,-14,1,i*360/7);o(0,-20,15,24,'#e85a61',ink,2);end()}o(0,-14,15,15,gold,ink,2);break;
 case 'box':r(-56,-22,112,73,4,'@cup',ink,3);r(-9,-26,18,78,1,red);G(0,open?-69:-28,1,open?16:0);r(-61,-13,122,26,4,'@brass',ink,3);r(-9,-13,18,26,1,red);end();break;
 case 'cup':o(30,5,25,22,'',ink,13);o(30,5,25,22,'',white,7);p('M-46 -26L33 -26L30 23Q24 45 -8 45Q-44 43 -43 22Z','@blouse');o(-6,-25,39,7,'#693e30',ink,2);
 for(let i=-1;i<=1;i++){G(13*i,-34+4*sin(t*4+i),1,0,1,.7);p('M0 0Q-8 -8 1 -16T2 -33','',iv,4);end()}break;
 case 'phone':phone(0,0,.31);r(-92,-170,184,66,15,sea);for(let j=0;j<4;j++)r(j%2?-34:-92,-87+j*52,128,40,14,j%2?'#ffbb51':'#6eb6aa');phoneCrack(shots[k]);end();break;
 case 'suitcase':
 r(-23,-59,46,22,6,'',ink,8);o(-46,53,9,9,ink);line(39,47,45,50,ink,7);
 if(!open){r(-66,-43,132,87,9,'@royal',ink,4);for(let j of [-1,1]){r(j*42-5,-44,10,89,2,ink);r(j*42-7,-20,14,15,2,'@brass',ink,1.5)}
 G(12,-4,1,-20);r(-17,-11,34,22,2,iv,ink,1.5);label(n===15?'IVY':'✈',0,5,16,red);end()}
 else{r(-66,-93,132,98,9,red,ink,4);r(-59,-86,118,86,7,'@scroll',ink,3);r(-66,-11,132,63,7,red,ink,4);if(n===15)item('cassette',0,-25,.67,-7)}break;
 case 'cassette':cassette();break;
 case 'shirt':shirt(!open);break;
 case 'book':r(-44,-59,88,118,4,'@navy',ink,4);r(-39,-55,79,107,2,iv);r(-44,-47,88,106,3,sea,ink,4);line(-31,-45,-31,56,ink,3);gem(4,4,1.8,gold);break;
 case 'photo':r(-65,-59,130,119,2,white,ink,3);if(n===16){G(0,-8,.76);boat(open);end()}else{r(-56,-50,112,83,1,'#92d7e1');o(31,-30,13,13,'#fff4bf');for(let j of [-1,1]){G(j*24,-7,.31);r(-43,33,86,94,8,j===1?sea:red);face(j===1?'woman':'man','smile',-j,0,0,0,false,-j);end()}}break;
 case 'ticket':r(-71,-31,142,62,6,'@brass',ink,3);line(24,-30,24,30,ink,2);if(n<17)label('ADMIT 1',-21,6,17,ink,80);else for(let j=0;j<3;j++)r(-58,-16+12*j,66-j*8,6,2,ink);for(let i=0;i<5;i++)line(35+i*6,-18,35+i*6,16,ink,i%2?4:2);break;
 default:r(-59,-42,118,84,3,'@scroll',ink,4);p(open?'M-59 -42L0 -88L59 -42Z':'M-59 -42L0 2L59 -42Z','@blouse',ink,3);o(0,3,10,10,'#b7293e',ink,2)
 }
 end()
}
function code(x,y,z){
 G(x,y,z);r(-41,-41,82,82,3,white,ink,2.5);
 for(let i=0;i<15;i++)for(let j=0;j<15;j++)if((i*11+j*17+i*j*7)%19<10)r(i*4.6-34,j*4.6-34,4.9,4.9,0,ink);
 for(let [X,Y] of [[-34,-34],[11,-34],[-34,11]]){
   r(X-2,Y-2,26,26,0,white);r(X,Y,22,22,0,ink);r(X+4,Y+4,14,14,0,white);r(X+7,Y+7,8,8,0,ink)
 }end()
}
function poster(x,y,z,a=0){
 G(x,y,z,a);r(-131,-189,262,378,7,'#ffdd9c',ink,5);r(-122,-180,244,358,3,'#fff5d7',red,3);
 if(n===14){
  label('LAUNDRY',0,-136,35,red,222);label('CHALLENGE',0,-106,29,ink,225);
  o(0,-8,92,92,'#a5e4de',sea,3);G(0,-1,.99,-5);face('boss','smug',0,0,0,0,false,0);end();
  label('FRIDAY',-44,115,25,red,115);label('LIVE',-44,146,29,ink,110);code(68,125,.98)
 }else{label('LOST & FOUND',0,-119,34,ink,221);item('suitcase',0,0,1.44,-6);label('PLATFORM 3',0,139,23,red,214)}
 end()
}
function cardLine(text,y,size,color){
 // Match Python's Unicode character count and its two-line fit test.
 const chars=[...text], last=chars.length-1;
 if(chars.length<=22){label(text,0,y,size,color,179);return}
 const spaces=chars.map((ch,i)=>ch===' '?i:-1).filter(i=>i>0&&i<=22&&last-i<=22);
 if(!spaces.length)throw Error('Clue cannot fit two lines');
 const cut=spaces.sort((a,b)=>abs(a-last/2)-abs(b-last/2))[0];
 label(chars.slice(0,cut).join(''),0,y-15,18,color,178);
 label(chars.slice(cut+1).join(''),0,y+5,18,color,178)
}
function notice(clue,x,y,z,success=false){
 G(x,y,z,2-4*E(0,1,u));let good=success?'#097a60':'#ae2734';
 if(story.prop==='phone'){phone(0,0,1.03);end()}else{r(-121,-166,242,332,4,'@scroll',ink,3);r(-112,-157,224,314,3,'#fffaf0',ink,1.5)}
 r(-95,-137,190,50,6,good);cardLine(clue[0],-103,25,white);cardLine(clue[1],-37,24,ink);
 line(-89,-15,89,-15,'#c8bfae',2);r(-95,3,190,57,5,success?'#c9f3d9':'#ffe3ca');
 cardLine(clue[2],42,33,good);
 if(success){o(0,108,27,27,good);p('M-14 107L-5 116L15 95','',iv,6);spark(36,92,1+sin(t*8)*.44,t*53)}
 else{for(let j=0;j<3;j++)r(-78,87+j*16,156-j*24,6,3,'#d4cbb7')}
 end()
}


// Keep the fracture in the same corner at every scale. It is only present
// when the screenplay explicitly calls for a damaged screen.
function phoneCrack(s){
 if(!(s?.cracked??story.cracked))return;
 const crack='M99 -168L72 -145L76 -131L44 -111M72 -145L56 -151L42 -170M76 -131L92 -119L79 -93';
 p(crack,'','#fff5dc',5.2);p(crack,'',ink,2.8)
}
function propInsert(s,object,x,y,v){
 const hint=typeof s.detail==='string'?s.detail.trim():'';
 G(x,y,.97+.03*v,-3+4*v);
 if(object==='ticket'){
   r(-190,-84,380,168,13,'@brass',ink,5);
   r(-178,-72,262,144,8,'#fff3cb',ink,2);
   for(let d=-63;d<=63;d+=14)line(98,d,98,d+6,ink,2.6);
   for(let j=0;j<11;j++)line(115+j*5.9,-49,115+j*5.9,49,ink,j%3?2:4);
   if(hint)label(hint,-47,11,38,ink,242);
   else for(let j=0;j<3;j++)r(-154,-39+34*j,200-j*27,11,4,ink);
 }else{
   phone(0,0,1.06);
   r(-90,-167,180,52,13,sea);
   for(let i=0;i<2;i++)r(-87+i*34,-92+48*i,137,36,12,i?'#ffbe66':'#8ac8ba');
   r(-94,15,188,78,12,'#ffe291',ink,2);
   if(hint)cardLine(hint,63,26,ink);
   else for(let j=0;j<2;j++)r(-73,38+j*24,146-j*34,10,4,ink);
   phoneCrack(s);end()
 }
 end()
}

// Anchor each insert to the object in the previous angle. The three written
// lines are the story's own clues. Never print a generic or invented verdict.
function evidence(clue,prop,index){
 const tone=['#9c2539','#18567a','#096e60'][index];
 const settle=E(.02,.22,u),zoom=(prop==='phone'?1.04:1.35)+.035*settle;
 G(237,357+6*(1-settle),zoom,(-2+index)*(1-settle));
 if(prop==='phone'){
   phone(0,0,1);phoneCrack(shots[k]);end()
 }else{
   r(-127,-152,254,309,9,'#30172e52');
   r(-132,-160,264,310,8,'@scroll',ink,3);
   r(-126,-154,252,298,6,'#fffaf0',ink,1.3)
 }
 const w=prop==='phone'?94:114;
 r(-w,-120,2*w,51,7,tone);
 cardLine(clue[0],-86,24,white);
 cardLine(clue[1],-13,24,ink);
 line(-w,6,w,6,'#c8bfae',1.5);
 const mark=E(.21,.68,u);
 if(mark>.01){
   G(-w,17,mark,0,1);
   p('M0 0L'+(2*w)+' -2L'+(2*w-3)+' 48L2 49Z',index===2?'#b4ead6':'#ffe399','');end()
 }
 cardLine(clue[2],51,30,tone);
 if(prop!=='phone'){
   item(prop,0,108,.44+.035*settle,4-8*settle,index===1)
 }else{
   for(let j=0;j<3;j++)r(-70,95+j*15,140-j*15,5,3,'#d4cbb7')
 }
 end()
}
