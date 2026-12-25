// ---- props -------------------------------------------------------------------
const STARS=Array.from({length:150},(_,i)=>[hash(i+.3),hash(i+77.1),hash(i+9.7)]);
function stars(x,y,w,h,n,t){ for(let i=0;i<n;i++){ const [a,b,c]=STARS[i], r=1.6+c*2.6; g.globalAlpha=.45+.45*Math.sin(t*(.6+c)+c*40); g.fillStyle=C.cream; g.beginPath(); g.arc(x+a*w,y+b*h,r,0,7); g.fill(); } g.globalAlpha=1; }
function moon(x,y,r){ // the one shared moon: same drawing in every shot
  glow(x,y,r*4.2,'#C9CDEB',.34); glow(x,y,r*2.1,'#FFF3CF',.5); seed(4040);
  el(x,y,r,r,{f:'#F8EFCF',w:Math.max(2.4,r*.035),c:'#8C83A0',amp:.7,clip(){
    glow(x+r*.55,y+r*.5,r*1.3,'#C9B9B4',.55,'multiply');
    for(const [a,b,s,q] of [[-.36,-.3,.27,.2],[.3,-.42,.17,.13],[.12,.22,.3,.21],[-.42,.36,.15,.11],[.55,.12,.12,.12],[-.02,-.66,.1,.08]]) el(x+a*r,y+b*r,s*r,q*r,{f:'#E4D6BC',w:0}); }}); }
function sky(x,y,w,h){ const k=g.createLinearGradient(0,y,0,y+h); k.addColorStop(0,'#232A4D'); k.addColorStop(1,'#36406B'); g.fillStyle=k; g.fillRect(x-20,y-20,w+40,h+40);
  wash(x-20,y-20,w+40,h+40,.5); }
function wallPink(x0,y0,x1,y1){ g.fillStyle=C.pink; g.fillRect(x0,y0,x1-x0,y1-y0); INK=C.inkG;
  for(let x=Math.floor(x0/76)*76;x<x1;x+=76){ g.fillStyle='#F3D2CD'; g.beginPath(); const s=x; g.moveTo(x+noise(1,s)*2,y0); for(let y=y0;y<=y1;y+=60) g.lineTo(x+noise(y/90,s)*2.4,y); for(let y=y1;y>=y0;y-=60) g.lineTo(x+32+noise(y/90,s+4)*2.4,y); g.fill();
    g.fillStyle='rgba(217,115,90,.20)'; g.fillRect(x+51,y0,3,y1-y0); }
  wash(x0,y0,x1-x0,y1-y0,.5); }
function wash(x,y,w,h,a){ g.save(); g.globalAlpha*=a; g.fillStyle=g.createPattern(TEX.gouache,'repeat'); g.fillRect(x,y,w,h); g.restore(); }
function wallSlate(x0,y0,x1,y1){ g.fillStyle=C.slate; g.fillRect(x0,y0,x1-x0,y1-y0); INK=C.inkB; wash(x0,y0,x1-x0,y1-y0,.8); }
function archWindow(x,y,w,h,mx,my,mr,t){ seed(1000); const r=w/2, A=(o)=>[[x-o,y+h+o,1],[x-o,y+r],[x+r*.29-o*.7,y+r*.29-o*.7],[x+r,y-o],[x+w-r*.29+o*.7,y+r*.29-o*.7],[x+w+o,y+r],[x+w+o,y+h+o,1]];
  sh(A(30),{f:'#FBF1E6',w:5}); sh(A(0),{f:C.navy,w:4.4,clip(){ sky(x,y,w,h); stars(x,y,w,h,24,t); moon(mx,my,mr); 
    glow(x+w*.2,y+h,w*.7,'#5A6796',.35); }});
  const f='#FBF1E6'; rect(x+r-8,y+2,16,h-2,{f,w:3.6}); rect(x+2,y+h*.56,w-4,15,{f,w:3.6}); rrect(x-56,y+h+22,w+112,34,8,{f,w:4.6}); }
