package dev.saga.story.client;

import com.mojang.blaze3d.vertex.*;

import java.io.*;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;

/**
 * Builds every figure as the game does and puts every person into every pose, standing, walking, turning, talking and riding. Nobody may sink into the floor, hover, fall apart or change size at a distance.
 * Writes all figures as the game draws them for gen/show.py. args: assets/hogwarts_saga of story, output file
 */
public final class FigureCheck {
    private static final int WALK = 10, TALK = 11, AIM = 12, FAR = 13; private static final String[] NAMES = {"stand", "sit", "kneel", "lie", "wand", "afraid", "stone", "fold", "dance", "fly", "walk", "talk", "aim", "far"};
    private static final List<float[]> quads = new ArrayList<>(); private static float low, high, left, right; private static boolean nan;
    public static void main(String[] a) throws Exception {
        Bodies.load(); int n = 0, bad = 0, borrowed = 0; long boxes = 0, seen = 0; double worst = 0;
        VertexConsumer v = (VertexConsumer) Proxy.newProxyInstance(FigureCheck.class.getClassLoader(), new Class<?>[]{VertexConsumer.class}, (p, m, x) -> {
            if (m.getName().equals("addVertex") && x.length == 11) { put((float) x[0], (float) x[1], (float) x[2], (float) x[4], (float) x[5], (int) x[7]); return null; }
            if (m.isDefault()) return java.lang.reflect.InvocationHandler.invokeDefault(p, m, x); return p; });
        try (DataOutputStream out = new DataOutputStream(new BufferedOutputStream(Files.newOutputStream(Path.of(a[1]))))) {
            for (var l : new TreeMap<>(Bodies.PEOPLE).values()) {
                FigureModel m = Bodies.model(l); if (m == null) { if (l.borrowed()) { borrowed++; System.out.println("NOTE " + l.id() + " is not here, a student stands in"); continue; } bad++; System.out.println("PROBLEM no body " + l.id()); continue; }
                if (!l.borrowed() && !Files.exists(Path.of(a[0], "textures/entity/story/" + l.id() + ".png"))) { bad++; System.out.println("PROBLEM no skin " + l.id()); }
                for (int k = 0; l.stone() && k < 6; k++) if (!Files.exists(Path.of(a[0], l.skin(k).getPath()))) { bad++; System.out.println("PROBLEM no stone skin " + l.skin(k)); }
                for (var s : l.soft()) if (m.part(s.bone()) == null) { bad++; System.out.println("PROBLEM " + l.id() + " has no bone " + s.bone()); } for (String s : l.hold().keySet()) if (m.part(s) == null) { bad++; System.out.println("PROBLEM " + l.id() + " has no bone " + s); }
                int whole = 0; float tall = 0; boolean own = !l.borrowed() && !l.animal() && !l.only();
                for (int k = 0; k < NAMES.length; k++) {
                    if (k == 9 && m.part("broom") == null) continue;
                    FigureState s = new FigureState(); s.look = l; s.act = k < 9 ? k : 0; s.since = 40; s.ageInTicks = 100 + k; s.yRot = k == 0 ? 0 : 15; s.flying = k == 9; s.talk = k == TALK ? 5 : 0; s.drop = 8; s.armed = k == AIM && own; s.aim = 1; s.distanceToCameraSq = k == FAR ? 60 * 60 : 4;
                    if (k == WALK) { s.walkAnimationSpeed = .8f; s.walkAnimationPos = 4; s.sway[0] = s.sway[3] = .5f; s.sway[5] = .2f; }
                    quads.clear(); low = left = 99; high = right = -99; nan = false; m.setupAnim(s); m.root().render(new PoseStack(), v, 0, 0); n++; String at = l.id() + " " + NAMES[k];
                    if (nan || quads.isEmpty()) { bad++; System.out.println("PROBLEM " + at + (nan ? " NaN" : " draws nothing")); }
                    if (k == 0) { whole = quads.size(); tall = 24 - low; boxes += whole / 6; }
                    float floor = 24 - high;                                               // pixels between the lowest point and the floor
                    if (own && !l.ghost() && k != 1 && k != 9) { float most = k == WALK || k == 8 ? 2.6f : k == 3 ? 3.2f : 1.3f, least = k == 3 ? -4.6f : -1.3f; worst = Math.max(worst, Math.abs(floor)); if (floor < least || floor > most) { bad++; System.out.printf("PROBLEM %s: %.1f pixels %s the floor%n", at, Math.abs(floor), floor < 0 ? "under" : "above"); } }
                    if (own && k == 1) { if (floor < -12) { bad++; System.out.printf("PROBLEM %s: feet %.1f pixels under the seat%n", at, -floor); } }
                    if (k == FAR) { seen += quads.size() / 6; if (own && Math.abs(24 - low - tall) > 3.2) { bad++; System.out.printf("PROBLEM %s: %.1f high instead of %.1f%n", at, 24 - low, tall); } }
                    out.writeUTF(l.id() + ":" + NAMES[k]); out.writeUTF(l.skin(k == 6 ? 0 : -1).getPath()); out.writeInt(quads.size()); for (float[] q : quads) for (float f : q) out.writeFloat(f);
                }
            }
            out.writeUTF("");
        }
        System.out.printf("%d figures in poses, %d problems; %d boxes on average near, %d at 60 blocks; worst gap to the floor %.1f pixels%n", n, bad, boxes / Bodies.PEOPLE.size(), seen / Bodies.PEOPLE.size(), worst); System.exit(bad == 0 ? 0 : 1);
    }
    private static float[] now = new float[24]; private static int at;
    private static void put(float x, float y, float z, float u, float v, int light) {
        if (Float.isNaN(x + y + z)) nan = true; low = Math.min(low, y * 16); high = Math.max(high, y * 16); left = Math.min(left, x * 16); right = Math.max(right, x * 16);
        for (float f : new float[]{x, y, z, u, v, light > 0 ? 1 : 0}) now[at++] = f; if (at == 24) { quads.add(now); now = new float[24]; at = 0; }
    }
}
