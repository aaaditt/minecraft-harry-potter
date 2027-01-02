package dev.saga.score.client;

import dev.saga.core.api.Saga;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.score.Conductor;
import dev.saga.score.SagaScore;
import dev.saga.score.ScoreSounds;
import java.util.Collections;
import java.util.IdentityHashMap;
import java.util.Set;
import java.util.random.RandomGenerator;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.Identifier;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.monster.Enemy;

/** Plays what the {@link Conductor} wants in the menu and at Hogwarts, keeps the game's own music out of it there, and steps back for fights, records, talk and scenes. Other dimensions keep the game's music. */
final class Orchestra {
    private Orchestra() {}
    private static final float LEVEL = .62f, TALK = .34f;
    private static final Conductor CONDUCTOR = new Conductor(RandomGenerator.getDefault());
    /** Music of somebody else that was started while we listened. */
    private static final Set<SoundInstance> OTHERS = Collections.newSetFromMap(new IdentityHashMap<>());
    private static Voice voice; private static String playing; private static int ticks, startedAt, threat, hurt; private static boolean listening, world;

    static void leave() { CONDUCTOR.leave(); quiet(30); OTHERS.clear(); threat = hurt = 0; }
    private static void quiet(int fade) { if (voice != null) voice.end(fade); voice = null; playing = null; }
    static void tick(Minecraft mc) {
        if (!listening) { listening = true; mc.getSoundManager().addListener((s, set, range) -> { if (foreign(s)) OTHERS.add(s); }); }
        boolean menu = mc.level == null, here = Around.here(mc); if (!menu && !here) { if (world || playing != null) { world = false; leave(); } return; }
        if (here != world) { world = here; leave(); }
        mc.getMusicManager().stopPlaying(); ticks++; if (mc.player != null && mc.player.hurtTime > 0) hurt = 120; else if (hurt > 0) hurt--;
        if (ticks % 20 != 0) { if (ticks % 5 == 0) level(mc); return; }
        if (mc.options.getFinalSoundSourceVolume(SoundSource.MUSIC) <= 0) { if (playing != null) { quiet(1); CONDUCTOR.lost(); } return; }
        if (voice != null && ticks - startedAt > 40 && !voice.isStopped() && !mc.getSoundManager().isActive(voice)) { voice = null; playing = null; CONDUCTOR.lost(); }
        if (here && mc.isPaused()) return;
        CONDUCTOR.second(scene(mc, menu)); String want = CONDUCTOR.now(); if (java.util.Objects.equals(want, playing)) return;
        quiet(CONDUCTOR.fade()); if (want == null) return;
        voice = new Voice(SagaScore.sound("music." + want), SoundSource.MUSIC, null, ScoreSounds.MUSIC.get(want).loop(), goal(mc), CONDUCTOR.fade()); playing = want; startedAt = ticks; mc.getSoundManager().play(voice);
    }
    private static void level(Minecraft mc) { if (voice != null && ticks - startedAt > 60) voice.to(goal(mc), 30); }
    private static float goal(Minecraft mc) { return mc.level != null && (ClientSaga.inCinematic() || Pages.talking(mc)) ? TALK : LEVEL; }
    private static boolean foreign(SoundInstance s) { Identifier id = s.getIdentifier(); return s.getSource() == SoundSource.RECORDS || s.getSource() == SoundSource.MUSIC && !id.getNamespace().equals("minecraft") && !id.getPath().startsWith("score."); }
    private static Conductor.Scene scene(Minecraft mc, boolean menu) {
        double calm = switch (mc.options.musicFrequency().get()) { case DEFAULT -> 1; case FREQUENT -> .5; case CONSTANT -> .1; };
        if (menu) return new Conductor.Scene(true, false, "", false, "", "", false, false, false, calm);
        OTHERS.removeIf(s -> !mc.getSoundManager().isActive(s)); Around a = Around.look(mc);
        boolean other = OTHERS.stream().anyMatch(s -> s.getSource() == SoundSource.MUSIC || s.isRelative() || mc.player.distanceToSqr(s.getX(), s.getY(), s.getZ()) < 56 * 56);
        Entity ride = mc.player.getVehicle(); boolean flying = ride != null && !ride.onGround() && BuiltInRegistries.ENTITY_TYPE.getKey(ride.getType()).getPath().contains("broom");
        if (!ClientSaga.inCinematic() && !mc.player.isSpectator() && threatened(mc)) threat = Math.min(threat + 1, 8); else if (threat > 0) threat--; if (threat == 2 && !dangerous) dangerous = true; if (threat == 0) dangerous = false;
        return new Conductor.Scene(false, true, a.place(), a.night(), a.mood(), a.stage().id(), dangerous, flying, other, calm);
    }
    private static boolean dangerous;
    /** Somebody close means it: it is after someone, or you have just been hurt. */
    private static boolean threatened(Minecraft mc) {
        for (Entity e : mc.level.getEntities(mc.player, mc.player.getBoundingBox().inflate(15, 8, 15), e -> e instanceof Enemy && e instanceof LivingEntity v && v.isAlive() && !e.isInvisible())) if (hurt > 0 || e instanceof Mob m && m.isAggressive()) return true;
        return false;
    }
    /** For tests and the log: what plays. */
    static String playing() { return playing; }
}