function polaroids(x0,y0,x1,y1,sag,n,t){ seed(1200); const Y=u=>lerp(y0,y1,u)+sag*4*u*(1-u); ln(Array.from({length:9},(_,i)=>[lerp(x0,x1,i/8),Y(i/8)]),3.4,'#8A5B4A');
  for(let i=0;i<n;i++){ const u=(i+.6)/n, x=lerp(x0,x1,u),y=Y(u); at(x,y,1,()=>{ rect(-37,8,74,92,{f:'#FFF9EE',w:3.8});
    const cols=[C.navy,'#EBC27C',C.sage,'#C98A8A',C.slate]; rect(-28,17,56,55,{f:cols[i%5],w:2.6,clip(){
      if(i%5==0){ g.fillStyle='#F8EFCF'; g.beginPath(); g.arc(8,36,11,0,7); g.fill(); ln([[-28,64],[-8,54],[10,62],[30,52]],7,C.slate); }
      if(i%5==1){ for(const [k,c] of [[-10,'#7A4B36'],[11,'#3A2C3C']]) { el(k,44,10,11,{f:c,w:0}); el(k,48,7,7,{f:'#F7D3BF',w:0}); el(k,70,14,12,{f:k<0?C.rust:'#6E7E55',w:0}); } }
      if(i%5==2){ el(0,70,34,18,{f:'#7C8B62',w:0}); el(-6,40,9,9,{f:C.lamp,w:0}); }
      if(i%5==3){ sh([[0,60,1],[-17,40],[-9,28],[0,37,1],[9,28],[17,40]],{f:C.rust,w:0}); }
      if(i%5==4){ el(0,52,15,13,{f:'#F1E3D0',w:2}); sh([[-13,46,1],[-12,30,1],[-3,40,1]],{f:'#F1E3D0',w:2}); sh([[13,46,1],[12,30,1],[3,40,1]],{f:'#F1E3D0',w:2}); } }});
    rect(-7,-8,14,26,{f:'#C99B6B',w:3}); }, Math.sin(t*.9+i*1.7)*.035+(hash(i+5)-.5)*.12); } }
function shadeLamp(x,y,s,t){ // girl's bedside lamp
  glow(x,y-40*s,430*s,C.lamp,.5); seed(1300); at(x,y,s,()=>{ rect(-7,0,14,150,{f:C.wood,w:4}); el(0,158,52,15,{f:C.wood,w:4});
    sh([[-52,-118,1],[52,-118,1],[92,10,1],[0,20],[-92,10,1]],{f:C.lamp,w:4.6,clip(){ glow(0,-20,100,'#FFF3C8',.8); ln([[-30,-112],[-48,10]],2.6,'#D79B3C'); ln([[28,-112],[46,12]],2.6,'#D79B3C'); }}); }); }
function deskLamp(x,y,s){ glow(x+70*s,y-290*s,430*s,C.lamp,.55); seed(1400); at(x,y,s,()=>{ el(0,0,62,16,{f:C.lamp,w:4.4}); limb([0,-6],[-52,-130],[-14,-262],13,13,13,{f:'#D79B3C',w:4}); 
  sh([[-34,-262,1],[-6,-326],[40,-322],[112,-226,1],[40,-206],[-34,-232]],{f:C.lamp,w:4.6}); sh([[112,-226],[52,-190],[-20,-222],[40,-238]],{f:'#FFF1C2',w:3.6}); glow(60,-180,170,'#FFE9A8',.6); }); }
function mug(x,y,s,t){ seed(1500); at(x,y,s,()=>{ sh([[58,-74],[104,-78],[106,-26],[56,-20],[56,-36],[84,-38],[84,-62],[58,-60]],{f:C.rust,w:4.2}); sh([[-62,-104,1],[62,-104,1],[56,-10],[36,2],[-36,2],[-56,-10]],{f:C.rust,w:4.8,clip(){ glow(50,-20,90,'#8E3E33',.6,'multiply'); ln([[-60,-66],[0,-60],[60,-66]],7,C.cream); }}); el(0,-104,62,15,{f:'#6A3B33',w:4.4}); });
  for(let k=0;k<3;k++) for(let i=0;i<34;i++){ const u=(i+(t*2.2)%1)/34, a=Math.sin(Math.PI*u)*.17; glow(x+s*((k-1)*24+Math.sin(u*5-t*1.5+k*2)*(4+24*u)), y-s*(112+u*(210+k%2*60)), s*(11+22*u), '#E6E8FA', a); } }
const BOOKC=['#D9735A','#9BAA7E','#E8B9B5','#F2C14E','#7889B0','#B9553F','#F1E3D0','#6F7F58','#8C6A86','#39446F'];
function shelf(x,y,w,rows,rh,s0=0){ seed(1600+s0); rect(x-18,y-22,w+36,rows*rh+44,{f:'#6B4A48',w:5}); 
  for(let r=0;r<rows;r++){ const y0=y+r*rh; rect(x,y0,w,rh-20,{f:'#33385C',w:4,clip(){ let bx=x+6,i=0,pot=r%2; while(bx<x+w-20){ const q=hash(i*3.1+r*17+s0), bw=22+q*22, bh=(rh-20)*(.6+.32*hash(i*5.7+r*9+s0)); 
      if(!pot&&i>1+r){ el(bx+34,y0+rh-52,28,30,{f:'#C98F6E',w:3.6}); for(let k=-2;k<3;k++) ln([[bx+34,y0+rh-78],[bx+34+k*10,y0+rh-100],[bx+34+k*20,y0+rh-104+Math.abs(k)*9]],7,C.sage); bx+=74; pot=1; }
      else { const c=BOOKC[Math.floor(hash(i*7.7+r*3+s0)*10)]; rect(bx,y0+rh-20-bh,bw,bh+6,{f:c,w:3.4}); ln([[bx+4,y0+rh-20-bh+18],[bx+bw-4,y0+rh-20-bh+18]],3,C.cream); bx+=bw+2; } i++; }
      glow(x+w/2,y0-6,w*.7,'#1C2145',.5,'multiply'); }}); } }
