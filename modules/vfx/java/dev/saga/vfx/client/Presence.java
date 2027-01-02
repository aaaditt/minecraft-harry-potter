package dev.saga.vfx.client;

import dev.saga.vfx.Sounds;
import dev.saga.vfx.engine.Colors;
import dev.saga.vfx.engine.Dread;
import dev.saga.vfx.engine.Field;
import dev.saga.vfx.engine.Painter;
import dev.saga.vfx.engine.Sprites;
import dev.saga.vfx.engine.V3;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import net.minecraft.client.DeltaTracker;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.attribute.EnvironmentAttribute;
import net.minecraft.world.attribute.EnvironmentAttributes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.AbstractCandleBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;
import org.joml.Vector3fc;

/**
 * What his nearness does to one player: light, colour, sound, breath and candles. Everything follows one slow number, so nothing can flicker.
 * Only this client sees and hears it; the server and other players keep their candles.
 */
final class Presence {
    private Presence() {}
    static final int STEPS = 6, MAX_CANDLES = 48; private static final int REACH = 9;
    private static float shown, last, near = 99; private static int level, ticks, step;
    private static int hush, green, greenAge; private static float quiet = 1; private static boolean ducked, silent;
    private static int nextBreath = 60, nextWhisper = 100, nextHeart, nameAt = -9999, nameX, nameY, scan;
    private static final Map<BlockPos, BlockState> OUT = new HashMap<>(); private static ClientLevel world; private static Drone drone;

    static void reset() { shown = last = 0; near = 99; level = step = 0; hush = green = 0; deep = lastDeep = 0; OUT.clear(); world = null; figure = null; nameAt = -9999; if (drone != null) { drone.goal = 0; drone = null; } volumes(Minecraft.getInstance(), 1, 1); }
    /** 0..1, how much of him is in the air here. */
    static float shown() { return shown; }
    /** Nothing but him can be heard for so long. */
    /** Full darkness is only a moment: while everything is silent (he arrives, he changes, Avada Kedavra), and then it lets go again. 0..1. */
    private static float deep, lastDeep;
    static void hush(int t) { hush = Math.max(hush, t); }
    /** The whole place turns green once: up in `rise` ticks, down again in 26. One smooth wave, never a strobe. */
    static void green(int life) { if (green > 0) return; green = life; greenAge = 0; greenHit = false; }
    /** The curse has struck: green at once, on everything, and gone within a second. */
    static void greenHit() { if (green > 0) return; green = 20; greenAge = 0; greenHit = true; }
    private static boolean greenHit;
    private static float greenNow(float pt) { if (green <= 0) return 0; float t = greenAge + pt, rise = Math.max(4, green - 26), k = greenHit ? t < 2 ? t / 2 : 1 - (t - 2) / 17 : t < rise ? t / rise * .35f : t < rise + 4 ? .35f + .65f * (t - rise) / 4 : 1 - (t - rise - 4) / 22; k = Math.clamp(k, 0, 1); return k * k * (3 - 2 * k) * (.3f + .7f * Settings.flashes()); }

