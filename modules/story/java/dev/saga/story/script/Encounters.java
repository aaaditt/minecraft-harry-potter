package dev.saga.story.script;

import net.minecraft.world.phys.Vec3;

import java.util.*;

/**
 * Small things that happen beside the way, to followers and explorers alike: something lies there, flies past or hops off, or somebody stands there who has a problem of his own.
 * No task line, nothing that has to be done; who walks on misses nothing. One for each player every six to ten minutes, never while a scene is played close by.
 */
public final class Encounters {
    /** flees: how often it gets away before it lets itself be caught. people: who stands there; a kind with people and no model is only about them. */
    private record Kind(String id, String model, double lift, int flees, boolean outside, String reward, String... people) {}
    public static final String PROP = "enc_";
    private static final List<Kind> KINDS = List.of(
        new Kind("letter", "letter", .3, 0, false, "knuts*87"), new Kind("frog", "hogwarts_saga:chocolate_frog", .4, 3, false, "item:hogwarts_saga:chocolate_frog"),
        new Kind("page", "page", .3, 0, false, "points*2"), new Kind("coins", "coins", .2, 0, true, "knuts*145"),
        new Kind("toad", "toad", .3, 2, true, "points*3"), new Kind("feather", "feather", .9, 2, false, "item:minecraft:feather*3"),
        new Kind("lantern", "camp_lantern", .2, 0, true, "points*2"), new Kind("quill", "inkwell", .2, 0, false, "item:minecraft:ink_sac*2"),
        new Kind("flower", "orchid", .3, 0, true, "item:minecraft:blue_orchid"), new Kind("bottle", "bottle", .5, 0, true, "knuts*58"),
        new Kind("hover", "flying_book", 2.9, 0, false, "points*3", "student_3"), new Kind("firework", "rocket", .4, 0, true, "points*2", "student_4"),
        new Kind("lost", null, 0, 0, false, "points*3", "student_6"), new Kind("asleep", null, 0, 0, false, "item:hogwarts_saga:chocolate_frog", "student_10"),
        new Kind("quarrel", null, 0, 0, false, "knuts*116", "student_8", "student_9"));
    private static final class Going { final Kind k; final UUID who; Vec3 at; int left, until, leaving; Going(Kind k, UUID who, Vec3 at, int until) { this.k = k; this.who = who; this.at = at; this.until = until; left = k.flees; } }
    private final World w; private final Story story; private final Map<String, Going> going = new LinkedHashMap<>(); private final Map<UUID, Integer> next = new HashMap<>(), last = new HashMap<>();
    public Encounters(World w, Story story) { this.w = w; this.story = story; }
    /** Shorter waits, for tests. */
    public int from = 7200, spread = 4800;
    /** Where this player's own encounter is, or null. */
    public Vec3 of(Hero h) { Going g = going.get(PROP + h.id().toString().substring(0, 8)); return g == null || g.leaving > 0 ? null : g.at; }
    public static List<String> kinds() { return KINDS.stream().map(Kind::id).toList(); }

