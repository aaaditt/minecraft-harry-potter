package dev.saga.story.script;

import dev.saga.core.api.Subject;

import java.util.List;

/** What people do for a player at any time, story or not: a wand, a house, a favourite subject, the other half of the mirror. Latecomers use the same doors. */
public final class Services {
    private Services() {}
    static final String[] WANDS = {"four_houses:unicorn_hair_wand", "four_houses:dragon_heartstring_wand", "four_houses:phoenix_feather_wand"}, HOUSES = {"gryffindor", "hufflepuff", "ravenclaw", "slytherin"};
    /** True if this talk was about one of these things. */
    public static boolean talk(World w, Hero h, String who) {
        if (who.equals("ollivander") && !h.has("wand")) { wand(w, h, 1, new int[3]); return true; }
        if (who.equals("hat") && h.house() == null) { if (w.now() >= 0) sort(w, h, 0, new int[4]); return true; }
        if (who.equals("ottilie") && half(w, h)) {
            ask(w, h, who, "half.ottilie", i -> { w.flag("half_with_ottilie", false); w.flag("half_handed", true); h.flag("mirror", true); h.flag("mirror_holder", true); }); return true;
        }
        return false;
    }
    /** The second player came later: Ottilie has kept the other half. */
    public static boolean half(World w, Hero h) { return w.flag("half_with_ottilie") && w.party().size() > 1 && !h.flag("mirror_holder") && w.stage().ordinal() > dev.saga.core.api.Stage.C1_MIRROR.ordinal() && w.stage().chapter <= 6; }
    private static void ask(World w, Hero h, String who, String scene, java.util.function.IntConsumer then) {
        if (!w.talking(h)) w.open(h, who, scene, i -> { if (i >= 0) then.accept(i); });
    }
    /** Four questions; the first two wands are wrong and say so. */
    private static void wand(World w, Hero h, int q, int[] score) {
        ask(w, h, "ollivander", "wand.q" + q, i -> {
            score[i % 3]++;
            var at = w.path("story.wand_counter.shelves");
            if (q == 2 || q == 3) { var s = at.get((q - 2) % at.size()); w.fx(q == 2 ? "explosion" : "dust", s.add(0, 1.5, 0), 0xFFC8B090, 1.5f); w.shake(s, .5f, 12); w.sound("vfx.burst.rubble", s, 1, q == 2 ? 1 : 1.3f); }
            if (q < 4) { wand(w, h, q + 1, score); return; }
            int best = 0; for (int k = 1; k < 3; k++) if (score[k] > score[best]) best = k;
            String wand = WANDS[best]; w.wand(h, wand); w.fx("sun", h.pos().add(0, 1.4, 0), 0xFFFFD98A, 2); w.sound("vfx.mood.choir", h.pos(), 1, 1); w.say(List.of(h), "wand.chosen" + best);
        });
    }
    private static void sort(World w, Hero h, int q, int[] score) {
        String s = q > 0 ? "sort.q" + q : h.flag("toad") || w.flag("toad_found") ? "sort.toad" : w.num("grindylows") >= 3 ? "sort.lake" : "sort.plain";
        ask(w, h, "hat", s, i -> {
            if (q > 0) score[i % 4]++;
            if (q < 4) { sort(w, h, q + 1, score); return; }
            int best = i % 4; for (int k = 0; k < 4; k++) if (score[k] > score[best]) best = k;
            w.sort(h, HOUSES[best]); w.say(w.here().stream().filter(x -> x.pos().distanceTo(h.pos()) < 48).toList(), "sort." + HOUSES[best]); w.fx("confetti", h.pos().add(0, 2, 0), 0xFFFFD98A, 2);
        });
    }
    private static final Subject[] ORDER = {Subject.CHARMS, Subject.DEFENCE, Subject.FLYING, Subject.POTIONS, Subject.HERBOLOGY, Subject.CREATURES, Subject.ASTRONOMY, Subject.TRANSFIGURATION, Subject.DUELLING};
    /** Nine subjects on three pages; the last answer turns the page. */
    public static void favourite(World w, Hero h, String who, int page) {
        ask(w, h, who, "favourite." + (page + 1), i -> { if (i == 3) favourite(w, h, who, (page + 1) % 3); else w.favourite(h, ORDER[page * 3 + i]); });
    }
    public static final String[] PICTURES = {"c1_mirror", "c2_flight", "c3_lights", "c3_shore", "c4_ball", "c5_club"};
    /** Which picture goes back to the glass, chosen alone. */
    public static void picture(World w, Hero h, int page) {
        ask(w, h, "glass", "picture." + (page + 1), i -> { if (i == 3) picture(w, h, 1 - page); else { String p = PICTURES[page * 3 + i]; h.flag("picture_given." + p, true); h.flag("picture_given", true); w.say(List.of(h), "picture.given"); } });
    }
}