    static void tick(Minecraft mc) {
        ClientLevel l = mc.level; if (l == null || mc.player == null) return; if (l != world) { OUT.clear(); world = l; } ticks++;
        V3 c = EntityBody.v(mc.gameRenderer.mainCamera().position()); Entity him = null; near = 99; level = 0;
        for (Effects.Dark d : Effects.darks()) { float q = (float) EntityBody.v(d.e().position()).add(0, 1.4, 0).sub(c).len(); if (q < near) { near = q; him = d.e(); level = d.level(); } }
        float goal = him == null || !mc.player.isAlive() ? 0 : Math.clamp((24 - near) / 13, 0, 1) * (.64f + .12f * level); last = shown; shown += Math.clamp((goal - shown) * .06f, -.02f, .02f); if (shown < .002f && goal == 0) shown = 0;
        float want = shown * Settings.dread() * STEPS; if (want > step + .75f) step++; else if (want < step - .75f) step--; step = Math.clamp(step, 0, STEPS); if (want < .05f && shown == 0) step = 0;
        if (green > 0 && ++greenAge >= green) green = 0; lastDeep = deep; deep = Math.clamp(deep + (hush > 0 ? .09f : -.04f), 0, 1); if (hush > 0) hush--;
        // the world stops making noise before he does
        float q = hush > 0 ? 0 : 1 - .92f * Math.min(1, shown * 1.5f); quiet += Math.clamp(q - quiet, -.09f, .03f); volumes(mc, quiet, hush > 0 ? Math.max(0, quiet) : 1);
        candles(l, him); figure(mc, l, c); if (him != null) { sounds(mc, l, c, him); breath(mc, l, him); }
        if (drone == null && shown > .02f) { drone = new Drone(); mc.getSoundManager().play(drone); } if (drone != null) { drone.goal = hush > 0 ? 0 : shown * .75f; if (drone.isStopped() || shown > .1f && ticks % 40 == 0 && !mc.getSoundManager().isActive(drone)) drone = null; }
    }
    private static final class Drone extends AbstractTickableSoundInstance {
        float goal; private int age; @Override public net.minecraft.client.sounds.WeighedSoundEvents getSoundEvent() { return age > 15 ? null : super.getSoundEvent(); }
        Drone() { super(Sounds.event("vfx.dread.drone"), SoundSource.HOSTILE, SoundInstance.createUnseededRandom()); looping = true; delay = 0; volume = .001f; relative = true; attenuation = Attenuation.NONE; }
        @Override public boolean canStartSilent() { return true; }
        @Override public void tick() { age++; volume += Math.clamp(goal - volume, -.03f, .012f); if (volume <= .001f && goal <= 0) stop(); }
    }
    /** Turns other sounds down. These are gains on top of the player's own volumes, which are never written. */
    private static void volumes(Minecraft mc, float air, float all) {
        boolean d = air < .995f, s = all < .995f; var m = mc.getSoundManager(); if (d || ducked) for (SoundSource x : new SoundSource[]{SoundSource.AMBIENT, SoundSource.WEATHER, SoundSource.NEUTRAL}) m.updateCategoryVolume(x, d ? air : 1);
        if (s || silent) for (SoundSource x : new SoundSource[]{SoundSource.MUSIC, SoundSource.RECORDS, SoundSource.BLOCKS}) m.updateCategoryVolume(x, s ? all : 1); ducked = d; silent = s;
    }
    private static void sounds(Minecraft mc, ClientLevel l, V3 c, Entity him) {
        Field f = Effects.FIELD; V3 back = EntityBody.v(mc.player.getViewVector(1)); back = new V3(-back.x(), 0, -back.z()).norm();
        if (shown > .45f && near < 11 && hush == 0 && --nextHeart <= 0) { nextHeart = (int) Mth.lerp(Math.clamp((near - 3) / 8, 0, 1), 17, 34); Speech.play("vfx.dread.heart", c, .35f + .5f * (1 - near / 11), 1); }
        if (!Settings.whispers() || shown < .25f || hush > 0) return;
        if (--nextBreath <= 0) { nextBreath = (int) f.range(170, 380); V3 at = c.add(back.mul(1.6)).add(back.side().mul(f.range(-.8, .8))); Speech.play("vfx.dread.breath", at, .5f, 1); }
        if (--nextWhisper <= 0) { nextWhisper = (int) f.range(260, 560); V3 at = c.add(back.mul(f.range(1.2, 2.4))).add(back.side().mul(f.range(-1.6, 1.6))); Speech.play("vfx.dread.whisper", at, .55f, 1);
            // a name can only be written, so it is: at the edge of sight, seldom, and never while he aims at anybody
            if (Settings.jumpScares() && near < 16 && ticks - nameAt > 1100 && f.rnd.nextInt(3) == 0) { nameAt = ticks; nameX = f.rnd.nextInt(2); nameY = 20 + f.rnd.nextInt(50); } }
    }
    private static void breath(Minecraft mc, ClientLevel l, Entity him) { if (ticks % 46 != 0 || shown < .2f) return; int n = 0; for (Player p : l.players()) if (p.distanceTo(him) < 13 && !p.isSpectator() && !p.isInvisible() && n++ < 8) Mood.breath(Effects.FIELD, p); }