function squareWindow(x,y,w,h,mx,my,mr,t){ seed(1700); rect(x-28,y-28,w+56,h+56,{f:'#8D97B4',w:5}); rect(x,y,w,h,{f:C.navy,w:4.4,clip(){ sky(x,y,w,h); stars(x,y,w,h,24,t+3); moon(mx,my,mr); }}); 
  rect(x+w/2-7,y,14,h,{f:'#8D97B4',w:3.6}); rect(x,y+h*.52,w,14,{f:'#8D97B4',w:3.6}); rrect(x-50,y+h+24,w+100,32,8,{f:'#9AA4C0',w:4.6}); }
function night(a,col=C.navy){ g.save(); g.setTransform(1,0,0,1,0,0); g.globalCompositeOperation='multiply'; const k=g.createRadialGradient(W/2,H*.48,W*.42,W/2,H*.5,H*.66); k.addColorStop(0,rgba(col,0)); k.addColorStop(1,rgba(col,a)); g.fillStyle=k; g.fillRect(0,0,W,H); g.restore(); }
function bed(y,col,shade,ink,seedN){ INK=ink; seed(seedN); sh([[-240,y+10,1],[100,y-8],[540,y+4],[900,y-8],[1340,y+8,1],[1340,y+900,1],[-240,y+900,1]],{f:col,w:5,tex:.5,clip(){
  for(const [a,b,c,d] of [[40,60,180,300],[330,150,300,420],[640,90,720,330],[900,60,850,360],[1030,150,1060,420],[180,260,120,480]]) ln([[a,y+b],[(a+c)/2+18,y+(b+d)/2],[c,y+d]],3.2,shade); glow(540,y+760,820,shade,.55,'multiply'); }}); }
function pillow(x,y,s,f,shd,r){ at(x,y,s,()=>sh([[-120,-60],[0,-74],[122,-62],[134,0],[120,66],[0,76],[-122,64],[-134,0]],{f,w:4.8,clip(){ glow(40,90,150,shd,.6,'multiply'); ln([[-112,-50],[-80,-30],[-60,-24]],3,shd); ln([[108,54],[80,34],[62,30]],3,shd); }}),r); }
function foldedBlanket(x,y,s){ seed(1900); at(x,y,s,()=>{ for(const [dy,k] of [[44,1.04],[0,1]]) sh([[-150*k,-30+dy],[0,-44+dy],[146*k,-30+dy],[164*k,2+dy],[148*k,34+dy],[0,44+dy],[-150*k,36+dy],[-164*k,2+dy]],{f:C.blanket,w:4.8,clip(){ glow(0,60+dy,170,'#7E9FC6',.5,'multiply'); ln([[-160,14+dy],[0,26+dy],[160,12+dy]],20,C.cream); for(let i=-7;i<7;i++) ln([[i*22,24+dy-Math.abs(i)*1.4],[i*22+12,24+dy-Math.abs(i)*1.4]],2.8,'#D98F7C'); for(let i=-3;i<4;i++){ ln([[i*42-6,-14+dy],[i*42+6,-14+dy]],3,'#F4F8FB'); ln([[i*42,-20+dy],[i*42,-8+dy]],3,'#F4F8FB'); } }}); }); }

