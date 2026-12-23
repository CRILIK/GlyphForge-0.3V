package com.example.glyphforge;

import org.json.JSONArray;
import org.json.JSONObject;
import java.util.Arrays;

/** Pure, deterministic 13x13 renderer. UI and native output use the same 137-LED mask. */
public final class MusicFrameRenderer {
    private MusicFrameRenderer() {}
    public static final int SIZE = 13;
    public static final int LEDS = 137;
    public static boolean active(int x, int y) { int a=x-6,b=y-6;return x>=0&&x<13&&y>=0&&y<13&&a*a+b*b<=41; }
    public static float clamp(float x,float lo,float hi){return Math.max(lo,Math.min(hi,x));}
    public static final class Levels {
        public final float[] bands=new float[8];
        public float rms,beat;
    }
    // Shared frequency boundaries in Hz for both capture paths.
    private static final double[] EDGES={20,60,250,500,2000,4000,8000,12000,22050};
    private static int band(double hz){for(int i=0;i<8;i++)if(hz>=EDGES[i]&&hz<EDGES[i+1])return i;return -1;}
    public static Levels analyzeFft(byte[] fft){return analyzeFft(fft,44100);}
    public static Levels analyzeFft(byte[] fft,int sampleRate){
        Levels out=new Levels();if(fft==null||fft.length<16||sampleRate<=0)return out;
        double energy=0;
        for(int k=1;k<fft.length/2;k++){
            float mag=(float)Math.hypot(fft[2*k],fft[2*k+1])/175f;
            int b=band((double)k*sampleRate/fft.length);
            if(b>=0)out.bands[b]=Math.max(out.bands[b],clamp(mag,0,1));
            energy+=mag*mag;
        }
        out.rms=clamp((float)Math.sqrt(energy)*.65f,0,1);return out;
    }
    public static Levels analyzePcm(short[] pcm,int count,int sampleRate){
        Levels out=new Levels();if(pcm==null||count<256||count>pcm.length||sampleRate<=0)return out;
        int n=Math.min(2048,Integer.highestOneBit(count)),start=count-n;
        double[] re=new double[n],im=new double[n];double energy=0;
        for(int i=0;i<n;i++){double v=pcm[start+i]/32768d;energy+=v*v;re[i]=v*(.5-.5*Math.cos(2*Math.PI*i/(n-1)));}
        for(int i=1,k=0;i<n;i++){int bit=n>>1;while((k&bit)!=0){k^=bit;bit>>=1;}k^=bit;if(i<k){double tmp=re[i];re[i]=re[k];re[k]=tmp;}}
        for(int len=2;len<=n;len*=2){double a=-2*Math.PI/len,wr=Math.cos(a),wi=Math.sin(a);
            for(int i=0;i<n;i+=len){double r=1,q=0;for(int k=0;k<len/2;k++){int u=i+k,v=u+len/2;double tr=r*re[v]-q*im[v],ti=r*im[v]+q*re[v];re[v]=re[u]-tr;im[v]=im[u]-ti;re[u]+=tr;im[u]+=ti;double nr=r*wr-q*wi;q=r*wi+q*wr;r=nr;}}}
        for(int k=1;k<n/2;k++){int b=band((double)k*sampleRate/n);if(b>=0)out.bands[b]=Math.max(out.bands[b],clamp((float)(Math.hypot(re[k],im[k])*8/n),0,1));}
        out.rms=clamp((float)Math.sqrt(energy/n)*3,0,1);return out;
    }
    public static int[] render(String mode,Levels levels,int[] artwork,float time,float sensitivity,float brightness,float beat){
        int[] character=MusicCharacters.render(mode,levels.bands,levels.rms,beat,time,sensitivity,brightness);if(character!=null)return character;
        int[] p=new int[169];
        float vol=clamp(levels.rms*sensitivity,0,1), bass=clamp((levels.bands[0]+levels.bands[1])*0.55f*sensitivity,0,1);
        float onset=clamp(beat,0,1);
        for(int y=0;y<13;y++)for(int x=0;x<13;x++) {
            if(!active(x,y))continue;
            int i=y*13+x;float dx=x-6,dy=y-6,d=(float)Math.hypot(dx,dy),a=(float)Math.atan2(dy,dx);
            float v=0;
            switch(mode){
                case "bars":{
                    int band=Math.min(7,x*8/13);
                    float height=1+clamp(levels.bands[band]*sensitivity*2.6f,0,1)*11;
                    if(12-y<=height&&levels.bands[band]>.024f)v=.28f+levels.bands[band]*.85f;
                    break;}
                case "ring": {
                    float radius=2+vol*4.3f+onset*.8f;
                    v=Math.abs(d-radius)<.8f?.35f+vol*.5f+onset*.5f:0;break;}
                case "wave":{
                    float target=6+(float)Math.sin(x*.9f+time*3)*(.6f+levels.bands[2]*sensitivity*3f);
                    v=Math.abs(y-target)<.65f?.25f+vol*.8f:0;break;}
                case "spark":{
                    float phase=(float)Math.sin((x*9+y*13)*13.17+Math.floor(time*9))*0.5f+0.5f;
                    v=(bass+onset>0.32f&&phase>0.72f)?clamp((bass+onset)*.85f,0,1):0;
                    break;}
                case "orbit":{
                    float angle=time*2.7f+vol*4,theta=Math.abs((float)Math.atan2(Math.sin(a-angle),Math.cos(a-angle)));
                    v=(Math.abs(d-4.6f)<1.05&&theta<.45f)?(.3f+vol*.7f+onset*.5f):0;break;}
                case "art":{
                    int pixel=artwork!=null&&artwork.length==169?artwork[i]:0;
                    // Single artwork can react continuously (brightness) instead of restarting animation.
                    v=pixel/255f*(.10f+vol*.9f+onset*.30f);break;}
                default:break;
            }
            p[i]=(int)(clamp(v*brightness,0,1)*255);
        }
        return p;
    }
    public static int[] artworkFromState(String json,String designId,int frameIndex){
        try{
            JSONObject root=new JSONObject(json);JSONArray designs=root.optJSONArray("designs");if(designs==null)return null;
            for(int i=0;i<designs.length();i++){
                JSONObject d=designs.optJSONObject(i);if(d==null||!designId.equals(d.optString("id")))continue;
                JSONArray frames=d.optJSONArray("frames");if(frames==null||frames.length()==0)break;
                JSONArray vals=frames.getJSONObject(Math.floorMod(frameIndex,frames.length())).getJSONArray("pixels");if(vals.length()!=169)break;
                int[] pixels=new int[169];for(int j=0;j<169;j++)pixels[j]=vals.optInt(j);return pixels;
            }
        }catch(Exception ignored){}return null;
    }
}
