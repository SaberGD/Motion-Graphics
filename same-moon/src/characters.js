// Character rigs. Origin = base of neck. Head centre at (0,-150), seat at y~470.
const GIRL = { skin:'#F7D3BF', skinD:'#E9AE98', hair:'#7A4B36', hairD:'#5E3729', cloth:C.rust, clothD:'#B9553F', pants:'#F3E3CC', ink:C.inkG };
const BOY  = { boy:1, skin:'#F1C9AE', skinD:'#D99E86', hair:'#3A2C3C', hairD:'#271D2E', cloth:C.sage, clothD:'#7C8B62', pants:'#6C7694', ink:C.inkB };

function blinkAt(t, times){ let b=0; for(const x of times){ const d=Math.abs(t-x); if(d<.13) b=Math.max(b,1-d/.13); } return b; }
const breath = (t,ph=0) => Math.sin((t/3.4286+ph)*2*Math.PI);   // one breath per bar

function face(K, s) {
  const ox=(s.tx||0)*17, oy=(s.ty||0)*11, ink=K.ink;
  sh([[-82,-20],[-84,26],[-70,64],[-34,89],[0,94],[34,89],[70,64],[84,26],[82,-20],[60,-78],[0,-102],[-60,-78]],{f:K.skin,w:4.4,clip(){
    if(s.glow) glow(ox,120,170,'#CFE3FF',.55*s.glow);
    glow(-90,-40,90,'#C98A8A',.16,'multiply');
  }});
  for(const k of [-1,1]) { // blush
    const x=k*50+ox*.8, y=36+oy; g.save(); g.translate(x,y); g.scale(1.25,.85); glow(0,0,31,'#E8604F',.85,'multiply'); g.restore();
    for(let i=-1;i<2;i++) ln([[x+i*9+3,y-6],[x+i*9-3,y+6]],2,'#D9735A');
  }
  const ey=8+oy;
  for(const k of [-1,1]) { const x=k*34+ox;
    if(s.happy>.5) ln([[x-12,ey+4],[x,ey-7],[x+12,ey+4]],4.6,ink);
    else if((s.blink||0)>.55) ln([[x-11,ey],[x,ey+5],[x+11,ey]],4.4,ink);
    else { el(x,ey,7,9.5*(1-.6*(s.blink||0)),{f:ink,w:1,tex:0,amp:.4}); g.fillStyle='rgba(255,255,255,.9)'; g.beginPath(); g.arc(x+2.4+(s.tx||0)*1.5,ey-3.4,2.3,0,7); g.fill();
      if(!K.boy) ln([[x+k*6,ey-6],[x+k*13,ey-11]],3,ink); }
    const by=-26+oy*1.2-(s.brow||0)*6; ln([[x-14*k,by+1],[x,by-5],[x+15*k,by+2]],K.boy?5:3.6,K.hairD);
  }
  ln([[ox*1.35-1,24+oy],[ox*1.35+6*(ox<0?-1:1),33+oy],[ox*1.35-2,36+oy]],3,ink);
  const mx=ox*1.15, my=55+oy, sm=s.smile===undefined?.6:s.smile, w=11+sm*9;
  if((s.open||0)>.15) sh([[mx-w,my-2,1],[mx,my+1],[mx+w,my-2,1],[mx+w*.55,my+13*s.open+2],[mx-w*.55,my+13*s.open+2]],{f:'#9A3B3B',w:3.4,c:ink,tex:0,clip(){ el(mx,my+15*s.open+3,w*.6,6,{f:'#E88A7D',w:0,tex:0}); }});
  else ln([[mx-w,my-sm*4],[mx,my+sm*5],[mx+w,my-sm*4]],3.8,ink);
  if(K.boy) { // round glasses
    for(const k of [-1,1]) { const x=k*36+ox; el(x,ey+1,28,28,{f:'rgba(255,255,255,.13)',tex:0,w:4.6,c:'#3B2E36',amp:.7});
      ln([[x-15,ey-10],[x-7,ey-18]],3,'#FFFFFF'); ln([[x+k*28,ey-2],[k*82,ey-8]],4,'#3B2E36'); }
    ln([[-8+ox,ey-2],[ox,ey-7],[8+ox,ey-2]],4.4,'#3B2E36');
  }
}

function wav(y,t,a){ return Math.sin(y/52+t*.9)*a*clamp((y+20)/200)*1; }
function hairBackG(K,t){ const m=(x,y,k)=>[x+wav(y,t+k,3.5),y];
  sh([[0,-126],[-66,-116],[-106,-62],[-108,0],m(-128,60,0),m(-112,112,0),m(-146,170,0),m(-126,226,0),m(-152,282,0),m(-116,336,0),m(-84,316,0),m(-60,346,0),[0,320],
    m(58,346,1),m(86,314,1),m(118,334,1),m(150,280,1),m(124,224,1),m(144,168,1),m(110,110,1),m(126,58,1),[108,0],[106,-62],[66,-116]],{f:K.hairD,w:4.6}); }
