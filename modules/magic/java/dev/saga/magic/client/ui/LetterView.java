package dev.saga.magic.client.ui;

import net.minecraft.nbt.CompoundTag;

import java.util.List;

/** The paper itself. */
public final class LetterView extends View {
    private final CompoundTag tag; private final StringBuilder text; private final boolean sealed, howler;
    public LetterView(CompoundTag t) { super(210, 226); tag = t; sealed = t.getBooleanOr("sealed", false) || !t.getStringOr("key", "").isEmpty(); howler = t.getBooleanOr("howler", false); text = new StringBuilder(t.getStringOr("text", "")); }
    @Override public String title() { return howler ? "item.hogwarts_saga.howler" : "item.hogwarts_saga.enchanted_letter"; }
    @Override protected void paint() {
        c.sprite(howler ? "magic/howler_paper" : "magic/letter", x0, y0, w, h); String key = tag.getStringOr("key", ""), from = tag.getStringOr("from", ""), s = !key.isEmpty() ? c.tr(key) : text + (!sealed && age % 1 < 0.6 ? "_" : ""); int y = y0 + 20;
        for (String line : s.split("\n", -1)) { for (String x : c.wrap(line, w - 36)) { if (y > y0 + h - 46) break; c.text(x, x0 + 18, y, howler ? 0xFFF8E0D0 : INK); y += 10; } } if (!from.isEmpty()) { String f = k("signed", from); c.text(f, x0 + w - 18 - c.width(f), Math.min(y + 8, y0 + h - 36), howler ? 0xFFF0C0A8 : FADED); }
        if (sealed) button(x0 + w / 2 - 35, y0 + h - 24, 70, k("fold"), "close", 0, false, true); else { c.text(text.length() + " / " + limit(), x0 + 18, y0 + h - 21, howler ? 0xFFF0C0A8 : FADED); button(x0 + w - 88, y0 + h - 24, 70, k("done"), "close", 0, false, true); }
    }
    @Override public StringBuilder typing() { return sealed ? null : text; } @Override public boolean lines() { return true; }
    @Override public void act(String a, int n) { out.close(); }
    @Override public void closed() { if (!sealed) send("write", "hand", tag.getIntOr("hand", 0), "text", text.toString()); }
}
