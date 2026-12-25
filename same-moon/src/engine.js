// Hand-drawn 2D engine: wobbly pencil ribbons, gouache fills, paper grain.
const W = 1080, H = 1920, FPS = 24, DUR = 39;
const C = { pink:'#E8B9B5', rust:'#D9735A', sage:'#9BAA7E', slate:'#4E5F82', navy:'#2B3157', lamp:'#F2C14E',
  cream:'#F7EBD6', blanket:'#BCD6EA', wood:'#A8735A', inkG:'#4A2B2A', inkB:'#221E38' };
let g;                 // current 2D context
let BOIL = 0;          // line-boil index (redrawn "on threes")
let SEED = 1;          // running seed, reset per group
const seed = n => { SEED = n; };
const clamp = (x,a=0,b=1) => Math.max(a, Math.min(b, x));
const lerp = (a,b,u) => a + (b-a)*u;
const prog = (t,a,b) => clamp((t-a)/(b-a));
const sine = u => .5 - .5*Math.cos(Math.PI*clamp(u));
const cubic = u => { u = clamp(u); return u<.5 ? 4*u*u*u : 1-Math.pow(-2*u+2,3)/2; };
const outC = u => 1-Math.pow(1-clamp(u),3);
const ez = (t,a,b) => sine(prog(t,a,b));
const hash = n => { const s = Math.sin(n*127.1+311.7)*43758.5453; return s-Math.floor(s); };
const noise = (x,s) => { const i=Math.floor(x), f=x-i, u=f*f*(3-2*f); return lerp(hash(i+s*57.3),hash(i+1+s*57.3),u)*2-1; };
const mix = (a,b,u) => { const p=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)); const A=p(a),B=p(b);
  return '#'+A.map((v,i)=>Math.round(lerp(v,B[i],u)).toString(16).padStart(2,'0')).join(''); };
const rgba = (h,a) => `rgba(${[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)).join(',')},${a})`;

// ---- textures -------------------------------------------------------------
const mk = (w,h) => { const c=document.createElement('canvas'); c.width=w; c.height=h; return c; };
const TEX = {};
function pnoise(N, cell, s) { // periodic value noise
  const n=N/cell, v=new Float32Array(n*n); for(let i=0;i<n*n;i++) v[i]=hash(i*1.37+s*911);
  return (x,y)=>{ const X=x/cell,Y=y/cell,i=Math.floor(X),j=Math.floor(Y),a=X-i,b=Y-j,u=a*a*(3-2*a),w=b*b*(3-2*b),q=(p,r)=>v[((r%n+n)%n)*n+((p%n+n)%n)];
    return lerp(lerp(q(i,j),q(i+1,j),u),lerp(q(i,j+1),q(i+1,j+1),u),w); };
}
function initTextures() {
  const N=512; let c=mk(N,N), x=c.getContext('2d'), d=x.createImageData(N,N);
  const a=pnoise(N,128,1), b=pnoise(N,32,2), e=pnoise(N,8,3);
  for(let j=0;j<N;j++)for(let i=0;i<N;i++){ // gouache mottling + dry-brush speckle
    let v=(a(i,j)-.5)*.9+(b(i+j*.3,j)-.5)*.6+(e(i*.4,j)-.5)*.45+(Math.random()-.5)*.55;
    const k=(j*N+i)*4, w=v>0?255:40; d.data[k]=w; d.data[k+1]=v>0?w:26; d.data[k+2]=v>0?w:52; d.data[k+3]=Math.min(70,Math.abs(v)*(v>0?62:58)); }
  x.putImageData(d,0,0); TEX.gouache=c;
  TEX.paper=[0,1,2,3].map(s=>{ const c=mk(N,N),x=c.getContext('2d'),d=x.createImageData(N,N),f=pnoise(N,4,s+20),h=pnoise(N,2,s+31);
    for(let j=0;j<N;j++)for(let i=0;i<N;i++){ const v=128+(f(i,j)-.5)*34+(h(i,j)-.5)*46+(Math.random()-.5)*46,k=(j*N+i)*4;
      d.data[k]=d.data[k+1]=d.data[k+2]=v; d.data[k+3]=255; } x.putImageData(d,0,0); return c; });
  TEX.pencil={};
}
function pencil(col) { // ink colour with graphite tooth
  if(!TEX.pencil[col]) { const N=128,c=mk(N,N),x=c.getContext('2d'),d=x.createImageData(N,N),[r,gg,b]=[1,3,5].map(i=>parseInt(col.slice(i,i+2),16));
    for(let k=0;k<N*N*4;k+=4){ d.data[k]=r; d.data[k+1]=gg; d.data[k+2]=b; d.data[k+3]=Math.random()<.13?120+Math.random()*60:215+Math.random()*40; }
    x.putImageData(d,0,0); TEX.pencil[col]=c; }
  return g.createPattern(TEX.pencil[col],'repeat');
}