function hairFrontG(K,t){
  for(const k of [-1,1]) { const v=k<0?0:6, m=(x,y)=>[k*x+wav(y,t+k,3),y];
    sh([[12,-122,1],[k*44,-124],[k*92,-88],[k*106,-30],[k*98,24],m(122,78),m(102,130+v),m(128,186),m(104,238),m(118,292+v,1),m(84,262),m(76,214),m(92,162),m(72,112),m(88,60),[k*85,26],[k*78,-4],[k*56,-32],[12+k*17,-66],[12,-122,1]],
      {f:K.hair,w:4.4,clip(){ ln([[20,-112],[k*62,-88],[k*92,-30],[k*92,24],m(106,80),m(88,132),m(110,190),m(94,250)],3,K.hairD);
        ln([[14+k*6,-106],[14+k*28,-72],[k*70,-28],[k*88,22]],2.6,K.hairD); ln([[k*50,-108],[k*80,-80],[k*92,-46]],5,mix(K.hair,'#E9A06F',.45)); }});
  }
}
function hairB(K,front,t,s2){ const s=Math.sin(t*1.1)*1.2;
  if(!front) return sh([[-90,24],[-104,-30],[-86,-104],[0,-134],[86,-104],[104,-30],[90,24],[60,52],[-60,52]],{f:K.hairD,w:4});
  const y=(s2||0)*7, q=s; // fringe drops/lifts with the gaze
  sh([[-87,36,1],[-104,0],[-101,-46],[-124+q,-66],[-97,-88],[-80,-118],[-94+q,-140],[-48,-134],[-8,-140],[26+q,-164],[36,-138],[70,-126],[106+q,-124],[99,-90],[106,-54],[124+q,-34],[105,-14],[102,12],[88,36,1],
    [83,-2],[74,-34],[64,-17+y,1],[50,-50],[34,-34],[16,-19+y,1],[16,-40],[4,-60],[-14,-38],[-38,-15+y,1],[-40,-42],[-54,-30],[-73,-8+y,1],[-78,-22],[-87,36,1]],
    {f:K.hair,w:4.6,clip(){ const h=mix(K.hair,'#8F7F9E',.4); ln([[-70,-104],[-88,-70],[-92,-30]],4,h); ln([[-20,-120],[-36,-88],[-34,-60]],4,h); ln([[34,-122],[30,-90],[40,-60]],4,K.hairD); ln([[72,-100],[84,-66],[80,-30]],4,K.hairD); ln([[0,-128],[8,-96],[2,-66]],3,K.hairD); }}); }

function hand(K,x,y,r,grip){ at(x,y,1,()=>{ sh([[-17,-10],[-14,-22],[4,-25],[18,-16],[20,4],[12,20],[-8,21],[-19,8]],{f:K.skin,w:3.8});
  if(grip) for(let i=0;i<3;i++) ln([[-4,-13+i*11],[6,-11+i*11],[17,-13+i*11]],2.6,K.ink); },r); }
function arm(K,k,e,h,o={}){ // shoulder -> elbow -> wrist, sleeve with ribbed cuff
  const s=[k*96,64]; limb(s,e,h,o.w||88,82,56,{f:K.cloth,w:4.4,clip(){ if(!K.boy) knit(-330,-40,330,420,.45); glow(e[0]+k*20,e[1]+30,90,K.clothD,.55,'multiply'); }});
  const a=Math.atan2(h[1]-e[1],h[0]-e[0]); at(h[0],h[1],1,()=>{ rrect(-14,-29,26,58,9,{f:K.cloth,w:4}); for(let i=-1;i<2;i++) ln([[-8,i*14],[7,i*14]],2.4,K.clothD); },a); }
function knit(x0,y0,x1,y1,a){ g.save(); g.globalAlpha=a; g.strokeStyle='#A9472F'; g.lineWidth=2.6; g.lineCap='round'; g.beginPath();
  for(let x=x0;x<x1;x+=26) for(let y=y0;y<y1;y+=17){ const j=hash(x*3+y)*3; g.moveTo(x-7,y+j); g.quadraticCurveTo(x-3,y+8+j,x,y+10+j); g.quadraticCurveTo(x+3,y+8+j,x+7,y+j); } g.stroke(); g.restore(); }

