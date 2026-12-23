package com.example.glyphforge;
/** Adaptive positive spectral flux across all eight bands. */
final class MusicRhythm {
    private final float[] previous=new float[8];
    private float baseline=.025f;
    private long lastOnset=-1;
    private boolean initialized;
    private final long[] intervals=new long[8];
    private int count,cursor;
    private float bpm;
    float tempo(){return bpm;}
    private void record(long now){if(lastOnset>=0){long d=now-lastOnset;if(d>1800){count=cursor=0;bpm=0;}else if(d>=300&&d<=1000){intervals[cursor]=d;cursor=(cursor+1)%8;count=Math.min(8,count+1);if(count>=4){long[] sorted=java.util.Arrays.copyOf(intervals,count);java.util.Arrays.sort(sorted);double median=(sorted[(count-1)/2]+sorted[count/2])/2.0;int consistent=0;for(long v:sorted)if(Math.abs(v-median)<=median*.2)consistent++;if(consistent>=count*.75)bpm=(float)(60000/median);else bpm=0;}}}lastOnset=now;}
    void reset(){java.util.Arrays.fill(previous,0);baseline=.025f;lastOnset=-1;initialized=false;count=cursor=0;bpm=0;}
    float update(float[] bands,long now){
        if(lastOnset>=0&&now-lastOnset>1800){count=cursor=0;bpm=0;lastOnset=-1;}
        float flux=0;
        for(int i=0;i<8;i++){float v=Math.max(0,Math.min(1,bands[i]));flux+=Math.max(0,v-previous[i]);previous[i]=v;}
        flux/=8;
        if(!initialized){initialized=true;return 0;}
        float threshold=Math.max(.035f,baseline*2.2f);
        baseline=.94f*baseline+.06f*flux;
        if(flux>threshold&&(lastOnset<0||now-lastOnset>=180)){record(now);return Math.min(1,.6f+flux*2);}
        return 0;
    }
}