// ---- geometry --------------------------------------------------------------
// points: [x,y] smooth, [x,y,1] corner
function curve(p, closed) {
  const n=p.length, out=[], m=closed?n:n-1, at=i=>closed?p[(i+n)%n]:p[clamp(i,0,n-1)];
  for(let i=0;i<m;i++){ const p1=at(i),p2=at(i+1),p0=p1[2]?p1:at(i-1),p3=p2[2]?p2:at(i+2);
    const L=Math.hypot(p2[0]-p1[0],p2[1]-p1[1]), k=Math.max(2,Math.min(26,Math.ceil(L/6)));
    for(let j=0;j<k;j++){ const u=j/k,u2=u*u,u3=u2*u; out.push([0,1].map(q=>.5*(2*p1[q]+(p2[q]-p0[q])*u+(2*p0[q]-5*p1[q]+4*p2[q]-p3[q])*u2+(3*p1[q]-p0[q]-3*p2[q]+p3[q])*u3))); } }
  if(!closed) out.push(p[n-1].slice(0,2)); return out;
}
function wobble(q, s, amp) { let L=0; return q.map((p,i)=>{ if(i) L+=Math.hypot(p[0]-q[i-1][0],p[1]-q[i-1][1]);
  const b=s*7+BOIL*13; return [p[0]+amp*(noise(L/38,s)*1.1+noise(L/22,b)*.45), p[1]+amp*(noise(L/38,s+99)*1.1+noise(L/22,b+5)*.45)]; }); }
function trace(q, closed) { g.beginPath(); q.forEach((p,i)=>i?g.lineTo(p[0],p[1]):g.moveTo(p[0],p[1])); if(closed) g.closePath(); }
function ribbon(q, w, col, closed, s) { // variable-width pencil line
  const n=q.length; if(n<2) return; const A=[],B=[]; let L=0;
  for(let i=0;i<n;i++){ const a=closed?q[(i-1+n)%n]:q[Math.max(0,i-1)], b=closed?q[(i+1)%n]:q[Math.min(n-1,i+1)];
    let dx=b[0]-a[0],dy=b[1]-a[1],l=Math.hypot(dx,dy)||1; dx/=l; dy/=l; if(i) L+=Math.hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1]);
    let k=w*.5*(.82+.34*noise(L/45,s+3)); if(!closed){ const e=Math.min(i,n-1-i)/Math.max(1,Math.min(7,n/2)); k*=.35+.65*Math.min(1,e); }
    A.push([q[i][0]-dy*k,q[i][1]+dx*k]); B.push([q[i][0]+dy*k,q[i][1]-dx*k]); }
  g.fillStyle=pencil(col); g.beginPath();
  for(let i=0;i<(closed?n:n-1);i++){ const j=(i+1)%n; g.moveTo(A[i][0],A[i][1]); g.lineTo(A[j][0],A[j][1]); g.lineTo(B[j][0],B[j][1]); g.lineTo(B[i][0],B[i][1]); g.closePath(); }
  g.fill('nonzero');
}
let INK = C.inkG, AMP = 1.1;
// sh: the one drawing primitive. f fill, w line width, c ink, open, raw (already sampled), clip(fn) paints inside
function sh(p, o={}) {
  const s=o.seed||SEED++, closed=!o.open, q=wobble(o.raw?p:curve(p,closed),s,o.amp===undefined?AMP:o.amp);
  if(o.f){ trace(q,closed); g.fillStyle=o.f; g.fill(); if(o.tex!==0){ g.save(); g.globalAlpha*=o.tex||1; g.fillStyle=g.createPattern(TEX.gouache,'repeat'); g.fill(); g.restore(); } }
  if(o.clip){ g.save(); trace(q,closed); g.clip(); o.clip(); g.restore(); }
  if(o.w!==0) ribbon(q,o.w||4,o.c||INK,closed,s);
  return q;
}
const ln = (p,w=3,c,o={}) => sh(p,{open:1,w,c,...o});
const rect = (x,y,w,h,o) => sh([[x,y,1],[x+w,y,1],[x+w,y+h,1],[x,y+h,1]],o);
const rrect = (x,y,w,h,r,o) => { const p=[], c=[[x+w-r,y+r,-90],[x+w-r,y+h-r,0],[x+r,y+h-r,90],[x+r,y+r,180]];
  c.forEach(([a,b,d],k)=>{ for(let i=0;i<=8;i++){ const t=(d+i*11.25)*Math.PI/180; p.push([a+r*Math.cos(t),b+r*Math.sin(t)]); } const n=c[(k+1)%4], e=p[p.length-1], t=n[2]*Math.PI/180, f=[n[0]+r*Math.cos(t),n[1]+r*Math.sin(t)], m=Math.ceil(Math.hypot(f[0]-e[0],f[1]-e[1])/14); for(let i=1;i<m;i++) p.push([lerp(e[0],f[0],i/m),lerp(e[1],f[1],i/m)]); });
  return sh(p,{raw:1,...o}); };