function torso(K,b){ const k=1+b*.012;
  sh([[-40,-14],[-98,10],[-134*k,56],[-140*k,170],[-136,330],[0,352],[136,330],[140*k,170],[134*k,56],[98,10],[40,-14]],{f:K.cloth,w:4.6,clip(){
    if(!K.boy) knit(-150,0,150,350,.45); glow(0,370,210,K.clothD,.35,'multiply');
    if(K.boy){ sh([[-78,250],[-60,196],[60,196],[78,250],[84,330],[-84,330]],{f:K.cloth,w:4}); }
  }});
  if(K.boy){ sh([[-94,14],[-66,-36],[0,-52],[66,-36],[94,14],[52,46],[0,62],[-52,46]],{f:K.clothD,w:4.4}); }
  sh([[-27,-72],[27,-72],[31,2],[0,24],[-31,2]],{f:K.skin,w:4,clip(){ glow(0,-62,62,K.skinD,.95,'multiply'); }});
  if(K.boy){ sh([[-94,14,1],[-60,-24],[-32,-12],[0,40],[32,-12],[60,-24],[94,14,1],[56,56],[0,76],[-56,56]],{f:K.cloth,w:4.4});
    for(const s of [-1,1]){ ln([[s*24,56],[s*28,100],[s*23,142+b*2]],4.4,C.cream); el(s*23,146+b*2,4,7,{f:C.cream,w:2.4}); } }
  else sh([[-46,-10],[-34,-24],[-28,0],[0,16],[28,0],[34,-24],[46,-10],[36,24],[0,40],[-36,24]],{f:K.cloth,w:4.2,clip(){ for(let i=-5;i<6;i++) ln([[i*8,-20],[i*9,40]],2.2,K.clothD); }});
}
function legs(K){ // cross-legged
  for(const k of [-1,1]) el(k*52,486,40,20,{f:K.skin,w:4});
  for(const k of [1,-1]) { limb([k*70,372],[k*226,412],[k*-20,470],128,104,60,{f:K.pants,w:4.6,clip(){ glow(k*110,520,150,K.boy?'#3E4768':'#D9B08C',.6,'multiply'); }});
    ln([[k*170,392],[k*206,414],[k*214,442]],2.8); ln([[k*70,440],[k*128,436]],2.6); } }

// ---- the shared pale-blue blanket: one function, used unchanged for both characters ----
//  a nape, b collar, H hand, c lead mid, d lead bottom, e bottom outer, f, g outer, h shoulder
const BL = [
 [[60,360],[150,392],[205,430],[240,470],[240,540],[190,560],[140,520],[118,470],[88,410]],
 [[106,14],[186,-30],[296,-46],[312,140],[318,430],[240,452],[158,320],[136,200],[122,100]],
 [[58,-34],[58,56],[6,152],[-8,310],[-14,500],[262,488],[262,390],[206,186],[150,28]] ];
const BACK = [ [[0,400],[110,390],[200,420],[210,560]], [[0,-26],[150,-38],[296,-46],[318,440]], [[0,-52],[66,-46],[150,22],[236,470]] ];
const mixP=(A,p)=>{ const i=Math.min(1,Math.floor(p)),u=p-i; return A[i].map((q,j)=>[lerp(q[0],A[i+1][j][0],u),lerp(q[1],A[i+1][j][1],u)]); };
function blanketBack(p,b){ if(p<=0.02) return; const q=mixP(BACK,p), L=q.slice(1).map(([x,y])=>[-x,y]).reverse(), last=q[3];
  sh([...L.slice(0,1).map(v=>[...v,1]),...L.slice(1),[0,q[0][1]+b],...q.slice(1,3),[...last,1],[0,last[1]+16]],{f:'#93B4D0',w:4.4,clip(){ for(let i=-4;i<5;i++) ln([[i*34,q[0][1]+20],[i*48,220],[i*56,460]],3,'#7C9DBD'); }}); }
function flapPts(p,k,b){ const q=mixP(BL,p); const arc=p>1?Math.sin((p-1)*Math.PI):0;
  return q.map(([x,y],i)=>[k*(x*(1+b*.006)+(i==2?arc*18:0)), y-(i<3||i==8?b*2:0)+(i==2?arc*-26:0)]); }
