package com.example.glyphforge;
/** Adaptive positive spectral flux across all eight bands. */
final class MusicRhythm {
    private final float[] previous=new float[8];
    private float baseline=.025f;
    private long lastOnset=-1;
    private boolean initialized;
    void reset(){java.util.Arrays.fill(previous,0);baseline=.025f;lastOnset=-1;initialized=false;}
    float update(float[] bands,long now){
        float flux=0;
        for(int i=0;i<8;i++){float v=Math.max(0,Math.min(1,bands[i]));flux+=Math.max(0,v-previous[i]);previous[i]=v;}
        flux/=8;
        if(!initialized){initialized=true;return 0;}
        float threshold=Math.max(.035f,baseline*2.2f);
        baseline=.94f*baseline+.06f*flux;
        if(flux>threshold&&(lastOnset<0||now-lastOnset>=180)){lastOnset=now;return Math.min(1,.6f+flux*2);}
        return 0;
    }
}
