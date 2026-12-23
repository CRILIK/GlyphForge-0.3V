package com.example.glyphforge;
public class RhythmTest {
 public static void main(String[] args){
  MusicRhythm r=new MusicRhythm();
  float[] quiet=new float[8],high=new float[8];
  high[5]=high[6]=high[7]=1;
  r.update(quiet,0);
  for(int n=1;n<=8;n++){
   if(r.update(high,n*500)<=0)throw new AssertionError("high-frequency onset");
   r.update(quiet,n*500+100);
  }
  if(Math.abs(r.tempo()-120)>1)throw new AssertionError("120 BPM");
  r.update(quiet,7000);
  if(r.tempo()!=0)throw new AssertionError("stale tempo");
  r.reset();
  if(r.tempo()!=0)throw new AssertionError("reset");
  System.out.println("Rhythm: high-band onset, 120 BPM, expiry and reset passed");
 }
}
