package dev.saga.core.compat;
/** Client only. Adds HPWW's one live text effect to the vanilla 26.3 text vertex shader source: GUI text in exactly #DD3D3D is lifted onto the HP frame. */
public final class TextShaderPatch {
    private TextShaderPatch() {}
    private static final String ANCHOR = "texCoord0 = UV0;";
    public static String vertex(String src) {
        int i = src.lastIndexOf(ANCHOR);
        if (i < 0 || !src.contains("ProjMat")) return src;            // unknown layout: leave vanilla untouched
        i += ANCHOR.length();
        return src.substring(0, i) + """

            #ifdef IS_GUI
                if (ivec3(Color.rgb * 255.0 + 0.5) == ivec3(221, 61, 61)) {
                    gl_Position.y += 34.3333 * abs(ProjMat[1][1]) * gl_Position.w;
                }
            #endif
            """ + src.substring(i);
    }
}
