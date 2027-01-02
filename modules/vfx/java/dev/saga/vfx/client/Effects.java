package dev.saga.vfx.client;

import dev.saga.core.api.Saga;
import dev.saga.vfx.Net;
import dev.saga.vfx.engine.Attachments;
import dev.saga.vfx.engine.Beams;
import dev.saga.vfx.engine.Body;
import dev.saga.vfx.engine.Bursts;
import dev.saga.vfx.engine.Colors;
import dev.saga.vfx.engine.Dread;
import dev.saga.vfx.engine.Field;
import dev.saga.vfx.engine.Looks;
import dev.saga.vfx.engine.Painter;
import dev.saga.vfx.engine.Trails;
import dev.saga.vfx.engine.V3;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.fabricmc.fabric.api.client.rendering.v1.level.LevelRenderContext;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.level.LightLayer;
import org.joml.Vector3fc;

/** Everything that is running in the world of this client. */
final class Effects {
    private Effects() {}
    static final Field FIELD = new Field(); private static final Painter PAINTER = new Painter();
    private static final class Attached { String name; int age, life; Body body; Entity e; Dread dread; }
    /** Somebody with a dread_&lt;level&gt; on him. */
    record Dark(Entity e, int level) {}
    private static final class Duel { int a, b; float balance, shown, flash; int age, quiet; boolean on; }
    private static final Map<Integer, Map<String, Attached>> ATTACHED = new HashMap<>();
    private static final Map<Integer, Duel> DUELS = new HashMap<>();
    private record Waiting(Net.Trail m, int until) {}
    private static final List<Waiting> WAITING = new ArrayList<>(); private static final Map<Integer, Net.Attach> LATER = new HashMap<>();
    private static ClientLevel level; private static int ticks; private static final Set<String> LOGGED = new HashSet<>();

    static { FIELD.env = new World(); }
    /** True once when the world has changed; everything old is dropped then. */
    static void checkLevel() { ClientLevel now = Minecraft.getInstance().level; if (now != level) { level = now; clear(); } }
    static void clear() { FIELD.clear(); ATTACHED.clear(); DUELS.clear(); WAITING.clear(); LATER.clear(); Mood.reset(); Reflections.clear(); Phantoms.forget(); World.clear(); Skins.clear(); CameraFx.reset(); ScreenFx.clear(); Ambience.reset(); Presence.reset(); }