// ---- the seam ----------------------------------------------------------------
// drawn along local x axis from -L..L; sewn = 0..1 how much is stitched
function seam(L, sewn, needle){ seed(3000); INK=C.inkB; g.save();
  const k=g.createLinearGradient(0,-46,0,46); [[0,0],[.3,.12],[.44,.4],[.5,.72],[.56,.4],[.7,.12],[1,0]].forEach(([a,b])=>k.addColorStop(a,`rgba(34,26,56,${b})`)); g.fillStyle=k; g.fillRect(-L,-46,2*L,92);
  const row=(y,w,c,sd)=>ln(Array.from({length:Math.ceil(L/30)+1},(_,i)=>[-L+i*60,y]),w,c,{seed:sd}); row(0,6,C.inkB,3001);
  g.globalAlpha*=.4; row(-38,4,'#FFF6E4',3002); row(38,4,'#FFF6E4',3003); g.globalAlpha/=.4; // folded hems catching light
  const D=72, n=Math.floor(2*L/D), head=sewn*n; let tip=null;
  const thread=(a,b,u,s)=>{ if(u<=0) return; const e=[lerp(a[0],b[0],u),lerp(a[1],b[1],u)], m=[(a[0]+e[0])/2,(a[1]+e[1])/2]; g.fillStyle=C.inkB; for(const q of u>=1?[a,b]:[a]){ g.beginPath(); g.arc(q[0],q[1],8,0,7); g.fill(); }
    limb(a,m,e,14,15,14,{f:'#FBF1DC',w:4,cap:1,seed:s}); tip=e; };
  for(let i=0;i<n;i++){ const x=-L+D/2+i*D, u=clamp(head-i)*2; if(u<=0) break; for(const y of [-1,1]) ln([[x-2,y*30],[x+3,y*44]],3,C.inkB,{seed:3500+i}); // puckers
    thread([x-19,21],[x+19,-21],clamp(u),3100+i); thread([x-19,-21],[x+19,21],clamp(u-1),3300+i); }
  if(needle>0&&tip){ g.globalAlpha*=needle; const x=tip[0]+44,y=tip[1]*.4-34; ln([tip,[tip[0]+12,tip[1]-26],[x,y]],6,'#FBF1DC',{seed:3900});
    at(x,y,1.1,()=>{ sh([[0,-8],[16,-7],[126,0,1],[16,7],[0,8]],{f:'#E9ECF5',w:3.6,seed:3901}); el(13,0,7,3,{f:C.inkB,w:0,seed:3902}); },-.4+Math.sin(head*2*Math.PI)*.12); }
  g.restore(); }

// ---- shots ---------------------------------------------------------------------
const BAR=60/70*4; // 3.4286 s at 70 BPM
const T={ s2:2*BAR, s3:4*BAR, s4:7*BAR, s5:9*BAR, end:DUR };

function shot1(t,tc){ const lit=ez(t,BAR-.1,BAR+.7), u=sine(prog(tc,-.3,T.s2+.4));
  cam(lerp(640,520,u),lerp(760,985,u),lerp(1.34,1.07,u),()=>{
    wallPink(-300,-200,1400,1700); archWindow(610,240,310,560,800,430,58,t); polaroids(-40,300,560,250,70,6,t);
    INK=C.inkG; seed(2000); rrect(-60,1130,1200,420,60,{f:'#C08A6B',w:5.4,clip(){ for(let i=0;i<14;i++) ln([[-40,1170+i*26],[500,1176+i*26],[1140,1168+i*26]],2.2,'#A8735A'); }});
    rrect(-60,1120,170,40,10,{f:C.wood,w:5}); shadeLamp(66,960,1,t); seed(2050); pillow(250,1310,1.15,'#FFF3DF','#E8C9A5',-.1); pillow(830,1330,1.1,'#F3C9BE','#D79A8E',.08);
    bed(1400,'#F8E9D2','#D9B79C',C.inkG,2100); 
    at(500,1010,1.24,()=>character(GIRL,{t,breath:breath(t),legs:1,pose:'phone',phoneY:lerp(26,0,lit)+4,
      tx:lerp(.85,.05,ez(t,2.5,3.9)),ty:lerp(-.75,.75,ez(t,2.5,3.9)),tilt:lerp(.05,-.035,ez(t,2.5,4))+Math.sin(t*.8)*.008,blink:blinkAt(t,[1.3,3,4.9]),smile:lerp(.25,1,ez(t,3.9,4.8)),brow:ez(t,3.4,3.9)*(1-ez(t,4.6,5.4)),glow:lit}));
    INK=C.inkG; foldedBlanket(850,1640,.92);
    glow(90,1000,900,C.lamp  ,.12,'soft-light');
  }); night(.42,'#7A4A6E'); }

