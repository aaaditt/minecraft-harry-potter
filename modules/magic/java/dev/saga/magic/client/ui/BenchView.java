package dev.saga.magic.client.ui;

import net.minecraft.nbt.CompoundTag;

import java.util.*;

/** Wood, core, then three strokes with the sanding paper: stop the mark in the light part of the grain. */
public final class BenchView extends View {
    private final List<String> woods; private final int cores; private int wood, core = -1, stroke = -1, good; private float from; private String said = "";
    /** Colours of the woods, filled by the client from the bench. */
    public static Map<String, Integer> colors = Map.of();
    public BenchView(CompoundTag t) { super(280, 200); String s = t.getStringOr("woods", ""); woods = s.isEmpty() ? List.of() : List.of(s.split(",")); cores = t.getIntOr("cores", 0); for (int i = 0; i < 3 && core < 0; i++) if ((cores >> i & 1) != 0) core = i; }
    @Override public String title() { return "block.hogwarts_saga.wandmakers_bench"; }
    /** -1 to 1; faster with every stroke. */
    static float mark(float t, int stroke) { return (float) Math.sin(t * (2.6 + stroke * 1.1)); }
    static final float GOOD = 0.24f;
    @Override protected void paint() {
        panel(); center(c.tr(title()), x0 + w / 2, y0 + 9, INK); if (woods.isEmpty() || cores == 0) { para(k(woods.isEmpty() ? "bench_wood" : "bench_core"), x0 + 16, y0 + 40, w - 32, INK, 6); return; }
        if (stroke < 0) {
            c.text(k("wood"), x0 + 14, y0 + 24, FADED); for (int i = 0; i < woods.size(); i++) { int x = x0 + 14 + i % 7 * 36, y = y0 + 36 + i / 7 * 24; c.fill(x, y, 34, 20, 0xFF000000 | colors.getOrDefault(woods.get(i), 0x8A6A40)); for (int g = 0; g < 4; g++) c.fill(x, y + 3 + g * 5, 34, 1, 0x30000000); frame(x, y, 34, 20, wood == i ? WAX : INK); if (wood == i) frame(x + 1, y + 1, 32, 18, LIGHT); String n = c.tr("magic.hogwarts_saga.wood." + woods.get(i)); if (hover(x, y, 34, 20)) tip = n; hit(x, y, 34, 20, "wood", i, n); }
            c.text(k("core"), x0 + 14, y0 + 88, FADED); String[] id = {"unicorn_hair", "dragon_heartstring", "phoenix_feather"}; for (int i = 0; i < 3; i++) { int x = x0 + 14 + i * 86; boolean has = (cores >> i & 1) != 0; c.fill(x, y0 + 100, 82, 22, core == i ? 0x40523C28 : 0x18523C28); frame(x, y0 + 100, 82, 22, core == i ? WAX : FADED); CompoundTag t = new CompoundTag(); t.putString("id", "hogwarts_saga:wand_core_" + id[i]); c.item(t, x + 3, y0 + 103); c.text(cut(c.tr("magic.hogwarts_saga.core_short." + i), 58), x + 21, y0 + 107, has ? INK : FADED); if (has) hit(x, y0 + 100, 82, 22, "core", i, c.tr("magic.hogwarts_saga.core." + i)); }
            c.text(cut(c.tr("magic.hogwarts_saga.wood." + woods.get(wood)) + ", " + c.tr("magic.hogwarts_saga.core." + core), w - 28), x0 + 14, y0 + 134, INK); para(k("bench_help"), x0 + 14, y0 + 148, w - 110, FADED, 3); button(x0 + w - 88, y0 + h - 26, 74, k("carve"), "begin", 0, false, true); return;
        }
        int bx = x0 + 30, bw = w - 60, y = y0 + 84; c.fill(bx, y, bw, 26, 0xFF000000 | colors.getOrDefault(woods.get(wood), 0x8A6A40)); for (int g = 0; g < 5; g++) c.fill(bx, y + 3 + g * 5, bw, 1, 0x28000000); int half = (int) (bw / 2f * GOOD); c.fill(bx + bw / 2 - half, y, half * 2, 26, 0x70FFF0C0); frame(bx, y, bw, 26, INK); for (int i = 0; i < 3; i++) { c.fill(x0 + w / 2 - 22 + i * 16, y0 + 122, 10, 6, i < stroke ? INK : 0x30523C28); }
        if (stroke < 3) { int m = bx + bw / 2 + (int) (mark(age - from, stroke) * (bw / 2 - 2)); c.fill(m - 1, y - 6, 3, 38, WAX); c.fill(m - 3, y - 8, 7, 3, WAX); center(k("stroke", stroke + 1), x0 + w / 2, y0 + 50, INK); hit(bx, y - 8, bw, 42, "cut", 0, k("cut")); } center(said, x0 + w / 2, y0 + 138, FADED); center(k("cut"), x0 + w / 2, y0 + 158, FADED);
    }
    @Override public void act(String a, int n) { switch (a) { case "wood" -> wood = n; case "core" -> core = n; case "begin" -> { stroke = 0; from = age; focus = 0; } case "cut" -> cut(); default -> {} } }
    private void cut() { if (stroke < 0 || stroke > 2 || age - from < 0.25f) return; boolean ok = Math.abs(mark(age - from, stroke)) <= GOOD; if (ok) good++; said = k(ok ? "fine" : "rough"); out.sound("hogwarts_saga:magic.sand", ok ? 1.3f : 0.8f); from = age; if (++stroke == 3) { send("make_wand", "core", core, "wood", woods.get(wood), "good", good); out.close(); } }
}
