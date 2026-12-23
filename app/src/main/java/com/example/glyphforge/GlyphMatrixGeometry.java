package com.example.glyphforge;

/** Shared 13x13 hardware mask; usable without Android SDK. */
final class GlyphMatrixGeometry {
    static boolean active(int x,int y) {
        int a=x-6,b=y-6;
        return x>=0&&x<13&&y>=0&&y<13&&a*a+b*b<=41;
    }
}