function girlBust(t,s,scale){ at(0,0,scale,()=>character(GIRL,{t,breath:breath(t),...s})); }
function shot2(t,tc){ const l=t-T.s2, u=sine(prog(tc-T.s2,-.3,2*BAR+.8));
  const laugh=ez(l,3.5,3.9)*(1-ez(l,5,5.5));
  cam(lerp(520,556,u),lerp(985,950,u),lerp(1.0,1.075,u),()=>{
    wallSlate(-200,-200,1300,1800); shelf(-70,150,430,4,250); squareWindow(690,210,330,560,850,400,58,t);
    seed(2200); INK=C.inkB; // constellation print
    rect(438,300,170,220,{f:'#39446F',w:4.4,clip(){ const p=[[470,470],[500,410],[545,430],[575,350]]; ln(p.map(q=>[...q,1]),2.6,C.cream); p.forEach(q=>el(q[0],q[1],5,5,{f:C.lamp,w:0})); }});
    deskLamp(150,1500,1.5);
    at(560,1215+ (1-ez(l,0,.9))*8,2.02,()=>character(BOY,{t,breath:breath(t,.2),pose:0,
      tx:lerp(.5,.75,ez(l,1.6,2.4))-.35*ez(l,4.9,5.8),ty:lerp(.35,.6,ez(l,1.6,2.4))-.35*laugh,tilt:.05*Math.sin(l*.7)-.05*laugh,blink:blinkAt(l,[.9,2.9,6]),happy:laugh>.6?1:0,open:laugh*.9,smile:lerp(.45,1,ez(l,.8,1.8))}));
    seed(2300); INK=C.inkB; const br=breath(t,.2)*3;
    sh([[-200,1600,1],[540,1590],[1300,1600,1],[1300,2300,1],[-200,2300,1]],{f:'#8F6253',w:6,clip(){ for(let i=0;i<9;i++) ln([[-200,1600+i*48],[300,1610+i*48],[800,1594+i*48],[1300,1606+i*48]],2.8,'#6F4744'); glow(170,1580,620,C.lamp,.4); }});
    // folded forearms on the desk
    const sl=()=>{ glow(540,1790,520,'#66744F',.8,'multiply'); };
    limb([764,1352-br],[868,1470],[866,1606],180,176,156,{f:C.sage,w:6,clip:sl}); limb([356,1352-br],[252,1470],[254,1606],180,176,156,{f:C.sage,w:6,clip:sl});
    limb([850,1622],[650,1652],[430,1640],150,140,112,{f:C.sage,w:6,cap:1,clip:sl}); limb([270,1622],[480,1668],[690,1660],150,142,116,{f:C.sage,w:6,cap:1,clip(){ sl(); ln([[250,1590],[300,1610],[316,1650]],4,'#7C8B62'); ln([[430,1610],[460,1650]],4,'#7C8B62'); }});
    at(696,1660,1,()=>{ rrect(-22,-68,44,134,16,{f:C.sage,w:5.6}); for(let i=-2;i<3;i++) ln([[-12,i*24],[12,i*24]],3.4,'#7C8B62'); },.04); at(748,1656,2.1,()=>hand(BOY,0,0,0,1),1.45);
    mug(196,1800,1.25,t); glow(200,1250,1000,C.lamp,.3,'soft-light');
  }); night(.6);
  // phone inset
  const a=outC(prog(l,-.05,.75)), y=lerp(90,0,a)+Math.sin(tc*1.15)*5, iw=356,ih=560;
  g.save(); g.globalAlpha=clamp(a*1.6); g.translate(842,1500+y); g.rotate(.028+Math.sin(tc*.8)*.006); g.scale(.96+.04*a,.96+.04*a);
  g.save(); g.shadowColor='rgba(20,18,45,.55)'; g.shadowBlur=46; g.shadowOffsetY=20; g.fillStyle='#2A2440'; g.beginPath(); g.roundRect(-iw/2-15,-ih/2-15,iw+30,ih+30,52); g.fill(); g.restore();
  INK=C.inkB; seed(2400); rrect(-iw/2-15,-ih/2-15,iw+30,ih+30,46,{f:'#3A3454',w:6});
  g.save(); g.beginPath(); g.roundRect(-iw/2,-ih/2,iw,ih,36); g.clip();
  g.save(); g.translate(0,-20); wallPink(-260,-340,260,360); polaroids(-250,-215,40,-232,28,4,t); archWindow(78,-250,190,300,150,-150,34,t); shadeLamp(-172,30,.62,t);
  const gl=ez(l,3.2,3.7)*(1-ez(l,5.2,5.7)); g.translate(-6,212);
  girlBust(t,{tx:lerp(-.15,-.5,ez(l,1.2,2)),ty:lerp(.1,-.2,ez(l,1.2,2)),tilt:Math.sin(l*.9)*.03+.05*gl,smile:1,open:gl*.8,happy:gl>.6?1:0,blink:blinkAt(l,[.6,2.3,6.2]),glow:.7},1.18); g.restore();
  glow(0,-ih/2,ih*.7,'#FFFFFF',.07); g.restore();
  INK=C.inkB; seed(2450); rrect(-iw/2,-ih/2,iw,ih,34,{w:5}); el(0,-ih/2+20,7,7,{f:C.inkB,w:0});
  g.restore(); }

function wrapT(l,s){ // reach & lift the blanket out, tiny hold, then fold it round and settle
  return ez(l,s,s+1.35) + cubic(prog(l,s+1.55,s+3.1)); }
