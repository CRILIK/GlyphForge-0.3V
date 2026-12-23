package com.example.glyphforge;

public class CatDump {
    public static void main(String[] args) {
        java.util.Random random = new java.util.Random(1);
        String[] base={"cat","duck","snake","chameleon","dancer","owl","frog","rabbit","fish","crab"};
        java.util.List<String> modes=new java.util.ArrayList<>(java.util.Arrays.asList(base));
        modes.addAll(java.util.Arrays.asList(CharacterCatalog.IDS));
        for (String m : modes) for(int n=0;n<100;n++) {
            float[] b=new float[8];
            for(int i=0;i<8;i++) b[i]=n%10==0?0:random.nextFloat()*(n%3==0?1:.4f);
            float rms=n%10==0?0:random.nextFloat(),beat=random.nextFloat(),t=random.nextFloat()*60;
            float sensitivity=.5f+n%4,brightness=(n%5+1)*.2f;
            int[] o=MusicCharacters.render(m,b,rms,beat,t,sensitivity,brightness);
            StringBuilder s=new StringBuilder("{\"m\":\""+m+"\",\"i\":[");
            for(float x:b)s.append((double)x).append(',');
            s.append((double)rms+","+(double)beat+","+(double)t+","+(double)sensitivity+","+(double)brightness+"],\"o\":"+java.util.Arrays.toString(o)+"}");
            System.out.println(s);
        }
    }
}
