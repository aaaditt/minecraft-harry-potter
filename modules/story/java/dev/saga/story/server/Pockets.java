package dev.saga.story.server;

import dev.saga.core.api.*;
import dev.saga.story.Lines;
import dev.saga.story.script.Hero;
import net.minecraft.core.Direction;
import net.minecraft.core.component.DataComponents;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.*;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.component.CustomModelData;
import net.minecraft.world.phys.Vec3;

import java.util.Comparator;
import java.util.List;

/** What the keepsakes do when they are used. */
public final class Pockets {
    private Pockets() {}
    private static void line(ServerPlayer p, String key, Object... args) { Dialogue.subtitle(List.of(p), new Dialogue.Line(Component.empty(), Lines.text(key, args), "neutral"), 80); }
    /** The nearest at school, first of all from the same story; else anybody. */
    private static ServerPlayer friend(ServerPlayer p) { return friends(p).stream().findFirst().orElse(null); }
    private static List<ServerPlayer> friends(ServerPlayer p) {
        return p.level().getServer().getPlayerList().getPlayers().stream().filter(q -> q != p && !q.isSpectator()).sorted(Comparator.comparing((ServerPlayer q) -> q.level() != p.level()).thenComparing(q -> !Company.together(p, q)).thenComparingDouble(q -> q.distanceToSqr(p))).toList();
    }

    public static void cracks(ItemStack s, ServerPlayer p) {
        Stagehand h = Director.hand(p); if (h == null) return; float n = Math.min(7, h.num("cracks")); CustomModelData now = s.get(DataComponents.CUSTOM_MODEL_DATA);
        if (n == 0 ? now != null : now == null || now.floats().isEmpty() || now.floats().getFirst() != n) { if (n == 0) s.remove(DataComponents.CUSTOM_MODEL_DATA); else s.set(DataComponents.CUSTOM_MODEL_DATA, new CustomModelData(List.of(n), List.of(), List.of(), List.of())); }
    }
    /** In chapter 6 it is also an ear: a wrong place, whispered, sends the patrol there. */
    public static void mirror(ServerPlayer p) {
        Stagehand h = Director.hand(p); Stage s = SagaState.get(p).stage();
        if (h != null && Saga.inHogwarts(p) && s == Stage.C6_RELICS && whisper(h, p)) return;
        if (s.ordinal() > Stage.C7_FOREST.ordinal()) { line(p, "mirror.dead"); return; }
        ServerPlayer q = friend(p); if (q == null || q.level() != p.level()) { line(p, "mirror.away"); return; }
        double d = p.distanceTo(q); Fx.beam(p.level(), "look_trace", p.getEyePosition().add(p.getLookAngle().scale(.6)), p.getEyePosition().add(q.getEyePosition().subtract(p.getEyePosition()).normalize().scale(4)), 0xFFDDE8FF, 40);
        if (d < 20) { line(p, "mirror.near", p.getName(), q.getName()); return; }
        Vec3 v = q.position().subtract(p.position()); Direction way = Direction.getApproximateNearest(v.x, 0, v.z);
        line(p, "mirror.far", p.getName(), q.getName(), Lines.text("mirror.blocks", (int) d, Lines.text("way." + way.getName())));
    }
    private static boolean whisper(Stagehand w, ServerPlayer p) {
        Hero h = w.hero(p); int done = 0; for (String r : List.of("locket", "cup", "diadem")) if (w.goalDone(r)) done++;
        if (w.num("whispered") > done || w.talking(h) || h.busy()) return false; int now = done;
        w.open(h, "glass", "whisper.ask", i -> { if (i < 0 || i > 2 || w.num("whispered") > now) return; w.num("whispered", now + 1); w.num("whisper", i + 1); SagaEvents.happened(p, "glass.whisper"); w.say(w.party(), "whisper.done"); });
        return true;
    }
    public static void egg(ServerPlayer p) {
        Stagehand h = Director.hand(p);
        if (p.isUnderWater()) { Fx.sound(p.level(), "story.egg_song", p.position(), 1, 1); if (h != null && Saga.inHogwarts(p)) h.say(List.of(h.hero(p)), "egg.water"); else { line(p, "egg.water.0"); } }
        else { Fx.sound(p.level(), "story.egg", p.position(), 1, 1); Fx.shake(p.level(), p.position(), .3f, 10); line(p, "egg.air"); }
    }
    public static void coin(ServerPlayer p) {
        List<ServerPlayer> all = friends(p); if (all.isEmpty() || !Saga.inHogwarts(p)) { line(p, "coin.nobody"); return; }
        line(p, "coin.called", p.getName(), all.size() == 1 ? all.getFirst().getName() : Stagehand.names(all.getFirst().getGameProfile().name(), all.stream().skip(1).map(q -> q.getGameProfile().name()).toList())); all.forEach(q -> call(p, q));
    }
    private static void call(ServerPlayer p, ServerPlayer q) {
        Fx.sound(q.level(), "mastery.coin", q.position(), 1, 1.2f);
        Dialogue.ask(q, Lines.text("ask.join", q.getName(), p.getName()), 30, a -> {
            if (a != 1 || q.hasDisconnected() || p.hasDisconnected() || !Saga.inHogwarts(p) || Skills.busy(q) || Bosses.fightOf(q) != null || Travel.refusal(q) != null) return;
            if (!Saga.inHogwarts(q)) { Anchors best = Anchors.ARRIVAL; for (Anchors x : Anchors.values()) if (x.travel && x.pos().distSqr(p.blockPosition()) < best.pos().distSqr(p.blockPosition())) best = x; Travel.force(q, best); return; }
            q.stopRiding(); Vec3 v = p.position(); q.teleportTo(p.level(), v.x, v.y, v.z, java.util.Set.of(), q.getYRot(), q.getXRot(), true); q.resetFallDistance(); Fx.burst(p.level(), "smoke_apparate", v.add(0, 1, 0), 0xFFE0B040, 1);
        });
    }
    public static void snitch(ServerPlayer p) {
        Stage s = SagaState.get(p).stage(); boolean wood = Saga.inHogwarts(p) && p.getX() < -150; line(p, s.ordinal() > Stage.C7_FOREST.ordinal() ? "snitch.open" : wood ? "snitch.wood" : "snitch.cold"); if (wood) Fx.sound(p.level(), "mastery.wings", p.position(), .5f, 1.5f);
    }
    public static void turner(ServerPlayer p) { line(p, SagaState.get(p).reached(Stage.C3_SHORE) && SagaState.get(p).stage() != Stage.C3_SHORE ? "turner.broken" : "turner.whole"); Fx.sound(p.level(), "mastery.dial", p.position(), .7f, 1.3f); }
    public static void stone(ServerPlayer p) {
        Stagehand h = Director.hand(p); int day = (int) (p.level().getServer().overworld().getGameTime() / 24000) + 1; var st = SagaState.get(p).player(p);
        if (h == null || !Saga.inHogwarts(p) || st.stat("stone_day") == day || h.where("reflection") != null) { line(p, "stone.tomorrow"); return; }
        st.addStat("stone_day", day - st.stat("stone_day")); st.setDirty(); Vec3 look = p.getLookAngle().multiply(1, 0, 1).normalize(), at = h.ground(p.position().add(look.scale(1.6)).add(look.z, 0, -look.x));
        h.place("reflection", at, p.position()); h.later(200, () -> h.hide("reflection")); h.say(List.of(h.hero(p)), "stone.figure"); Fx.sound(p.level(), "vfx.mood.choir", at, .6f, .8f);
    }
}