    private int pause() { return from + w.rng().nextInt(spread); }
    private void end(String id, Going g) { w.drop(id); for (String x : g.k.people) w.hide(x); }
    private Hero of(UUID id) { return w.here().stream().filter(x -> x.id().equals(id)).findFirst().orElse(null); }
    /** Every second. */
    public void tick() {
        for (var it = going.entrySet().iterator(); it.hasNext(); ) {
            var e = it.next(); Going g = e.getValue(); Hero h = of(g.who); boolean gone = Arrays.stream(g.k.people).anyMatch(x -> w.where(x) == null);
            if (g.leaving > 0 ? w.now() > g.leaving : h == null || gone || w.now() > g.until || h.pos().distanceTo(g.at) > 48 || story.sceneAt(g.at, 40)) { end(e.getKey(), g); it.remove(); continue; }
            if (g.leaving > 0) continue;
            if (g.k.id.equals("quarrel") && w.now() % 60 < 20) { boolean a = w.rng().nextBoolean(); String x = g.k.people[a ? 0 : 1], y = g.k.people[a ? 1 : 0]; w.pose(x, 4); w.pose(y, 0); w.beam("spell", w.where(x).add(0, 1.3, 0), w.where(y).add(a ? .8 : -.8, 1.6, 0), a ? 0xFFFF9A6A : 0xFF9ACBFF, 6); w.sound("mastery.touch", w.where(x), .4f, 1.3f); }
        }
        for (Hero h : w.here()) {
            int due = next.computeIfAbsent(h.id(), k -> w.now() + pause()); if (w.now() < due) continue;
            if (h.busy() || h.flying() || w.talking(h) || story.sceneAt(h.pos(), 72)) { next.put(h.id(), w.now() + 600); continue; }
            next.put(h.id(), w.now() + (begin(h) ? pause() : 400));
        }
    }
    private boolean begin(Hero h) {
        double a = Math.atan2(h.look().z, h.look().x) + (w.rng().nextDouble() - .5) * 1.6, r = 8 + w.rng().nextInt(6); Vec3 at = w.ground(h.pos().add(Math.cos(a) * r, 0, Math.sin(a) * r)); String id = PROP + h.id().toString().substring(0, 8);
        if (going.containsKey(id) || Math.abs(at.y - h.pos().y) > 5 || !w.room(at)) return false;
        boolean out = w.outside(at); List<Kind> can = KINDS.stream().filter(k -> (!k.outside || out) && Arrays.stream(k.people).allMatch(x -> w.where(x) == null)).toList(); int i = w.rng().nextInt(can.size()); if (last.getOrDefault(h.id(), -1) == KINDS.indexOf(can.get(i))) i = (i + 1) % can.size();
        Kind k = can.get(i); Vec3[] stand = new Vec3[k.people.length]; for (int n = 0; n < stand.length; n++) { stand[n] = w.ground(at.add(n * 3 - (k.model == null ? 0 : 1.2), 0, k.model == null ? 0 : 1)); if (!w.room(stand[n]) || Math.abs(stand[n].y - at.y) > 2) return false; }
        Vec3 up = at.add(0, k.lift, 0); if (k.lift > 2 && !w.air(up).equals(up)) return false;         // no room under the ceiling
        last.put(h.id(), KINDS.indexOf(k)); going.put(id, new Going(k, h.id(), at, w.now() + 2400));
        if (k.model != null) { w.prop(id, k.model, at.add(0, k.lift, 0), .6f, 0xFFFFFFFF, true, "enc." + k.id); if (k.id.equals("hover")) w.aim(id); }
        for (int n = 0; n < k.people.length; n++) { w.place(k.people[n], stand[n], k.people.length > 1 ? at.add(3 - n * 3, 0, 0) : k.model == null ? h.pos() : at); w.pose(k.people[n], k.id.equals("asleep") ? 1 : k.id.equals("hover") ? 4 : 0); }
        w.sound("mastery.ring", at, .35f, 1.5f); return true;
    }
    /** Paid once; people stay for a moment and walk off. */
    private void done(String id, Going g, Hero h) {
        g.leaving = w.now() + (g.k.people.length > 0 ? 200 : 1); w.drop(id); h.give(g.k.reward);
        for (String x : g.k.people) if (w.where(x) != null) { w.pose(x, 0); Vec3 d = w.where(x).subtract(h.pos()).multiply(1, 0, 1); w.walk(x, w.ground(w.where(x).add((d.length() < .1 ? new Vec3(1, 0, 0) : d.normalize()).scale(9))), .8); }
    }
    public boolean use(Hero h, String prop) {
        Going g = going.get(prop); if (g == null || g.leaving > 0) return false;
        if (g.left-- > 0) { double a = Math.atan2(g.at.z - h.pos().z, g.at.x - h.pos().x) + (w.rng().nextDouble() - .5); Vec3 to = w.ground(g.at.add(Math.cos(a) * 3.5, 0, Math.sin(a) * 3.5)); if (Math.abs(to.y - g.at.y) < 3) g.at = to; w.moveProp(prop, g.at.add(0, g.k.lift, 0)); w.sound("mastery.miss", g.at, .5f, 1.5f); return true; }
        switch (g.k.id) {
            case "firework" -> { w.fx("firework", g.at.add(0, 9, 0), 0xFFFF5AA0, 3); w.fx("firework", g.at.add(3, 11, 2), 0xFFFFC040, 3); w.sound("vfx.burst.explosion", g.at, .5f, 1.6f); }
            case "hover" -> { w.fx("sparkle", g.at.add(0, g.k.lift, 0), 0xFFBFD8FF, 1); w.sound("mastery.good", g.at, .8f, 1.1f); }
            default -> w.fx("dust", g.at.add(0, .4, 0), 0xFFFFE8B0, .6f);
        }
        w.say(List.of(h), "enc." + g.k.id); done(prop, g, h); return true;
    }
    /** Any spell or bolt that is aimed at the thing over somebody's head. */
    public boolean cast(Hero h) { for (var e : going.entrySet()) if (e.getValue().k.id.equals("hover") && e.getValue().leaving == 0 && Beats.aims(h, e.getValue().at.add(0, e.getValue().k.lift, 0), 16, 1)) return use(h, e.getKey()); return false; }
    /** Whoever comes first may help; the others hear that it is settled. */
    public boolean talk(Hero h, String who) {
        for (var e : going.entrySet()) {
            Going g = e.getValue(); if (!List.of(g.k.people).contains(who)) continue; if (g.leaving > 0) return true;
            if (g.k.model != null) { w.say(List.of(h), "enc." + g.k.id + ".ask"); return true; }
            w.open(h, who, "enc." + g.k.id + ".ask", i -> { if (i < 0 || g.leaving > 0 || going.get(e.getKey()) != g) return; w.say(List.of(h), "enc." + g.k.id + "." + i); done(e.getKey(), g, h); }); return true;
        }
        return false;
    }
}