const MOON4=[540,452,112], mixS=(a,b,k)=>{ const o={...a}; for(const q in b) o[q]=lerp(a[q]||0,b[q],k); return o; };
const mv=(a,b,k)=>a.map((v,i)=>lerp(v,b[i],k));
// k=0 stacked layout, k=1 side-by-side layout; every prop and both rigs travel between the two
function halfGirl(t,tc,k){ const l=t-T.s3, lc=tc-T.s3, m=t-T.s4, u=sine(prog(tc-T.s4,-1,2*BAR+1)), look=ez(m,3,3.9), sn=ez(l,7.3,8.1);
  cam(540+lerp(-16,16,sine(lc/11))*(1-k),lerp(960,lerp(985,935,u),k),1.033,()=>{ wallPink(-300,-300,1400,2100);
    const w=mv([770,110,250,430,900,260,50],[320,170,440,690,...MOON4],k); archWindow(...w,t); polaroids(...mv([-60,170,400,120,56],[-150,300,306,266,40],k),5,t); shadeLamp(...mv([86,640,1.05],[34,1010,.9],k),t);
    INK=C.inkG; seed(2500); const hy=lerp(820,1150,k); rrect(-120,hy,1300,600,60,{f:'#C08A6B',w:5.4}); pillow(...mv([860,900,1.2],[40,1330,1.1],k),'#F3C9BE','#D79A8E',lerp(.1,-.12,k)); bed(lerp(1300,1440,k),'#F8E9D2','#D9B79C',C.inkG,2100);
    const A={tx:.1-.25*ez(l,2.9,3.4)*(1-ez(l,5,5.6)),ty:lerp(.45,.1,ez(l,2.9,3.4))+.45*ez(l,6.4,7.1),tilt:Math.sin(t*.8)*.012+.07*sn,smile:lerp(.7,1,sn),snug:sn,glow:.35},
      B={tx:.8,ty:lerp(-.85,.05,look),tilt:lerp(.09,.05,look)+Math.sin(t*.8)*.01,smile:lerp(.5,1,look),snug:0,glow:0}, [x,y,z]=mv([520,600,1.62],[266,1096,.97],k);
    at(x,y,z,()=>character(GIRL,{t,breath:breath(t),pose:'lap',wrap:wrapT(l,3.2),...mixS(A,B,k),happy:l>7.6&&l<9.1?1:0,blink:Math.max(blinkAt(l,[1.5,2.95,5.2,6.6]),blinkAt(m,[.1,1.7,3.3,5.2]))}));
    glow(...mv([90,600],[60,1000],k),850,C.lamp,.25,'soft-light'); }); }
function halfBoy(t,tc,k){ const l=t-T.s3, lc=tc-T.s3, m=t-T.s4, u=sine(prog(tc-T.s4,-1,2*BAR+1)), look=ez(m,3,3.9), sn=ez(l,7.7,8.5);
  cam(540+lerp(16,-16,sine(lc/11))*(1-k),lerp(960,lerp(985,935,u),k),1.033,()=>{ wallSlate(-300,-300,1400,2400);
    if(k<1) shelf(-60-460*k,1020,330,3,230,3); if(k>0) shelf(lerp(1300,850,k),190,300,3,240,8);
    squareWindow(...mv([780,1050,240,420,900,1200,50],[320,190,440,670,...MOON4],k),t); INK=C.inkB;
    seed(2600); if(k<1) rrect(210,1380+1100*k,640,760,90,{f:'#5B4660',w:5.6});
    if(k>0){ const d=(1-k)*1100; INK=C.inkB; seed(2750); rrect(-120,1150+d,1000,420,60,{f:'#5B4660',w:5.4}); pillow(1010,1350+d,1.0,'#8E9CC0','#5D6A92',.12); bed(1440+d,'#7382A8','#46527A',C.inkB,2100); deskLamp(1016,1236+d,.8); INK=C.inkB; seed(2800); rrect(900,1236+d,272,34,8,{f:C.wood,w:5}); rect(930,1270+d,210,140,{f:'#8F6253',w:5}); }
    const A={tx:-.05+.25*ez(l,3.6,4.1)*(1-ez(l,5.9,6.4)),ty:lerp(-.55,0,ez(l,3.6,4.1))-.55*ez(l,7,7.7),tilt:Math.sin(t*.8+1)*.012-.07*sn,smile:lerp(.7,1,sn),snug:sn,glow:.35},
      B={tx:-.8,ty:lerp(-.85,.05,look),tilt:-lerp(.09,.05,look)-Math.sin(t*.8+1)*.01,smile:lerp(.5,1,look),snug:0,glow:0}, [x,y,z]=mv([530,1560,1.62],[814,1096,.97],k);
    at(x,y,z,()=>character(BOY,{t,breath:breath(t,.12),pose:'lap',wrap:wrapT(l,3.2+BAR/4),...mixS(A,B,k),happy:l>8.1&&l<9.3?1:0,blink:Math.max(blinkAt(l,[1.1,3.7,6,7.2]),blinkAt(m,[.2,2,3.5,5.5]))}));
    if(k<1){ const d=k*900; INK=C.inkB; seed(2850); sh([[-200,1868+d,1],[540,1862+d],[1300,1868+d,1],[1300,2300+d,1],[-200,2300+d,1]],{f:'#8F6253',w:5.4}); deskLamp(84,1888+d,1.02); mug(960,1892+d,.92,t); } glow(...mv([120,1520],[1010,1000],k),850,C.lamp,.3,'soft-light'); }); }