    // ---- candles
    private static void candles(ClientLevel l, Entity him) {
        if (him != null && shown > .15f && OUT.size() < MAX_CANDLES) { // one flat slice a tick, and few candles at once: they go out one after the other, from him outwards
            int r = Math.min(REACH, 2 + (int) (shown * REACH * 1.2f)), y = scan++ % 9 - 3, n = 0; BlockPos o = him.blockPosition(); BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
            for (int x = -r; x <= r && n < 2; x++) for (int z = -r; z <= r && n < 2; z++) { if (x * x + z * z > r * r) continue; p.set(o.getX() + x, o.getY() + y, o.getZ() + z); BlockState s = l.getBlockState(p); if (!(s.getBlock() instanceof AbstractCandleBlock) || !s.getValue(AbstractCandleBlock.LIT)) continue; BlockPos k = p.immutable(); OUT.put(k, s); l.setBlock(k, s.setValue(AbstractCandleBlock.LIT, false), 18, 0); n++;
                Effects.FIELD.mote(Painter.SOFT, Sprites.SMOKE1, k.getX() + .5, k.getY() + .55, k.getZ() + .5).vel(0, .02, 0).size(.05, .16).color(0xA0303034, 0x00303034).life(36); if (n == 1) Speech.play("vfx.dread.candle", new V3(k.getX() + .5, k.getY() + .5, k.getZ() + .5), .5f, 1); }
        }
        if (OUT.isEmpty() || ticks % 3 != 0) return; int n = 0;
        for (Iterator<Map.Entry<BlockPos, BlockState>> i = OUT.entrySet().iterator(); i.hasNext() && n < 2; ) { Map.Entry<BlockPos, BlockState> e = i.next(); if (him != null && e.getKey().distSqr(him.blockPosition()) < (REACH + 4) * (REACH + 4)) continue; i.remove(); n++; if (l.getBlockState(e.getKey()) == e.getValue().setValue(AbstractCandleBlock.LIT, false)) l.setBlock(e.getKey(), e.getValue(), 18, 0); } // changed meanwhile by the server: leave it
    }

    // ---- light and colour
    static boolean tints() { return shown > .003f || green > 0 || deep > 0; }
    /** The camera's attributes, after the sky mood had its turn. */
    @SuppressWarnings("unchecked")
    static <V> V tint(EnvironmentAttribute<V> a, V v) {
        float pt = Minecraft.getInstance().getDeltaTracker().getGameTimeDeltaPartialTick(false), k = Mth.lerp(pt, last, shown) * Settings.dread(), g = greenNow(pt), m = 1 - .45f * Mth.lerp(pt, lastDeep, deep) * Math.min(1, Settings.dread()) * (1 - g);
        if (a == (Object) EnvironmentAttributes.BLOCK_LIGHT_TINT && v instanceof Vector3fc c) return (V) new Vector3f(c).mul(m).mul(1 - .24f * k, 1 - .22f * k, 1 - .15f * k).lerp(new Vector3f(.35f, 1, .5f), .8f * g);
        if (a == (Object) EnvironmentAttributes.SKY_LIGHT_COLOR && v instanceof Vector3fc c) return (V) new Vector3f(c).mul(m).mul(1 - .13f * k, 1 - .10f * k, 1 - .05f * k).lerp(new Vector3f(.35f, 1, .5f), .85f * g);
        if (a == (Object) EnvironmentAttributes.AMBIENT_LIGHT_COLOR && v instanceof Vector3fc c) return (V) new Vector3f(c).mul((1 - .06f * k) * m).add(.02f * g, .20f * g, .06f * g);
        if (a == (Object) EnvironmentAttributes.SKY_LIGHT_FACTOR && v instanceof Float f) { float x = f * (1 - .08f * k) * m; return (V) (Float) (x + (1 - x) * .6f * g); }
        if (a == (Object) EnvironmentAttributes.FOG_COLOR && v instanceof Vector3fc c) return (V) new Vector3f(c).lerp(new Vector3f(.05f, .055f, .08f), .4f * k).lerp(new Vector3f(.08f, .55f, .2f), .6f * g);
        if (a == (Object) EnvironmentAttributes.SKY_COLOR && v instanceof Vector3fc c) return (V) new Vector3f(c).lerp(new Vector3f(.02f, .02f, .035f), .45f * k).lerp(new Vector3f(.06f, .5f, .18f), .6f * g);
        return v;
    }
    /** 0..6: which strength of post_effect/fx_dread_&lt;n&gt; runs. */
    static int post() { return step; }
    private static int argb(float a, int rgb) { return Math.round(Math.clamp(a, 0, 1) * 255) << 24 | rgb; }
    static void draw(GuiGraphicsExtractor g, DeltaTracker d) {
        float pt = d.getGameTimeDeltaPartialTick(false), k = Mth.lerp(pt, last, shown) * Settings.dread(), e = greenNow(pt); int w = g.guiWidth(), h = g.guiHeight();
        if (k > .02f) { ScreenFx.edge(g, ScreenFx.EDGE, argb(k * .3f, 0x020204)); if (k > .55f) dev.saga.vfx.engine.Screens.frost(new ScreenFx.Hud(g), w, h, (k - .55f) * 1.3f); }
        if (e > .01f) { g.fill(0, 0, w, h, argb(e * .16f, 0x2CFF6A)); ScreenFx.edge(g, ScreenFx.EDGE, argb(e * .5f, 0x19D04E)); }
        Minecraft mc = Minecraft.getInstance(); float t = ticks - nameAt + pt; if (mc.player != null && t >= 0 && t < 46) { float a = Math.min(1, Math.min(t / 12, (46 - t) / 22)) * .34f; String s = mc.player.getName().getString().toLowerCase(java.util.Locale.ROOT) + "..."; if (a > .04f) g.text(mc.font, s, nameX == 0 ? w / 9 : w - w / 9 - mc.font.width(s), h * nameY / 100, argb(a, 0xC8C4C0), false); }
    }