const el = (x,y,a,b,o) => sh(Array.from({length:10},(_,i)=>[x+a*Math.cos(i*Math.PI/5),y+b*Math.sin(i*Math.PI/5)]),o);
function limb(a,b,c,w0,w1,w2,o={}) { // tapered tube through 3 points: swept circles, open at the start so it melts into the body
  const N=22, sd=o.seed||SEED++, cx=2*b[0]-(a[0]+c[0])/2, cy=2*b[1]-(a[1]+c[1])/2, w=o.w||4, P=[];
  for(let i=0;i<=N;i++){ const u=i/N,v=1-u; P.push([v*v*a[0]+2*u*v*cx+u*u*c[0], v*v*a[1]+2*u*v*cy+u*u*c[1], (u<.5?lerp(w0,w1,sine(u*2)):lerp(w1,w2,sine(u*2-1)))/2+noise(u*5,sd)*1.6+noise(u*8,sd+BOIL*13)*.5]); }
  const path=k=>{ const z=new Path2D(); P.forEach(([x,y,r],i)=>{ const R=r+k(i); z.moveTo(x+R,y); z.arc(x,y,R,0,7); if(i){ const [X,Y,q]=P[i-1],Q=q+k(i-1); let dx=x-X,dy=y-Y,l=Math.hypot(dx,dy)||1; dx/=l; dy/=l;
    z.moveTo(X-dy*Q,Y+dx*Q); z.lineTo(X+dy*Q,Y-dx*Q); z.lineTo(x+dy*R,y-dx*R); z.lineTo(x-dy*R,y+dx*R); z.closePath(); } }); return z; };
  const cap=o.cap?0:3; g.fillStyle=pencil(o.c||INK); g.fill(path(i=>w*(.42+.16*noise(i*.6,sd+3))));
  const f=path(i=>-w/2+(i<cap?w*1.15*(1-i/cap):0)); g.fillStyle=o.f; g.fill(f); if(o.tex!==0){ g.fillStyle=g.createPattern(TEX.gouache,'repeat'); g.fill(f); }
  if(o.clip){ g.save(); g.clip(f); o.clip(); g.restore(); } }
function glow(x,y,r,col,a,mode='screen') { g.save(); g.globalCompositeOperation=mode; const k=g.createRadialGradient(x,y,0,x,y,r);
  k.addColorStop(0,rgba(col,a)); k.addColorStop(.35,rgba(col,a*.5)); k.addColorStop(1,rgba(col,0)); g.fillStyle=k; g.fillRect(x-r,y-r,2*r,2*r); g.restore(); }
function at(x,y,s,fn,rot=0){ g.save(); g.translate(x,y); g.rotate(rot); g.scale(s,Math.abs(s)); fn(); g.restore(); }
function cam(cx,cy,z,fn){ g.save(); g.translate(W/2,H/2); g.scale(z,z); g.translate(-cx,-cy); fn(); g.restore(); }
