package dev.saga.vfx.client;

import dev.saga.vfx.Sounds;
import dev.saga.vfx.engine.Bursts;
import dev.saga.vfx.engine.Looks;
import dev.saga.vfx.engine.V3;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.sounds.SoundSource;

/** Sounds that belong to effects. Played by the client itself, so an effect and its sound are one packet. */
final class Speech {
    private Speech() {}
    private static final Map<String, Integer> NOW = new HashMap<>();
    private static final Map<String, String> CAST = new HashMap<>();
    static {
        for (String s : new String[]{"bolt:bolt flipendo expelliarmus reducto relashio", "heavy:desmaius confringo bombarda depulso petrificus_totalus impedimenta", "charm:accio wingardium_leviosa finite_incantatem reparo point_me ascendio levicorpus carpe_retractum riddikulus avis", "blade:diffindo sectumsempra incarcerous",
            "fire:incendio flagrate", "water:aguamenti scourgify", "ice:glacius", "nature:herbivicus orchideous", "shield:protego protego_maxima", "dark:crucio avada_kedavra serpensortia apparate", "mind:imperio obliviate silencio muffliato disillusionment arresto_momentum immobulus", "music:tarantallegra sonorus",
            "door:alohomora colloportus", "heal:episkey vulnera_sanentur rennervate patronus", "change:vera_verto duro geminio engorgio reducio evanesco piertotum_locomotor", "light:lumos lumos_solem revelio"}) { String[] p = s.split(":"); for (String id : p[1].split(" ")) CAST.put(id, p[0]); }
    }
    static void tick() { NOW.clear(); }
    static void burst(String name, V3 at, float scale) {
        if (name.startsWith("cast.")) { String id = name.substring(5); String own = "vfx.cast." + id; if (Sounds.known(own)) play(own, at, .85f, 1); else play("vfx.cast." + CAST.getOrDefault(id, "charm"), at, .7f, .85f + (id.hashCode() & 15) * .02f); return; }
        if (name.startsWith("hit.")) name = Looks.of(name.substring(4)).impact();
        if (name.startsWith("tell_")) { play("vfx.tell." + name.substring(5), at, 1.2f, 1); return; }
        if (name.equals("none")) return; if (!Bursts.NAMES.contains(name)) name = "sparkle";
        play("vfx.burst." + name, at, Math.clamp(.55f + .3f * scale, .4f, 1.6f), Math.clamp(1.08f - .06f * scale, .75f, 1.1f));
    }
    /** At most two of a kind in one tick. */
    static void play(String event, V3 at, float volume, float pitch) {
        Minecraft mc = Minecraft.getInstance(); if (mc.level == null || !Sounds.known(event) || NOW.merge(event, 1, Integer::sum) > 2) return;
        mc.level.playLocalSound(at.x(), at.y(), at.z(), Sounds.event(event), Sounds.source(event), volume, pitch * (.96f + mc.level.getRandom().nextFloat() * .08f), at.sub(EntityBody.v(mc.gameRenderer.mainCamera().position())).len() > 24);
    }
    static void here(String event, float volume, float pitch) { Minecraft mc = Minecraft.getInstance(); if (mc.player != null) mc.level.playLocalSound(mc.player, Sounds.event(event), SoundSource.AMBIENT, volume, pitch); }
}