    static void burst(Net.Burst m) {
        V3 at = EntityBody.v(m.at()); if (!Bursts.spawn(FIELD, m.effect(), at, m.argb(), m.scale()) && LOGGED.add(m.effect())) Saga.LOG.warn("vfx: unknown burst '{}', drawing a sparkle", m.effect()); Speech.burst(m.effect(), at, m.scale());
        V3 eye = EntityBody.v(Minecraft.getInstance().gameRenderer.mainCamera().position()); double d = eye.sub(at).len(); if (m.effect().startsWith("cast.") && d < 1.7) CameraFx.kick(HEAVY.contains(m.effect().substring(5)) ? 1.5f : .8f);
        else if (m.effect().equals("hit.avada_kedavra") && d < 26) { Presence.greenHit(); Presence.hush(20); } // the world holds its breath for a second
    }
    private static final Set<String> HEAVY = Set.of("desmaius", "reducto", "confringo", "bombarda", "depulso", "avada_kedavra", "crucio", "sectumsempra", "impedimenta", "petrificus_totalus");
    static void trail(Net.Trail m) { if (!start(m)) WAITING.add(new Waiting(m, ticks + 10)); }
    private static boolean start(Net.Trail m) { Entity e = level == null ? null : level.getEntity(m.entity()); if (e == null) return false; Trails.start(FIELD, new EntityBody(e), m.spell(), m.rank(), m.argb()); return true; }
    static void beam(Net.Beam m) {
        if (!Beams.NAMES.contains(m.effect()) && LOGGED.add("beam " + m.effect())) Saga.LOG.warn("vfx: unknown beam '{}', drawing a spell", m.effect());
        V3 a = EntityBody.v(m.from()), b = EntityBody.v(m.to()); Beams.start(FIELD, m.effect(), a, b, m.argb(), m.ticks()); if (m.effect().equals("lightning")) { Speech.play("vfx.burst.shock_web", a.lerp(b, .5), 1, 1); }
    }
    static void attach(Net.Attach m) {
        Entity e = level == null ? null : level.getEntity(m.entity()); if (e == null) { if (m.ticks() > 0 && LATER.size() < 200) LATER.put(m.entity() * 31 + m.effect().hashCode(), m); return; }
        Map<String, Attached> l = ATTACHED.computeIfAbsent(e.getId(), i -> new HashMap<>()); Attached a = l.get(m.effect());
        if (m.ticks() <= 0) { if (a != null && a.life > a.age + 6) { a.life = a.age + 6; if (a.name.equals("lumos")) Speech.play("vfx.cast.nox", a.body.at(1).add(0, e.getBbHeight() * .7, 0), .7f, 1); } return; }
        if (!Attachments.NAMES.contains(m.effect())) { if (LOGGED.add("attach " + m.effect())) Saga.LOG.warn("vfx: unknown attachment '{}'", m.effect()); return; }
        if (a == null || a.e != e) { a = new Attached(); a.name = m.effect(); a.e = e; a.body = new EntityBody(e); if (a.name.startsWith("dread_")) a.dread = new Dread(a.name.charAt(6) - '0'); l.put(m.effect(), a); } a.life = a.age + m.ticks();
    }
    /** Bodies with dread on them that can be seen; a level that fades out counts no more. */
    static List<Dark> darks() { List<Dark> l = new ArrayList<>(2); for (Map<String, Attached> m : ATTACHED.values()) for (Attached a : m.values()) if (a.dread != null && !a.e.isInvisible() && a.life - a.age > 6) l.add(new Dark(a.e, a.dread.level())); return l; }
    static boolean has(Entity e, String name) { Map<String, Attached> m = ATTACHED.get(e.getId()); return m != null && m.containsKey(name); }
    static Iterable<Entity> with(String name) { List<Entity> l = new ArrayList<>(); for (Map<String, Attached> m : ATTACHED.values()) { Attached a = m.get(name); if (a != null) l.add(a.e); } return l; }
    static void struggle(Net.Struggle m) {
        Duel d = DUELS.get(m.a()); if (d == null) { if (!m.active()) return; d = new Duel(); d.shown = m.balance(); DUELS.put(m.a(), d); Ambience.struggle(m.a()); }
        if (m.b() >= 0) d.b = m.b(); d.a = m.a(); if (Math.abs(m.balance() - d.balance) > .04f) d.flash = 1; d.balance = m.balance(); d.quiet = 0; if (d.on && !m.active()) end(d); d.on = m.active();
    }
    private static V3 hand(Entity e, float pt) { V3 l = EntityBody.v(e.getViewVector(pt)), p = EntityBody.v(e.getPosition(pt)).add(0, e.getBbHeight() * .74, 0); return p.add(l.mul(.75)).add(l.side().mul(.28)); }
    private static void end(Duel d) { Entity a = level.getEntity(d.a), b = level.getEntity(d.b); if (a == null || b == null) return; V3 m = hand(a, 1).lerp(hand(b, 1), .08 + .84 * d.balance); Bursts.spawn(FIELD, "explosion", m, 0xFFE8F0FF, .8f); Bursts.spawn(FIELD, "shockring", m, 0xFFE8F0FF, 2); Speech.play("vfx.struggle.end", m, 1.4f, 1); CameraFx.shake(m, .5f, 16); }
    /** 0..1, one half = even; above it the one who began is winning. */
    static float balance(int a) { Duel d = DUELS.get(a); return d == null ? .5f : d.shown; }
    static boolean struggling(int a) { Duel d = DUELS.get(a); return d != null && d.on; }