function split(t,tc){ // both split-screens and the seam that turns from horizontal to vertical
  const lc=tc-T.s3, off=(1-outC(prog(lc,0,1.15)))*1010, k=cubic(prog(tc,T.s4-.85,T.s4+.85)), th=-k*Math.PI/2;
  for(const s of [0,1]) { g.save(); g.translate(0,(s?1:-1)*off);
    g.save(); g.translate(540,960); g.rotate(th); g.beginPath(); g.rect(-2400,s?0:-2400,4800,2400); g.rotate(-th); g.translate(-540,-960); g.clip(); (s?halfBoy:halfGirl)(t,tc,k); g.restore();
    if(off>1) ln([[-20,960],[1100,960]],8,C.inkB,{seed:3500}); g.restore(); }
  night(.4,'#5A4676');
  if(off<4) { g.save(); g.translate(540,960); g.rotate(th); g.globalAlpha=clamp((lc-.75)/.25); seam(k>0?1188:612,k>0?1:ez(lc,1.0,2.95),ez(lc,.95,1.1)*(1-ez(lc,2.85,3.05))); g.restore(); } }

function building(x,y,w,h,col,s,lineC,o={}){ INK=lineC; seed(5000+s); rect(x,y,w,h,{f:col,w:o.w||4}); if(o.cap) rect(x-10,y-14,w+20,20,{f:mix(col,'#8D97B4',.16),w:o.w||4});
  const cw=o.cw||44, ch=o.ch||66, nx=Math.floor((w-24)/cw), mx=(w-nx*cw)/2; for(let i=0;i<nx;i++)for(let j=0;j<Math.floor((h-30)/ch);j++){ const q=hash(i*3.3+j*7.7+s*1.9); if(q<.18) continue; const X=x+mx+i*cw+cw*.22,Y=y+30+j*ch; if(o.skip&&X>o.skip[0]-40&&X<o.skip[1]&&Y>o.skip[2]-60&&Y<o.skip[3]) continue;
    rect(X,Y,cw*.56,ch*.55,{f:q>.975&&!o.dark?'#A08A6E':mix(col,'#1B2042',.5),w:o.ww||2.2,tex:0}); } }
