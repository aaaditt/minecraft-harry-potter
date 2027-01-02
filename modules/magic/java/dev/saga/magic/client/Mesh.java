package dev.saga.magic.client;

import com.google.gson.*;
import com.mojang.blaze3d.vertex.PoseStack;
import dev.saga.core.api.Saga;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.rendertype.*;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.Identifier;
import org.joml.*;

import java.util.*;

/** A body of boxes on bones, made by gen/meshes.py. Units in the file: 16 to a block, y up, front north, feet at y 0. Everything is drawn in blocks. */
final class Mesh {
    private static final Map<String, Mesh> ALL = new HashMap<>(); private static final Map<String, Identifier> SKINS = new HashMap<>();
    interface Source { java.io.Reader open(String path) throws java.io.IOException; }
    /** Where the files are; the tests read them from the folder. */
    static Source source = p -> Minecraft.getInstance().getResourceManager().openAsReader(Saga.id(p));
    /** Empty if the file is missing: nothing is drawn, and the log says so once. */
    static Mesh get(String name) { return ALL.computeIfAbsent(name, Mesh::new); }
    static Identifier skin(String name) { return SKINS.computeIfAbsent(name, n -> Saga.id("textures/entity/mesh/" + n + ".png")); }
    final String name; final int bones; private final Map<String, Integer> index = new HashMap<>(); private final int[] parent, from, tint, glow; final Vector3f[] pivot; private final float[] v;   // v: for each face 12 corners, 4 uv, 3 normal
    private Mesh(String name) {
        this.name = name; JsonObject o = null;
        try (var r = source.open("magic_mesh/" + name + ".json")) { o = JsonParser.parseReader(r).getAsJsonObject(); } catch (Exception e) { Saga.LOG.error("magic: no mesh {}: {}", name, e.toString()); }
        JsonArray b = o == null ? new JsonArray() : o.getAsJsonArray("bones"), q = o == null ? new JsonArray() : o.getAsJsonArray("quads"); bones = b.size(); parent = new int[bones]; pivot = new Vector3f[bones]; from = new int[bones + 1]; tint = new int[q.size()]; glow = new int[q.size()]; v = new float[q.size() * 19];
        for (int i = 0; i < bones; i++) { JsonArray x = b.get(i).getAsJsonArray(); index.put(x.get(0).getAsString(), i); parent[i] = x.get(1).getAsInt(); pivot[i] = new Vector3f(x.get(2).getAsFloat() / 16, x.get(3).getAsFloat() / 16, x.get(4).getAsFloat() / 16); }
        for (int i = 0; i < q.size(); i++) { JsonArray x = q.get(i).getAsJsonArray(); from[x.get(0).getAsInt() + 1] = i + 1; tint[i] = x.get(1).getAsInt(); glow[i] = x.get(2).getAsInt(); for (int k = 0; k < 19; k++) v[i * 19 + k] = x.get(k + 3).getAsFloat() / (k < 12 ? 1600 : k < 16 ? 10000 : 100); }
        for (int i = 1; i <= bones; i++) from[i] = java.lang.Math.max(from[i], from[i - 1]);   // faces are sorted by bone
    }
    int index(String bone) { return index.getOrDefault(bone, 0); }
    boolean has(String bone) { return index.containsKey(bone); }
    Pose pose() { return new Pose(); }

    /** How the bones stand for one picture. Angles in degrees: x positive bends what hangs down to the front, z positive to the right. */
    final class Pose {
        private final Matrix4f[] own = new Matrix4f[bones], world = new Matrix4f[bones]; private final boolean[] off = new boolean[bones], fixed = new boolean[bones]; private final int[] color = {-1, -1, -1, -1}; private boolean ready;
        private Matrix4f own(int i) { return own[i] == null ? own[i] = new Matrix4f() : own[i]; }
        /** Turns a bone about its pivot; x first, then y, then z. */
        Pose turn(String bone, float x, float y, float z) { Integer i = index.get(bone); if (i != null) own(i).rotateZYX(z * (float) (java.lang.Math.PI / 180), y * (float) (java.lang.Math.PI / 180), x * (float) (java.lang.Math.PI / 180)); return this; }
        /** In sixteenths of a block. */
        Pose move(String bone, float x, float y, float z) { Integer i = index.get(bone); if (i != null) own(i).translate(x / 16, y / 16, z / 16); return this; }
        Pose size(String bone, float x, float y, float z) { Integer i = index.get(bone); if (i != null) own(i).scale(x, y, z); return this; }
        Pose hide(String bone) { Integer i = index.get(bone); if (i != null) off[i] = true; return this; }
        Pose tint(int slot, int argb) { color[slot] = argb | 0xFF000000; return this; }
        /** Lays the bone on something else, e.g. an arm of a player; children follow. */
        Pose lay(String bone, Matrix4f m) { Integer i = index.get(bone); if (i != null) { world[i] = m; fixed[i] = true; } return this; }
        private void solve() {
            if (ready) return; ready = true;
            for (int i = 0; i < bones; i++) { int p = parent[i]; if (p >= 0 && off[p]) { off[i] = true; continue; } if (off[i] || fixed[i]) continue; Matrix4f m = p < 0 ? new Matrix4f() : new Matrix4f(world[p]); if (own[i] != null) { Vector3f o = pivot[i]; m.translate(o.x, o.y, o.z).mul(own[i]).translate(-o.x, -o.y, -o.z); } world[i] = m; }
        }
        /** Where a point of the body, in its own units, is now. */
        Matrix4f at(String bone) { solve(); Integer i = index.get(bone); return i == null || world[i] == null ? new Matrix4f() : world[i]; }
        void submit(PoseStack ps, SubmitNodeCollector c, String skin, int light) { submit(ps, c, RenderTypes.entityCutout(skin(skin)), light, OverlayTexture.NO_OVERLAY, -1); }
        void submit(PoseStack ps, net.minecraft.client.renderer.OrderedSubmitNodeCollector c, RenderType type, int light, int overlay, int all) { solve(); c.submitCustomGeometry(ps, type, (pose, out) -> write(pose, out, light, overlay, all)); }
        void write(PoseStack.Pose pose, com.mojang.blaze3d.vertex.VertexConsumer out, int light, int overlay, int all) {
            Vector3f p = new Vector3f(); int block = light >> 4 & 15, sky = light & 0xFFFF0000;
            for (int b = 0; b < bones; b++) {
                if (off[b] || from[b] == from[b + 1]) continue; Matrix4f m = world[b];
                for (int i = from[b]; i < from[b + 1]; i++) {
                    int o = i * 19, l = glow[i] > block ? sky | glow[i] << 4 : light, k = tint[i] == 0 ? all : mul(color[tint[i]], all); m.transformDirection(v[o + 16], v[o + 17], v[o + 18], p).normalize(); float nx = p.x, ny = p.y, nz = p.z;
                    for (int q = 0; q < 4; q++) { m.transformPosition(v[o + q * 3], v[o + q * 3 + 1], v[o + q * 3 + 2], p); out.addVertex(pose, p.x, p.y, p.z).setColor(k).setUv(v[o + (q < 2 ? 12 : 14)], v[o + (q == 0 || q == 3 ? 13 : 15)]).setOverlay(overlay).setLight(l).setNormal(pose, nx, ny, nz); }
                }
            }
        }
    }
    private static int mul(int a, int b) { if (b == -1) return a; if (a == -1) return b; int r = 0; for (int s = 0; s < 32; s += 8) r |= (a >>> s & 255) * (b >>> s & 255) / 255 << s; return r; }
}
