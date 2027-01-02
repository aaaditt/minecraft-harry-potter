package dev.saga.magic.client.ui;

import net.minecraft.nbt.*;

import java.util.*;

/** The Marauder's Map: one flap for each storey, footprints with names on them. */
public final class MapView extends View {
    static final String[] ID = {"dungeons", "ground", "first", "third", "seventh", "towers", "outside"};
    private final CompoundTag t; private int storey; private ListTag who = new ListTag(); private float changed; private final Map<Integer, float[]> shown = new HashMap<>(); private final Map<Integer, List<float[]>> steps = new HashMap<>(); private float last;
    /** x0, z0, x1, z1 of the castle sheet and of the grounds, as in Footprints. */
    private static final int[] IN = {-112, -112, 112, 112}, OUT = {-400, -224, 368, 368};
    public static int[] houses = {0xFF9A2030, 0xFFA87A10, 0xFF23408A, 0xFF1C6040};
    public MapView(CompoundTag tag) { super(312, 230); t = tag; storey = t.getIntOr("storey", 1); }
    @Override public String title() { return "item.hogwarts_saga.marauders_map"; }
    public void prints(CompoundTag p) { if (p.getIntOr("storey", -1) == storey) who = p.getListOrEmpty("who"); }
    @Override protected void paint() {
        float open = t.getBooleanOr("fresh", false) && !t.getBooleanOr("hands", false) ? Math.min(1, age / 0.7f) : 1; open = 1 - (1 - open) * (1 - open); int full = w; int bw = Math.max(24, (int) (w * open)), bx = x0 + (w - bw) / 2; c.sprite("magic/map", bx, y0, bw, h); if (open < 1) return; float dt = Math.clamp(age - last, 0, 0.1f); last = age;
        int insult = t.getIntOr("insult", 0); if (insult > 0) { int y = y0 + 44; for (int i = 0; i < 4; i++) { if (age < 1 + i * 1.1f) break; y = para(k("insult." + insult + "." + i), x0 + 30, y, w - 60, INK, 3) + 8; } button(x0 + w / 2 - 35, y0 + h - 26, 70, k("fold"), "close", 0, false, true); return; }
        if (t.getBooleanOr("fresh", false) && age < 3) { center(k("cover1"), x0 + w / 2, y0 + 78, INK); int y = y0 + 94; for (String s : c.wrap(k(t.getBooleanOr("names", false) ? "cover_names" : "cover"), w - 60)) { center(s, x0 + w / 2, y, INK); y += 11; } center(k("cover2"), x0 + w / 2, y + 6, FADED); return; }
        int tw = (full - 24) / ID.length; for (int i = 0; i < ID.length; i++) { int x = x0 + 12 + i * tw; boolean on = i == storey; c.fill(x, y0 + 7, tw - 2, 13, on ? 0x50523C28 : hover(x, y0 + 7, tw - 2, 13) ? 0x30523C28 : 0x14523C28); String s = cut(k("storey_short." + ID[i]), tw - 4); c.text(s, x + (tw - 2 - c.width(s)) / 2, y0 + 10, on ? WAX : INK); hit(x, y0 + 7, tw - 2, 13, "storey", i, k("storey." + ID[i])); }
        int[] r = storey == 6 ? OUT : IN; int ah = h - 34, aw = w - 20; float scale = Math.min((float) aw / (r[2] - r[0]), (float) ah / (r[3] - r[1])); int iw = Math.round((r[2] - r[0]) * scale), ih = Math.round((r[3] - r[1]) * scale), ix = x0 + (w - iw) / 2, iy = y0 + 23 + (ah - ih) / 2; c.image("textures/gui/map/" + ID[storey] + ".png", ix, iy, iw, ih, Canvas.alpha(-1, Math.min(1, (age - changed) * 3)));
        ListTag ps = t.getListOrEmpty("passages"); for (int i = 0; i < ps.size(); i++) { CompoundTag p = ps.getCompoundOrEmpty(i); if (p.getIntOr("s", -1) != storey) continue; int x = ix + Math.round((p.getIntOr("x", 0) - r[0]) * scale), y = iy + Math.round((p.getIntOr("z", 0) - r[1]) * scale); c.fill(x - 3, y, 7, 1, WAX); c.fill(x, y - 3, 1, 7, WAX); if (hover(x - 4, y - 4, 9, 9)) tip = k("passage"); }
        Set<Integer> seen = new HashSet<>(); List<int[]> names = new ArrayList<>(); List<Object[]> labels = new ArrayList<>(); for (int i = 0; i < who.size(); i++) {
            CompoundTag p = who.getCompoundOrEmpty(i); int id = p.getIntOr("id", 0); seen.add(id); float gx = p.getFloatOr("x", 0), gz = p.getFloatOr("z", 0); float[] s = shown.computeIfAbsent(id, z -> new float[]{gx, gz}); float f = Math.min(1, dt * 4); s[0] += (gx - s[0]) * f; s[1] += (gz - s[1]) * f; List<float[]> st = steps.computeIfAbsent(id, z -> new ArrayList<>()); float[] e = st.isEmpty() ? null : st.getLast(); float yaw = (float) Math.toRadians(p.getFloatOr("yaw", 0)); if (e == null || Math.hypot(e[0] - s[0], e[1] - s[1]) * scale > 4) { float dir = e == null ? yaw : (float) Math.atan2(-(s[0] - e[0]), s[1] - e[1]); st.add(new float[]{s[0], s[1], dir, age, st.size() % 2 == 0 ? 1 : -1}); if (st.size() > 6) st.removeFirst(); }
            int kind = p.getIntOr("kind", 2), of = p.getIntOr("house", -1), col = of >= 0 && of < 4 ? houses[of] : kind == 0 ? WAX : INK; for (float[] q : st) { float a = q == st.getLast() ? 1 : Math.clamp(1 - (age - q[3]) / 6, 0, 0.8f); if (a <= 0) continue; c.push(); c.move(ix + (q[0] - r[0]) * scale, iy + (q[1] - r[1]) * scale); c.turn(q[2] + (float) Math.PI); c.sprite("magic/print", q[4] > 0 ? 0 : -3, -2, 3, 5, Canvas.alpha(col, a)); c.pop(); }
            String n = cut(c.text(p.get("name")), 110); int x = ix + Math.round((s[0] - r[0]) * scale), y = iy + Math.round((s[1] - r[1]) * scale), nw = c.width(n) + 8, nh = 11, nx = x, ny = y; int[][] at = {{x - nw / 2, y + 5}, {x - nw / 2, y - 16}, {x + 6, y - 5}, {x - nw - 6, y - 5}, {x - nw / 2, y + 17}, {x - nw / 2, y - 28}, {x + 10, y + 8}, {x - nw - 10, y + 8}, {x + 10, y - 18}, {x - nw - 10, y - 18}, {x - nw / 2, y + 29}, {x - nw / 2, y - 40}}; int best = Integer.MAX_VALUE;
            for (int q = 0; q < at.length && best > 0; q++) { int ax = Math.clamp(at[q][0], x0 + 9, Math.max(x0 + 9, x0 + w - 9 - nw)), ay = Math.clamp(at[q][1], iy - 2, y0 + h - 20), bad = 0; for (int[] o : names) bad += Math.max(0, Math.min(ax + nw, o[0] + o[2]) - Math.max(ax, o[0]) + 1) * Math.max(0, Math.min(ay + nh, o[1] + nh) - Math.max(ay, o[1]) + 1); if (bad < best) { best = bad; nx = ax; ny = ay; } }   // the scroll looks for a free place around the feet
            names.add(new int[]{nx, ny, nw}); labels.add(new Object[]{n, nx, ny, nw, col, x, y});
        }
        for (Object[] o : labels) { int nx = (int) o[1], ny = (int) o[2], nw = (int) o[3], col = (int) o[4], x = (int) o[5], y = (int) o[6], mid = Math.clamp(x, nx + 4, nx + nw - 4); if (ny > y + 8) c.fill(mid, y + 3, 1, ny - y - 3, 0x806B5540); else if (ny + 11 < y - 6) c.fill(mid, ny + 11, 1, y - 3 - ny - 11, 0x806B5540); scroll((String) o[0], nx, ny, nw, col); }
        shown.keySet().retainAll(seen); steps.keySet().retainAll(seen);
    }
    /** A strip of parchment with rolled ends. */
    private void scroll(String n, int x, int y, int w, int col) { c.fill(x + 1, y + 1, w, 11, 0x38201408); c.fill(x + 2, y, w - 4, 11, 0xFFF3E6C6); c.fill(x + 2, y, w - 4, 1, 0xFFA8845A); c.fill(x + 2, y + 10, w - 4, 1, 0xFF8A6A42); for (int e : new int[]{x, x + w - 3}) { c.fill(e, y - 1, 3, 13, 0xFF8A6A42); c.fill(e + 1, y, 1, 11, 0xFFE2CC9C); } c.text(n, x + 4, y + 2, col); }
    @Override public void act(String a, int n) { if (a.equals("close")) { out.close(); return; } storey = n; who = new ListTag(); shown.clear(); steps.clear(); changed = age; out.sound("minecraft:item.book.page_turn", 1.2f); send("map_storey", "storey", n); }
    @Override public void scroll(int d) { if (t.getIntOr("insult", 0) == 0) act("storey", Math.floorMod(storey + d, ID.length)); }
    @Override public void closed() { send("map_close"); }
}
