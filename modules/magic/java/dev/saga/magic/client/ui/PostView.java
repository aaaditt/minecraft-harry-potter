package dev.saga.magic.client.ui;

import net.minecraft.nbt.*;

import java.util.*;

/** The counter: what waits for you, and what you send. */
public final class PostView extends View {
    public CompoundTag tag; private boolean sending; private int who, top; private final StringBuilder text = new StringBuilder(); private final Set<Integer> slots = new LinkedHashSet<>(); private boolean write;
    /** Inventory slots 0 to 35 as item tags; empty tags for empty slots. */
    public static java.util.function.IntFunction<CompoundTag> bag = i -> new CompoundTag();
    public PostView(CompoundTag t) { super(300, 226); tag = t; sending = t.getListOrEmpty("waiting").isEmpty(); }
    @Override public String title() { return "magic.hogwarts_saga.ui.post"; }
    public void fresh(CompoundTag t) { tag = t; slots.clear(); }
    @Override protected void paint() {
        panel(); ListTag wait = tag.getListOrEmpty("waiting"), all = tag.getListOrEmpty("people"); button(x0 + 12, y0 + 8, 100, k("waiting", wait.size()), "tab", 0, !sending, true); button(x0 + 116, y0 + 8, 80, k("send"), "tab", 1, sending, true); c.fill(x0 + 10, y0 + 26, w - 20, 1, LINE);
        if (!sending) {
            if (wait.isEmpty()) { center(k("nothing_waits"), x0 + w / 2, y0 + 90, FADED); return; } int n = 12 * 6; for (int i = 0; i < Math.min(n, wait.size()); i++) { CompoundTag p = wait.getCompoundOrEmpty(i), it = p.getCompoundOrEmpty("item"); int x = x0 + 18 + i % 12 * 22, y = y0 + 34 + i / 12 * 22; c.sprite("magic/seal", x, y, 20, 20, 0xFFB09060); c.item(it, x + 2, y + 2); String l = k("from", c.itemName(it), p.getStringOr("from", "?")); if (hover(x, y, 20, 20)) tip = l; hit(x, y, 20, 20, "take", i, l); }
            c.text(k("take_help"), x0 + 14, y0 + h - 20, FADED); return;
        }
        if (all.isEmpty()) { para(k("nobody"), x0 + 16, y0 + 60, w - 32, FADED, 4); return; } who = Math.clamp(who, 0, all.size() - 1); c.text(k("to"), x0 + 14, y0 + 34, INK); int y = y0 + 31, bw = 88; top = Math.clamp(top, 0, Math.max(0, (all.size() - 1) / 2)); for (int i = 0; i < 2 && top * 2 + i < all.size(); i++) { int n = top * 2 + i; button(x0 + 40 + i * (bw + 4), y, bw, all.getCompoundOrEmpty(n).getStringOr("name", "?"), "who", n, who == n, true); } if (all.size() > 2) button(x0 + w - 44, y, 30, (top + 1) + "/" + ((all.size() + 1) / 2), "more", 0, false, true);
        c.fill(x0 + 14, y0 + 50, w - 28, 52, write ? 0x30FFFFFF : 0x18FFFFFF); frame(x0 + 14, y0 + 50, w - 28, 52, write ? WAX : FADED); if (text.isEmpty() && !write) c.text(k("write_here"), x0 + 18, y0 + 54, FADED); else { List<String> l = c.wrap(text + (write && age % 1 < 0.6 ? "_" : ""), w - 38); for (int i = Math.max(0, l.size() - 4), n = 0; i < l.size(); i++, n++) c.text(l.get(i), x0 + 18, y0 + 54 + n * 11, INK); } hit(x0 + 14, y0 + 50, w - 28, 52, "write", 0, k("write_here"));
        c.text(k("goods", slots.size(), 9), x0 + 14, y0 + 107, FADED); for (int i = 0; i < 36; i++) { int s = i < 27 ? i + 9 : i - 27, x = x0 + 14 + i % 12 * 22, yy = y0 + 118 + i / 12 * 22; CompoundTag it = bag.apply(s); c.sprite(slots.contains(s) ? "magic/seal_on" : "magic/seal", x, yy, 20, 20, 0xFFB09060); if (it.isEmpty()) continue; c.item(it, x + 2, yy + 2); if (hover(x, yy, 20, 20)) tip = c.itemName(it); hit(x, yy, 20, 20, "slot", s, c.itemName(it)); }
        button(x0 + w - 94, y0 + h - 24, 80, k("send_off"), "send", 0, false, !text.isEmpty() || !slots.isEmpty());
    }
    @Override public void act(String a, int n) { if (!a.equals("write")) write = false; switch (a) { case "tab" -> sending = n == 1; case "take" -> send("post_take", "index", n); case "who" -> who = n; case "more" -> top = (top + 1) % Math.max(1, (tag.getListOrEmpty("people").size() + 1) / 2); case "write" -> write = true; case "slot" -> { if (!slots.remove(n) && slots.size() < 9) slots.add(n); }
        case "send" -> { send("post_send", "to", tag.getListOrEmpty("people").getCompoundOrEmpty(who).getStringOr("id", ""), "text", text.toString(), "slots", slots.stream().mapToInt(i -> i).toArray()); text.setLength(0); slots.clear(); } default -> {} } }
    @Override public StringBuilder typing() { return write ? text : null; } @Override public boolean lines() { return false; } @Override public void typed() { write = false; }
}