    static void tick(Minecraft mc) {
        checkLevel(); if (level == null) return; ticks++; Speech.tick(); brightness(mc.gameRenderer.mainCamera().position()); FIELD.eye = EntityBody.v(mc.gameRenderer.mainCamera().position()); World.tick(); Phantoms.fade(level); FIELD.amount = Settings.particles(); FIELD.flash = Settings.flashes();
        darkBodies = 0; WAITING.removeIf(w -> start(w.m) || ticks > w.until); if (ticks % 10 == 0 && !LATER.isEmpty()) { List<Net.Attach> l = List.copyOf(LATER.values()); LATER.clear(); if (ticks % 100 != 0) l.forEach(Effects::attach); }
        for (Iterator<Map<String, Attached>> i = ATTACHED.values().iterator(); i.hasNext(); ) {
            Map<String, Attached> m = i.next(); m.values().removeIf(a -> { if (!a.body.alive() || ++a.age >= a.life) return true; if (!a.e.isInvisible() && near(a.e, 48)) { if (a.dread == null) Attachments.tick(FIELD, a.name, a.body, a.age); else if (++darkBodies <= 2) a.dread.tick(FIELD, a.body, a.life - a.age <= 6 ? 0 : near(a.e, 16) ? 1 : near(a.e, 30) ? .6f : .35f); } return false; }); if (m.isEmpty()) i.remove();
        }
        DUELS.values().removeIf(d -> { d.age++; d.flash *= .85f; d.shown += (d.balance - d.shown) * .3f; if (d.on) { Entity a = level.getEntity(d.a), b = level.getEntity(d.b); if (a != null && b != null) { V3 m = hand(a, 1).lerp(hand(b, 1), .08 + .84 * d.shown); Beams.shed(FIELD, m, MINE, THEIRS, d.flash); if (d.age % 6 == 0) CameraFx.shake(m, .13f + .15f * d.flash + .12f * Math.abs(d.shown - .5f), 18); } } return !d.on || ++d.quiet > 60; });
        FIELD.tick();
    }
    private static int darkBodies;
    private static boolean near(Entity e, double r) { return e.distanceToSqr(Minecraft.getInstance().gameRenderer.mainCamera().position()) < r * r; }

    private static boolean broken; private static float shade;
    /** Brightness round the camera, followed slowly: snow at noon needs shade under added light, a dungeon none. */
    private static void brightness(Vec3 at) { BlockPos p = BlockPos.containing(at); float l = Math.max(level.getBrightness(LightLayer.SKY, p) * Mood.daylight(), level.getBrightness(LightLayer.BLOCK, p) * .6f) / 15f; if (Mood.id().equals("white")) l = 1; shade += (Math.clamp((l - .35f) / .45f, 0, 1) - shade) * .12f; }
    static void draw(LevelRenderContext c) {
        if (level == null || broken || IrisBridge.shadowPass()) return; Minecraft mc = Minecraft.getInstance(); Camera cam = mc.gameRenderer.mainCamera(); float pt = mc.getDeltaTracker().getGameTimeDeltaPartialTick(false);
        try {
            var at = c.levelState().cameraRenderState.pos; Painter p = PAINTER; p.begin(at.x, at.y, at.z); Vector3fc l = cam.leftVector(), u = cam.upVector(), f = cam.forwardVector(); p.axes(-l.x(), -l.y(), -l.z(), u.x(), u.y(), u.z(), f.x(), f.y(), f.z()); Skins.frame(c, pt); p.halo = IrisBridge.shaderPack() ? .5f : 1;
            Mood.draw(p, c, pt); p.shade = shade; FIELD.draw(p, pt);
            for (Map<String, Attached> m : ATTACHED.values()) for (Attached a : m.values()) if (!a.e.isInvisible() && near(a.e, 64)) { float o = Math.min(1, Math.min((a.age + pt) / 6, (a.life - a.age - pt) / 6)); if (a.dread != null) a.dread.draw(p, a.body, pt, o); else Attachments.draw(p, a.name, a.body, a.age + pt, pt, o, a.life - a.age - pt); }
            Presence.draw3d(p, pt);
            for (Duel d : DUELS.values()) { Entity a = level.getEntity(d.a), b = level.getEntity(d.b); if (d.on && a != null && b != null) Beams.struggle(p, hand(a, pt), hand(b, pt), MINE, THEIRS, d.shown, Math.min(1, (d.age + pt) / 5), d.age + pt, d.flash * Settings.flashes()); }
            Reflections.glyphs(p, pt); Layers.submit(c, p); Skins.done(); World.draw(c, new V3(p.cx, p.cy, p.cz), pt); Reflections.draw(c, pt);
        } catch (RuntimeException e) { broken = true; Saga.LOG.error("vfx: drawing failed and is switched off until the next start", e); }
    }
    private static final Colors MINE = Looks.of("expelliarmus").colors(), THEIRS = Looks.of("avada_kedavra").colors();
}