function flap(p,k,b,ink){ const q=flapPts(p,k,b), [a,bb,Hh,c,d,e,f,gg,h]=q, out=[h,gg,f,e], led=[bb,Hh,c,d];
  const pt=(u,v)=>{ const s=v*3,i=Math.min(2,Math.floor(s)),w=s-i,A=[0,1].map(z=>lerp(out[i][z],out[i+1][z],w)),B=[0,1].map(z=>lerp(led[i][z],led[i+1][z],w)); return [lerp(A[0],B[0],u),lerp(A[1],B[1],u)]; };
  const sag=clamp(p-1), bot=[[lerp(d[0],e[0],.34),lerp(d[1],e[1],.34)+34*sag],[lerp(d[0],e[0],.7),lerp(d[1],e[1],.7)+30*sag]];
  sh([a,bb,[...Hh,1],c,[...d,1],...bot,[...e,sag>.6?0:1],f,gg,h],{f:C.blanket,w:4.8,c:ink,clip(){
    glow(e[0],e[1],230,'#7E9FC6',.5,'multiply');
    for(let i=0;i<4;i++)for(let j=0;j<7;j++){ const [x,y]=pt(.14+i*.2+(j%2)*.09,.05+j*.145),r=6.5; // little star stitches
      ln([[x-r,y],[x+r,y]],3.2,'#F4F8FB'); ln([[x,y-r],[x,y+r]],3.2,'#F4F8FB'); }
    for(const u of [.3,.62]) ln([pt(u,.12),pt(u-.06,.45),pt(u+.02,.85)],3.4,'#86A7C7');
    ln([a,bb,Hh],24,C.cream); ln([Hh,c,d],24,C.cream); ln([d,...bot,e],20,C.cream);  // cream hem
    const hem=curve([a,bb,[...Hh,1],c,d]); for(let i=3;i<hem.length-3;i+=5) ln([hem[i],hem[i+2]],2.8,'#D98F7C',{amp:.3});
  }}); return q; }

function character(K, s) {
  INK=K.ink; seed(K.boy?500:100);
  const t=s.t, b=s.breath||0, p=s.wrap||0, lift=-b*3.2-(s.snug||0)*4;
  const headAt=fn=>at(0,-140+lift+(s.snug||0)*16,1,fn,(s.tilt||0));
  blanketBack(p,b);
  seed(K.boy?560:160);
  headAt(()=>K.boy?hairB(K,0,t):hairBackG(K,t));
  if(s.legs&&!p) legs(K);
  seed(K.boy?600:200); torso(K,b);
  const ph=s.pose, early=p>0&&p<1.15, elb=k=>[k*lerp(204,158,clamp((p-1)*1.6)),lerp(112,206,clamp((p-1)*1.6))], fk=[1,-1].map(k=>({k,q:flapPts(clamp(p-(k<0?.0:.07),0,2),k,b)}));
  seed(700);
  if(ph==='phone'&&!p){ const y=(s.phoneY||0)+lift; for(const k of [-1,1]) arm(K,k,[k*158,232],[k*62,186+y]); }
  if(ph==='lap'&&!p) for(const k of [-1,1]) arm(K,k,[k*158,250],[k*60,352]);
  if(early) for(const {k,q} of fk) { const h=q[2]; if(p<.6) arm(K,k,[k*lerp(158,204,p),lerp(250,112,p)],[lerp(k*60,h[0]-k*14,Math.min(1,p*2.2)),lerp(352,h[1]+4,Math.min(1,p*2.2))]); }
  if(p>=.6&&p<1.98) for(const {k,q} of fk){ seed(760+k*20); arm(K,k,elb(k),[q[2][0]-k*lerp(20,6,clamp(p-1)),q[2][1]+8]); } // arm stays under the blanket as it closes
  seed(K.boy?800:300);
  headAt(()=>{ for(const k of [-1,1]) if(K.boy||k*(s.tx||0)<0||1) el(k*82-(s.tx||0)*7,12,13,18,{f:K.skin,w:4}); face(K,s); if(K.boy) hairB(K,1,t,s.ty); else hairFrontG(K,t); });
  if(p>0.02) for(const {k,q} of fk) { seed(900+k*40); flap(clamp(p-(k<0?0:.07),0,2),k,b,K.ink);
    if(p>=.6&&early) { const h=q[2]; g.save(); g.globalAlpha*=clamp((1.15-p)/.12); arm(K,k,elb(k),[h[0]-k*20,h[1]+8]); if(!K.boy&&k<0){ seed(330); headAt(()=>hairFrontG(K,t)); } g.restore(); }
    hand(K,q[2][0],q[2][1]+2,k*.2,1); }
  if(ph==='phone'&&!p){ const y=(s.phoneY||0)+lift; rrect(-47,82+y,94,176,16,{f:'#4C4660',w:4.6}); el(-24,106+y,8,8,{f:'#8E89A5',w:2.6}); el(-24,128+y,6,6,{f:'#8E89A5',w:2.4});
    hand(K,-50,184+y,.2,1); at(50,184+y,-1,()=>hand(K,0,0,.2,1)); if(s.glow) glow(0,60+y,170,'#CFE3FF',.38*s.glow); }
}