function tank(x,y,s,col){ at(x,y,s,()=>{ for(const k of [-34,34]) ln([[k,0],[k*.86,-60]],6); rect(-44,-140,88,82,{f:col,w:4}); sh([[-54,-138,1],[0,-184,1],[54,-138,1]],{f:mix(col,'#8D97B4',.15),w:4}); ln([[-44,-112],[44,-112]],2.6); ln([[-44,-84],[44,-84]],2.6); }); }
function shot5(t,tc){ const l=t-T.s5, u=sine(prog(tc-T.s5,.35,7.1)); // world 1080x2300; opens on the same moon, then tilts down and pulls back
  const z=lerp(1.2,1,u), mw=[540,470], cx=540, y0=470+(960-452*1.03)/1.2-22, cy=lerp(y0,1130,u);
  const par=d=>(cy-1130)*d;
  cam(cx,cy,z,()=>{ const k=g.createLinearGradient(0,0,0,1700); k.addColorStop(0,'#20264A'); k.addColorStop(.45,C.navy); k.addColorStop(1,'#56638F'); g.fillStyle=k; g.fillRect(-200,-300,1500,2800); wash(-200,-300,1500,2800,.5);
    g.save(); g.translate(0,par(.62)); stars(-100,-40,1280,1250,105,t); g.restore(); g.save(); { // moon picks up exactly where the split-screen left it
      const c4=lerp(985,935,sine(prog(tc-T.s4,-1,2*BAR+1))), my=cy+(lerp(960+(MOON4[1]-c4)*1.033,300,u)-960)/z, mr=lerp(MOON4[2]*1.033,98,u)/z; moon(540,my,mr); glow(540,my,150,'#FFF4D6',.3); } g.translate(0,par(.62));
    for(const [x,y,w,s] of [[120,330,300,9],[830,560,360,-7],[300,800,420,6]]) { const X=x+s*l; g.save(); g.globalAlpha=.5; seed(5200+x); sh([[X-w*.6,y+16],[X-w*.36,y-12],[X-w*.12,y-26],[X+w*.12,y-14],[X+w*.34,y-22],[X+w*.62,y+14],[X+w*.2,y+22],[X-w*.2,y+20]],{f:'#7583AE',w:0}); g.restore(); } g.restore();
    g.save(); g.translate(0,par(.4)); [[-60,1190,170,0],[110,1090,120,1],[230,1220,170,2],[400,1130,110,3],[510,1240,150,4],[660,1080,130,5],[790,1190,150,6],[940,1120,220,7]].forEach(([x,y,w,s])=>building(x,y,w,1400,'#4A5784',s,'#39446F',{w:3,cw:30,ch:44,ww:1.4,dark:1})); INK='#39446F'; ln([[165,1090],[165,1010]],4); g.restore();
    glow(540,1330,900,'#7C89B8',.22);
    g.save(); g.translate(0,par(.2)); [[-80,1390,260,11],[180,1320,190,12],[370,1450,230,13],[840,1300,320,14]].forEach(([x,y,w,s])=>building(x,y,w,1400,'#3B4672',s,'#272D52',{cap:1,w:3.6,cw:40,ch:58,ww:1.8,dark:1})); INK='#272D52'; tank(275,1312,.85,'#3B4672'); ln([[940,1290],[940,1200]],4); ln([[915,1222],[965,1222]],4); g.restore();
    // his building
    const wx=640,wy=1590,ww=272,wh=312; building(520,1440,700,1300,'#2F3863',21,'#1B2042',{cap:1,cw:92,ch:150,ww:3,dark:1,skip:[wx-60,wx+ww+30,wy-70,wy+wh+30]}); INK='#1B2042'; tank(950,1428,1.1,'#2F3863'); ln([[610,1428],[610,1310]],5); ln([[580,1335],[640,1335]],4); ln([[588,1360],[632,1360]],4);
    seed(5600); at(738,1428,.62,()=>{ const s=Math.sin(l*1.3)*14; ln([[34,-8],[74,-10],[86,-40],[74+s,-70]],11,'#1B2042'); sh([[-34,0,1],[-30,-52],[-44,-84],[-42,-116,1],[-26,-100],[-8,-100],[6,-118,1],[10,-82],[34,-40],[40,0,1]],{f:'#1B2042',w:3}); });
    building(-120,1620,560,1200,'#29315A',22,'#1B2042',{cap:1,cw:86,ch:130,ww:3,dark:1}); INK='#1B2042';
    glow(wx+ww/2,wy+wh/2,520,'#C77F3A',.5); INK='#1B2042'; seed(5700); rect(wx-20,wy-20,ww+40,wh+40,{f:'#7C6A74',w:5});
    rect(wx,wy,ww,wh,{f:C.lamp,w:4.4,clip(){ g.fillStyle='#E9B451'; g.fillRect(wx,wy,ww,wh); glow(wx+50,wy+60,260,'#FFF0B8',.8);
      g.save(); g.translate(wx+176,wy+20); g.scale(.36,.36); shelf(0,0,330,3,200,3); g.restore(); glow(wx+230,wy+80,120,C.lamp,.5,'multiply');
      at(wx+120,wy+214,.66,()=>character(BOY,{t,breath:breath(t),wrap:2,tx:-.6,ty:-.9,tilt:-.07,smile:.8,blink:blinkAt(l,[3.4,5.8])})); INK='#1B2042'; }});
    seed(5800); INK='#1B2042'; rect(wx+ww/2-4+60,wy,9,wh,{f:'#7C6A74',w:3}); rrect(wx-44,wy+wh+16,ww+88,28,7,{f:'#8E7B82',w:4.6}); glow(wx+ww/2,wy+wh/2,360,'#E79B45',.26);
  }); night(.35,'#1B2042'); }

// ---- frame -------------------------------------------------------------------
let CTX;
function init(cv){ cv.width=W; cv.height=H; CTX=g=cv.getContext('2d'); initTextures(); }
function render(f){ const tc=f/FPS, t=Math.floor(tc*12+1e-6)/12; BOIL=Math.floor(tc*8+1e-6)%6; g=CTX; g.setTransform(1,0,0,1,0,0); g.globalAlpha=1; g.globalCompositeOperation='source-over';
  const x=.9; // camera on ones, drawings on twos, line boil on threes
  if(tc<T.s2) shot1(t,tc); else if(tc<T.s3) shot2(t,tc); else {
    if(tc<T.s3+1.2) shot2(Math.min(t,T.s3+1.2),tc);
    if(tc<T.s5+x/2) split(t,tc);
    const m=ez(tc,T.s5-x/2,T.s5+x/2); if(m>0){ if(m<1){ const c=mk(W,H),k=g; g=c.getContext('2d'); shot5(t,tc); g=k; g.globalAlpha=m; g.drawImage(c,0,0); g.globalAlpha=1; } else shot5(t,tc); } }
  g.setTransform(1,0,0,1,0,0); g.globalAlpha=1; const n=Math.floor(tc*8+1e-6);
  g.save(); g.globalCompositeOperation='overlay'; g.globalAlpha=.62; g.fillStyle=g.createPattern(TEX.paper[n%4],'repeat'); g.translate(Math.floor(hash(n)*512)-512,Math.floor(hash(n+.5)*512)-512); g.fillRect(0,0,W+512,H+512); g.restore();
  const fd=Math.max(.8*(1-ez(tc,0,.8)), ez(tc,38.1,38.95)); if(fd>0){ g.fillStyle=rgba('#1B2042',fd); g.fillRect(0,0,W,H); } }