    // ---- the figure at the end of the corridor
    private static V3 figure; private static int figureAge, seen, gone; private static float figureShown;
    /** Looks for a place 13 to 24 blocks away that the player can see, near the edge of the view. Nothing happens when there is none. */
    static void omen() {
        Minecraft mc = Minecraft.getInstance(); ClientLevel l = mc.level; if (l == null || mc.player == null || figure != null || !Settings.jumpScares()) return; Field f = Effects.FIELD; V3 c = EntityBody.v(mc.player.getEyePosition()), look = EntityBody.v(mc.player.getViewVector(1)); double yaw = Math.atan2(look.z(), look.x());
        for (int i = 0; i < 40; i++) { double a = yaw + f.range(-.75, .75), r = f.range(13, 24); V3 o = Field.circle(a, r); double y = f.env.floor(c.x() + o.x(), c.y() + 1, c.z() + o.z()); if (Double.isNaN(y)) continue; V3 at = new V3(c.x() + o.x(), y, c.z() + o.z()); BlockPos b = BlockPos.containing(at.x(), at.y() + .1, at.z()); if (!l.isEmptyBlock(b) || !l.isEmptyBlock(b.above()) || !l.isEmptyBlock(b.above(2)) || l.getMaxLocalRawBrightness(b) > 9 || !sees(mc, l, at)) continue; figure = at; figureAge = seen = gone = 0; figureShown = 0; hush(14); return; }
    }
    private static boolean sees(Minecraft mc, ClientLevel l, V3 at) { return l.clip(new ClipContext(mc.player.getEyePosition(), new Vec3(at.x(), at.y() + 2.2, at.z()), ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, mc.player)).getType() == HitResult.Type.MISS; }
    private static void figure(Minecraft mc, ClientLevel l, V3 c) {
        if (figure == null) return; figureAge++; V3 to = figure.add(0, 2, 0).sub(c); double d = to.len(), dot = to.mul(1 / Math.max(.1, d)).dot(EntityBody.v(mc.player.getViewVector(1))); boolean looks = dot > .94 && sees(mc, l, figure);
        if (gone == 0) { if (looks) seen++; if (seen > 16 || seen > 3 && dot < .7 || d < 9 || figureAge > 160 || near < 40) gone = 1; } else gone++;
        figureShown = Math.clamp(figureShown + (gone > 0 ? -.34f : .07f), 0, 1); if (gone == 1 && seen > 0) { for (int i = 0; i < 6; i++) Effects.FIELD.mote(Painter.SOFT, Sprites.SMOKE0 + i % 4, figure.add(0, .4 + i * .35, 0)).vel(Effects.FIELD.dir().mul(.02)).size(.3, .5).color(0xA0040406, 0x00040406).life(16); Speech.play("vfx.dread.breath", figure, 1, .8f); } if (gone > 5) figure = null;
    }
    static void draw3d(Painter p, float pt) { if (figure != null && figureShown > 0) Dread.figure(p, figure, figureShown, ticks + pt); }
}
