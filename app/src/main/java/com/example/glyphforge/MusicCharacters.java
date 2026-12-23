package com.example.glyphforge;

/** Pose-based characters. Keep in step with assets/characters.js. */
final class MusicCharacters {
static int[] cat(float[] bands,float rms,float beat,float time,float sens,float br){
 int[] out=new int[169];double t=time,s=sens;
 double low=d((bands[0]+(double)bands[1])*.55*s),mid=d((bands[2]+(double)bands[3]+bands[4])*.5*s),high=d((bands[5]+(double)bands[6]+bands[7])*.7*s),vol=d(rms*s);
 boolean on=rms>=.02f,hit=on&&beat>.55f;int step=on?(int)Math.floor(t*2)%4:1,jump=hit?1:0;
 int tilt=on&&!hit&&mid>.2?(int)Math.round(Math.sin(t*3.14159)):0;double body=on?.45+.45*vol:.2;
 int hx=2+tilt,hy=2-jump;double ear=body+.45*high;
 head(out,hx,hy,br,0,0,ear);head(out,hx,hy,br,8,0,ear);head(out,hx,hy,br,0,1,body);head(out,hx,hy,br,1,1,ear*.7);head(out,hx,hy,br,7,1,ear*.7);head(out,hx,hy,br,8,1,body);
 for(int x=2;x<=6;x++)head(out,hx,hy,br,x,2,body);head(out,hx,hy,br,1,2,body);head(out,hx,hy,br,7,2,body);
 for(int y=3;y<=5;y++){head(out,hx,hy,br,0,y,body);head(out,hx,hy,br,8,y,body);}for(int x=1;x<=7;x++)head(out,hx,hy,br,x,6,body);
 boolean blink=!on||(high<.15&&(int)Math.floor(t*4)%12==11);double eye=on?d(.65+.35*high):.12;
 for(int x:new int[]{2,6}){head(out,hx,hy,br,x,3,eye);if(blink)head(out,hx,hy,br,x+(x<4?1:-1),3,eye);else if(hit)head(out,hx,hy,br,x,2,1);}
 head(out,hx,hy,br,4,4,on?d(.3+.6*mid):.12);
 if(on&&mid>.35){head(out,hx,hy,br,4,5,mid);if(mid>.7){head(out,hx,hy,br,3,5,.45);head(out,hx,hy,br,5,5,.45);}}
 if(on&&high>.2){int w=(int)Math.floor(t*6)%2;int[][] q={{-2,3+w},{-1,4},{9,4},{10,3+w}};for(int[] a:q)head(out,hx,hy,br,a[0],a[1],high*.7);}
 boolean paw=on&&low>.35,both=paw&&hit&&low>.65,left=both||(paw&&step==0),right=both||(paw&&step==2);
 for(int y=9;y<=11;y++){dot(out,br,4,y,body*.8);dot(out,br,8,y,body*.8);}dot(out,br,6,10,body*.35);dot(out,br,6,11,body*.35);
 dot(out,br,5,11,body);dot(out,br,7,11,body);
 double lift=d(.55+.45*low);
 if(left){dot(out,br,3,10,body);dot(out,br,2,9,lift);dot(out,br,1,8,lift);dot(out,br,1,7,lift);}else dot(out,br,3,11,body);
 if(right){dot(out,br,9,9,body);dot(out,br,10,8,lift);dot(out,br,11,7,lift);dot(out,br,11,6,lift);}
 double sway=on?Math.sin(t*3.14159)*d(.3+high):0,tail=body*.8+.2*high;
 dot(out,br,9,11,tail);dot(out,br,10,10,tail);dot(out,br,10,9,tail);
 double tip=9-sway;int y0=(int)Math.floor(tip);double f=tip-y0;dot(out,br,11,y0,tail*(1-f));dot(out,br,11,y0+1,tail*f);
 return out;}
static double d(double x){return Math.max(0,Math.min(1,x));}
static void dot(int[] o,float br,int x,int y,double v){if(GlyphMatrixGeometry.active(x,y))o[y*13+x]=Math.max(o[y*13+x],(int)Math.round(255*d(v*br)));}
static void head(int[] o,int hx,int hy,float br,int x,int y,double v){dot(o,br,hx+x,hy+y,v);}
static String art(String m){switch(m){case "owl":return "s:31 91 32 42 52 62 72 82 92 33 93 34 94 35 95 36 96 37 97 38 98 39 99 4a 5a 6a 7a 8a|h:44 84;43 45 34 54 44 83 85 74 94 84;34 44 54 74 84 94|m:65 66;65 55 75 67|l:27 28 29 a7 a8 a9;26 15 04 a6 b5 c4|b:4b 8b;3b 9b";case "frog":return "s:32 42 23 53 24 54 35 45 82 92 73 a3 74 a4 85 95 64 15 b5 16 b6 27 a7 38 48 58 68 78 88 98|h:33 83;43 93|m:46 56 66 76 86;46 86 57 67 77|l:29 19 1a a9 b9 ba;29 1a 2b a9 ba ab|b:;59 69 79";case "rabbit":return "h:40 41 42 43 80 81 82 83;21 31 42 43 80 81 82 83;40 41 42 43 a1 91 82 83|s:44 54 64 74 84 35 95 36 96 37 97 48 58 68 78 88|h:56 76;55 56 75 76|m:67;67 57 77|l:49 89 4a 8a 4b 5b 6b 7b 8b;39 28 99 a8 4a 8a 4b 5b 6b 7b 8b";case "fish":return "s:54 64 74 84 45 95 46 a6 47 97 58 68 78 88|l:36 25 14 15 16 17 18 27;36 26 15 16 17 27|h:86;|m:63 73 69 79;53 63 59 6a|b:b4;b2 a1";case "crab":return "s:46 56 66 76 86 37 97 38 98 49 59 69 79 89|h:54 74 55 75;53 73 54 74 55 75|l:27 16 14 25 a7 b6 b4 a5;27 17 06 08 a7 b7 c6 c8|m:3a 2b 5a 5b 7a 7b 9a ab;2a 1a 4a 4b 8a 8b aa ba|b:;58 68 78";case "duck":return "s:41 51 61 32 72 33 73 34 74 45 75 76 86 97 a8 a9 9a 8b 7b 6b 5b 4b 3a 29 28 37 46|h:53;53 52|m:24 14 23;23 13 25 15|l:58 68 78 88 69 79;58 67 77 87 96|h:a7 b6;a7 b8|b:5c 7c;4c 8c";case "snake":return "s:3a 4b 5b 6b 7b 8a 99 88 78 68 58 47|m:56 65 64 53 73 52 72 61;46 45 54 43 63 42 62 51;56 65 64 53 73 52 72 61;56 75 74 63 83 62 82 71|m:62;52;62;72|b:;50 70|l:29 28;2a 19";case "chameleon":return "s:37 46 55 65 75 84 83 93 a3 b4 c5 b6 a6 96 87 77 67 57 47 5a 6a 7a 8a 9a|h:95;94;a5|m:28 19 1a 2b 3b 4a 49 39;27 18 19 2a 3a 4a 49 39|b:;c6 c7 c8|l:58 59 88 89;58 69 88 79|h:56;66;76";case "dancer":return "s:50 60 70 51 71 52 62 72 63 64 65 66 67 68|h:61|m:54 45 36 74 85 96;54 43 32 74 85 96;54 44 34 74 84 94;54 45 36 74 83 92|l:58 59 5a 5b 78 79 7a 7b;58 49 3a 3b 78 79 7a 7b;58 59 5a 5b 78 79 7a 7b;58 59 5a 5b 78 89 9a 9b";default:return null;}}
static int[] sprite(String[] rec,float[] bands,float rms,float beat,float time,float sens,float br){
 int[] out=new int[169];double t=time,s=sens;
 double low=d((bands[0]+(double)bands[1])*.55*s),mid=d((bands[2]+(double)bands[3]+bands[4])*.5*s),high=d((bands[5]+(double)bands[6]+bands[7])*.7*s),vol=d(rms*s);
 boolean on=rms>=.02f;
 int step=on&&low>.3?(int)Math.round(Math.sin(t*3.14159)):0,sway=on&&mid>.3?(int)Math.round(Math.sin(t*6.28318)):0,blink=on&&high>.3?(int)Math.round(Math.sin(t*12.56636)):0,jump=on&&beat>.65f?1:0;
 for(int y=1;y<=11;y++)for(int x=1;x<=11;x++){
  int sy=(y-1)*7/11,sx=(x-1)*7/11;if(rec[sy+1].charAt(sx)=='.')continue;
  double region=sy<=2?high:sy>=5?low:mid;int dx=0,dy=-jump;
  if("faces".equals(rec[0])){if(sy>=2&&sy<=4&&sx>=1&&sx<=5){dx=sy==4?sway:0;dy+=sy<=3?blink:0;}else dy=0;}
  else if("scenes".equals(rec[0])){dx=sy>=3?sway:0;dy+=sy<=2?blink:0;}
  else{if(sy>=5)dx=sx<3?-step:step;else if(sy<=2)dy+=blink;else dx=sway;}
  double v=on?.26+.35*vol+.32*region+.07*beat:.2;
  dot(out,br,x+dx,y+dy,v);
 }
 return out;
}
static int[] render(String mode,float[] bands,float rms,float beat,float time,float sens,float br){
 if("cat".equals(mode))return cat(bands,rms,beat,time,sens,br);
 String[] extra=CharacterCatalog.get(mode);if(extra!=null)return sprite(extra,bands,rms,beat,time,sens,br);
 String a=art(mode);if(a==null)return null;int[] out=new int[169];double t=time,s=sens;
 boolean on=rms>=.02f,hit=on&&beat>.55f;double vol=d(rms*s),low=d((bands[0]+(double)bands[1])*.55*s),mid=d((bands[2]+(double)bands[3]+bands[4])*.5*s),high=d((bands[5]+(double)bands[6]+bands[7])*.7*s);
 for(String part:a.split("\\|")){char ch=part.charAt(0);String[] f=part.substring(2).split(";",-1);
  double lv=ch=='s'?vol:ch=='b'?(hit?1:0):ch=='l'?low:ch=='m'?mid:high;
  int k=!on?0:ch=='b'?(hit?1:0):lv>.3?(int)Math.floor(t*(ch=='h'?4:2))%f.length:0;
  int v=(int)Math.round(255*d((on?(ch=='s'?.3+.35*vol:.5+.2*vol+.3*lv):.2)*br));
  for(String p:f[k].split(" ")){if(p.isEmpty())continue;int x=Character.digit(p.charAt(0),13),y=Character.digit(p.charAt(1),13);if(GlyphMatrixGeometry.active(x,y)){int i=y*13+x;out[i]=Math.max(out[i],v);}}}
 return out;}
}
