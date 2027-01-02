package dev.saga.magic.client;

import com.mojang.blaze3d.vertex.*;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.builders.*;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.entity.state.AvatarRenderState;

import java.io.*;
import java.lang.reflect.Proxy;
import java.nio.file.*;
import java.util.*;
import java.util.function.Consumer;

/** Poses every moving body with the code of the game and writes the faces to a file; test/meshview.py draws it. MeshView ASSETS OUT */
public final class MeshView {
    private static PrintWriter out; private static int faces;
    private static final class Pen implements VertexConsumer {
        float x, y, z, u, v; int c, l, n; final StringBuilder b = new StringBuilder();
        @Override public VertexConsumer addVertex(float x, float y, float z) { if (!(Math.abs(x) < 50 && Math.abs(y) < 50 && Math.abs(z) < 50)) throw new IllegalStateException("corner far away: " + x + " " + y + " " + z); b.append(x).append(' ').append(y).append(' ').append(z).append(' '); return this; }
        @Override public VertexConsumer setColor(int r, int g, int b, int a) { return setColor(a << 24 | r << 16 | g << 8 | b); }
        @Override public VertexConsumer setColor(int c) { this.c = c; b.append(c).append(' '); return this; }
        @Override public VertexConsumer setUv(float u, float v) { b.append(u).append(' ').append(v).append(' '); return this; }
        @Override public VertexConsumer setUv1(int u, int v) { return this; }
        @Override public VertexConsumer setUv2(int u, int v) { l = u; return this; }
        @Override public VertexConsumer setNormal(float x, float y, float z) { b.append(x).append(' ').append(y).append(' ').append(z).append(' ').append(l).append(' '); if (++n % 4 == 0) { out.println("q " + b); b.setLength(0); faces++; } return this; }
        @Override public VertexConsumer setUv3(float u, float v) { return this; }
        @Override public VertexConsumer setLineWidth(float w) { return this; }
    }
    private static void shot(String name, Consumer<SubmitNodeCollector> f) {
        out.println("shot " + name); faces = 0;
        SubmitNodeCollector c = (SubmitNodeCollector) Proxy.newProxyInstance(MeshView.class.getClassLoader(), new Class[] {SubmitNodeCollector.class}, (p, m, a) -> { if (m.getName().equals("submitCustomGeometry")) { var t = java.util.regex.Pattern.compile("mesh/([a-z0-9_]+)\\.png").matcher(a[1].toString()); out.println("tex " + (t.find() ? t.group(1) : "?" + a[1])); ((SubmitNodeCollector.CustomGeometryRenderer) a[2]).render(((PoseStack) a[0]).last(), new Pen()); } return null; });
        f.accept(c); if (faces < 20) throw new IllegalStateException(name + ": only " + faces + " faces");
    }
    private static SilverState s(float t) { SilverState s = new SilverState(); s.ageInTicks = t; s.lightCoords = 0xF000F0; s.yaw = 180; return s; }
    public static void main(String[] a) throws Exception {
        net.minecraft.SharedConstants.tryDetectVersion(); Path assets = Path.of(a[0]); Mesh.source = p -> Files.newBufferedReader(assets.resolve(p)); out = new PrintWriter(new BufferedWriter(new FileWriter(a[1])));
        for (String k : List.of("lion", "horse", "wolf", "badger", "otter", "hare", "bear", "stag", "lynx", "fox", "cat", "eagle", "phoenix", "swan", "dolphin", "serpent")) for (float t : new float[] {3, 8}) { SilverState s = s(t); s.kind = k; shot("patronus " + k, c -> Renderers.animal(k, t).submit(new PoseStack(), c, "patronus_" + k, s.lightCoords)); }
        for (int i = 0; i < 6; i++) { SilverState s = s(40 + i); s.look = i; s.house = new String[] {"gryffindor", "hufflepuff", "ravenclaw", "slytherin"}[i % 4]; s.size = i * 0.15f; s.bat = i == 2 || i == 5; s.bank = i == 4 ? 30 : 0; shot("rider " + i, c -> Renderers.Rider.rider(s).submit(new PoseStack(), c, "rider_" + s.house, s.lightCoords)); }
        float[][] frog = {{0, 0, 99}, {0, 0, 0}, {0.6f, 0, 99}, {1, 0, 99}, {0.1f, 0.9f, 99}}; for (float[] f : frog) { SilverState s = s(7); s.pitch = f[0]; s.bank = f[1]; s.alpha = f[2]; s.size = 0.1f; shot("frog", c -> Renderers.Alive.frog(s).submit(new PoseStack(), c, "frog", s.lightCoords)); }
        for (float t : new float[] {6, 20, 40, 44, 92, 104}) { SilverState s = s(t); s.alpha = 60; shot("howler " + t, c -> { PoseStack ps = new PoseStack(); Renderers.Alive.howler(s, ps).submit(ps, c, "howler", s.lightCoords); }); }
        for (int i = 0; i < 4; i++) { final int n = i; SilverState s = s(30 + i * 3); s.pitch = i * 1.7f; s.bank = i == 0 ? 0 : 1; s.alpha = i == 3 ? 0.5f : 0; s.size = 1; for (String k : List.of("knight", "serpent", "decoy")) shot(k + " " + n, c -> body(k, s, c)); }
        ModelPart root = LayerDefinition.create(HumanoidModel.createMesh(CubeDeformation.NONE, 0), 64, 64).bakeRoot(); HumanoidModel<AvatarRenderState> m = new HumanoidModel<>(root);
        String[] what = {"stand", "walk", "walk2", "run", "sneak", "sit", "fly", "fall"};
        for (String[] w : new String[][] {{"school_robe", "_gryffindor", "_gryffindor_0"}, {"dress_robe", "_ravenclaw", null}, {"dragonhide_coat", "", null}, {null, "", "_slytherin_1"}}) for (int i = 0; i < what.length; i++) {
            if (w[0] == null && i % 2 == 0) continue; AvatarRenderState s = new AvatarRenderState(); s.skin = new net.minecraft.world.entity.player.PlayerSkin(null, null, null, net.minecraft.world.entity.player.PlayerModelType.WIDE, true); s.ageInTicks = 30 + i; s.walkAnimationPos = i == 2 ? 4.2f : 1.3f; s.walkAnimationSpeed = i == 3 ? 1 : i == 1 || i == 2 ? 0.6f : 0; s.isCrouching = i == 4; s.isPassenger = i == 5 || i == 6; m.setupAnim(s);
            Worn.Look k = new Worn.Look(w[0], w[1], i % 4, i % 2 == 0, w[2], i == 3 ? 0.7f : i == 6 ? 1 : i == 1 || i == 2 ? 0.35f : 0, i == 7 ? 0.9f : 0, i == 2 ? 0.5f : 0, i == 6);
            shot(what[i], c -> { PoseStack ps = new PoseStack(); ps.scale(-1, -1, 1); ps.translate(0, -1.5f, 0); for (ModelPart p : List.of(m.head, m.body, m.rightArm, m.leftArm, m.rightLeg, m.leftLeg)) { out.println("tex skin"); p.render(ps, new Pen(), 0xF000F0, 0); } Worn.dress(ps, c, 0xF000F0, s, k, m, 0); });
        }
        for (float f : new float[] {0, 0.3f, 0.45f, 0.6f, 0.8f, 1}) shot("map " + f, c -> MapHands.pose(f, 3).submit(new PoseStack(), c, "map", 0xF000F0));
        for (float f : new float[] {0.35f, 1}) { AvatarRenderState s = new AvatarRenderState(); s.skin = new net.minecraft.world.entity.player.PlayerSkin(null, null, null, net.minecraft.world.entity.player.PlayerModelType.WIDE, true); s.lightCoords = 0xF000F0; m.setupAnim(s); MapHands.arms(m, f); shot("read " + f, c -> { PoseStack ps = new PoseStack(); ps.scale(-1, -1, 1); ps.translate(0, -1.5f, 0); for (ModelPart p : List.of(m.head, m.body, m.rightArm, m.leftArm, m.rightLeg, m.leftLeg)) { out.println("tex skin"); p.render(ps, new Pen(), 0xF000F0, 0); } MapHands.third(ps, c, f, 3, m, 0xF000F0); }); }
        out.close(); System.out.println("MeshView: ALL PASS"); System.exit(0);
    }
    private static void body(String k, SilverState s, SubmitNodeCollector c) { PoseStack ps = new PoseStack(); try { var m = Renderers.class.getDeclaredMethod(k, SilverState.class, PoseStack.class, SubmitNodeCollector.class, int.class); m.setAccessible(true); m.invoke(null, s, ps, c, 0); } catch (ReflectiveOperationException e) { throw new IllegalStateException(e.getCause() == null ? e : e.getCause()); } }
}
