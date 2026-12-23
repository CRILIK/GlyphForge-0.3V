/* Pose-based characters. Keep in step with MusicCharacters.java. */
window.GlyphCharacters=(()=>{
const art={cat:"pose",owl:"s:31 91 32 42 52 62 72 82 92 33 93 34 94 35 95 36 96 37 97 38 98 39 99 4a 5a 6a 7a 8a|h:44 84;43 45 34 54 44 83 85 74 94 84;34 44 54 74 84 94|m:65 66;65 55 75 67|l:27 28 29 a7 a8 a9;26 15 04 a6 b5 c4|b:4b 8b;3b 9b",frog:"s:32 42 23 53 24 54 35 45 82 92 73 a3 74 a4 85 95 64 15 b5 16 b6 27 a7 38 48 58 68 78 88 98|h:33 83;43 93|m:46 56 66 76 86;46 86 57 67 77|l:29 19 1a a9 b9 ba;29 1a 2b a9 ba ab|b:;59 69 79",rabbit:"h:40 41 42 43 80 81 82 83;21 31 42 43 80 81 82 83;40 41 42 43 a1 91 82 83|s:44 54 64 74 84 35 95 36 96 37 97 48 58 68 78 88|h:56 76;55 56 75 76|m:67;67 57 77|l:49 89 4a 8a 4b 5b 6b 7b 8b;39 28 99 a8 4a 8a 4b 5b 6b 7b 8b",fish:"s:54 64 74 84 45 95 46 a6 47 97 58 68 78 88|l:36 25 14 15 16 17 18 27;36 26 15 16 17 27|h:86;|m:63 73 69 79;53 63 59 6a|b:b4;b2 a1",crab:"s:46 56 66 76 86 37 97 38 98 49 59 69 79 89|h:54 74 55 75;53 73 54 74 55 75|l:27 16 14 25 a7 b6 b4 a5;27 17 06 08 a7 b7 c6 c8|m:3a 2b 5a 5b 7a 7b 9a ab;2a 1a 4a 4b 8a 8b aa ba|b:;58 68 78",duck:"s:41 51 61 32 72 33 73 34 74 45 75 76 86 97 a8 a9 9a 8b 7b 6b 5b 4b 3a 29 28 37 46|h:53;53 52|m:24 14 23;23 13 25 15|l:58 68 78 88 69 79;58 67 77 87 96|h:a7 b6;a7 b8|b:5c 7c;4c 8c",snake:"s:3a 4b 5b 6b 7b 8a 99 88 78 68 58 47|m:56 65 64 53 73 52 72 61;46 45 54 43 63 42 62 51;56 65 64 53 73 52 72 61;56 75 74 63 83 62 82 71|m:62;52;62;72|b:;50 70|l:29 28;2a 19",chameleon:"s:37 46 55 65 75 84 83 93 a3 b4 c5 b6 a6 96 87 77 67 57 47 5a 6a 7a 8a 9a|h:95;94;a5|m:28 19 1a 2b 3b 4a 49 39;27 18 19 2a 3a 4a 49 39|b:;c6 c7 c8|l:58 59 88 89;58 69 88 79|h:56;66;76",dancer:"s:50 60 70 51 71 52 62 72 63 64 65 66 67 68|h:61|m:54 45 36 74 85 96;54 43 32 74 85 96;54 44 34 74 84 94;54 45 36 74 83 92|l:58 59 5a 5b 78 79 7a 7b;58 49 3a 3b 78 79 7a 7b;58 59 5a 5b 78 79 7a 7b;58 59 5a 5b 78 89 9a 9b"};
function cat(bands,rms,beat,t,sens,br){
 const out=Array(169).fill(0),c=x=>Math.max(0,Math.min(1,x));
 const low=c((bands[0]+bands[1])*.55*sens),mid=c((bands[2]+bands[3]+bands[4])*.5*sens),high=c((bands[5]+bands[6]+bands[7])*.7*sens),vol=c(rms*sens);
 const on=rms>=.02,hit=on&&beat>.55,step=on?Math.floor(t*2)%4:1,jump=hit?1:0;
 const tilt=on&&!hit&&mid>.2?Math.round(Math.sin(t*3.14159)):0,body=on?.45+.45*vol:.2;
 function put(x,y,v){if((x-6)*(x-6)+(y-6)*(y-6)<=41)out[y*13+x]=Math.max(out[y*13+x],Math.round(255*c(v*br)));}
 const hx=2+tilt,hy=2-jump,head=(x,y,v)=>put(hx+x,hy+y,v);
 const ear=body+.45*high;head(0,0,ear);head(8,0,ear);head(0,1,body);head(1,1,ear*.7);head(7,1,ear*.7);head(8,1,body);
 for(let x=2;x<=6;x++)head(x,2,body);head(1,2,body);head(7,2,body);
 for(let y=3;y<=5;y++){head(0,y,body);head(8,y,body);}for(let x=1;x<=7;x++)head(x,6,body);
 const blink=!on||(high<.15&&Math.floor(t*4)%12===11),eye=on?c(.65+.35*high):.12;
 for(const x of [2,6]){head(x,3,eye);if(blink)head(x+(x<4?1:-1),3,eye);else if(hit)head(x,2,1);}
 head(4,4,on?c(.3+.6*mid):.12);
 if(on&&mid>.35){head(4,5,c(mid));if(mid>.7){head(3,5,.45);head(5,5,.45);}}
 if(on&&high>.2){const w=Math.floor(t*6)%2;for(const [x,y] of [[-2,3+w],[-1,4],[9,4],[10,3+w]])head(x,y,high*.7);}
 const paw=on&&low>.35,both=paw&&hit&&low>.65,left=both||(paw&&step===0),right=both||(paw&&step===2);
 for(let y=9;y<=11;y++){put(4,y,body*.8);put(8,y,body*.8);}put(6,10,body*.35);put(6,11,body*.35);
 for(const x of [5,7])put(x,11,body);
 const lift=c(.55+.45*low);
 if(left){put(3,10,body);put(2,9,lift);put(1,8,lift);put(1,7,lift);}else put(3,11,body);
 if(right){put(9,9,body);put(10,8,lift);put(11,7,lift);put(11,6,lift);}
 const sway=on?Math.sin(t*3.14159)*c(.3+high):0,tail=body*.8+.2*high;
 put(9,11,tail);put(10,10,tail);put(10,9,tail);
 const tip=9-sway,y0=Math.floor(tip),f=tip-y0;put(11,y0,tail*(1-f));put(11,y0+1,tail*f);
 return out;}
const extra=new Map(window.GlyphCatalog.map(p=>[p.id,p]));
function sprite(rec,bands,rms,beat,t,sens,br){
 const out=Array(169).fill(0),c=x=>Math.max(0,Math.min(1,x));
 const low=c((bands[0]+bands[1])*.55*sens),mid=c((bands[2]+bands[3]+bands[4])*.5*sens),high=c((bands[5]+bands[6]+bands[7])*.7*sens),vol=c(rms*sens),on=rms>=.02;
 const step=on&&low>.3?Math.round(Math.sin(t*3.14159)):0;
 const sway=on&&mid>.3?Math.round(Math.sin(t*6.28318)):0;
 const blink=on&&high>.3?Math.round(Math.sin(t*12.56636)):0;
 const jump=on&&beat>.65?1:0;
 for(let y=1;y<=11;y++)for(let x=1;x<=11;x++){
  const sy=Math.floor((y-1)*7/11),sx=Math.floor((x-1)*7/11);
  if(rec.rows[sy][sx]==='.')continue;
  const region=sy<=2?high:sy>=5?low:mid;
  let dx=0,dy=-jump;
  if(rec.category==='faces'){
   // Faces keep their silhouette; inner expressions move, not the whole face.
   if(sy>=2&&sy<=4&&sx>=1&&sx<=5){dx=sy===4?sway:0;dy+=sy<=3?blink:0;}
   else dy=0;
  }else if(rec.category==='scenes'){
   dx=sy>=3?sway:0;dy+=sy<=2?blink:0;
  }else{
   if(sy>=5)dx=(sx<3?-step:step);else if(sy<=2)dy+=blink;else dx=sway;
  }
  const X=x+dx,Y=y+dy;if(X<0||X>12||Y<0||Y>12||(X-6)**2+(Y-6)**2>41)continue;
  const v=on?.26+.35*vol+.32*region+.07*beat:.2;
  out[Y*13+X]=Math.max(out[Y*13+X],Math.round(255*c(v*br)));
 }
 return out;
}
function has(mode){return Object.hasOwn(art,mode)||extra.has(mode);}
function render(mode,bands,rms,beat,t,sens,br){
 if(extra.has(mode))return sprite(extra.get(mode),bands,rms,beat,t,sens,br);
 if(mode==='cat')return cat(bands,rms,beat,t,sens,br);
 const out=Array(169).fill(0),c=x=>Math.max(0,Math.min(1,x));if(!Object.hasOwn(art,mode))return out;
 const on=rms>=.02,hit=on&&beat>.55,vol=c(rms*sens),lv={s:vol,b:hit?1:0,l:c((bands[0]+bands[1])*.55*sens),m:c((bands[2]+bands[3]+bands[4])*.5*sens),h:c((bands[5]+bands[6]+bands[7])*.7*sens)};
 for(const part of art[mode].split('|')){const ch=part[0],f=part.slice(2).split(';');
  const k=!on?0:ch==='b'?(hit?1:0):lv[ch]>.3?Math.floor(t*(ch==='h'?4:2))%f.length:0;
  const v=Math.round(255*c((on?(ch==='s'?.3+.35*vol:.5+.2*vol+.3*lv[ch]):.2)*br));
  for(const p of f[k].split(' ')){if(!p)continue;const x=parseInt(p[0],13),y=parseInt(p[1],13);if((x-6)**2+(y-6)**2<=41){const i=y*13+x;out[i]=Math.max(out[i],v);}}}
 return out;}
return {render,art,has,ids:[...Object.keys(art),...extra.keys()]};})();
