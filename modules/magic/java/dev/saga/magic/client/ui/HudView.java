package dev.saga.magic.client.ui;

import java.util.List;

/** Everything this module shows over the open world. State in, picture out; Hud fills the state. */
public final class HudView {
    /** One place of the loadout. ready 0 to 1; icon null = empty. */
    public record Slot(String icon, float ready, boolean wand, boolean now) {}
    public static final class State {
        public List<Slot> slots = List.of(); public String spell = ""; public float bolt = 1, ward = 1; public boolean digits, disabled; public float named;       // named: 0 to 1 while the name of the chosen spell is shown
        public float stamina = -1; public boolean boosting; public float cloak = -1;
        public String say = ""; public float sayAge = 99;
        public Match match; public Beam beam; public List<Arrow> arrows = List.of();
    }
    public static final class Match { public String home, rival; public int homeColor, rivalColor, a, b, left, role, want = -1; public boolean mine, ours, theirs, out, extra; public float caught, charge = -1; public int pause; public String keyUse = "", keyPass = "", keyRole = ""; }
    /** mode: tap, pulse, hold. beat 0 to 1 within one pulse. */
    public static final class Beam { public float balance = 0.5f, ready, beat; public int left; public String mode = "tap", key = ""; public boolean good; }
    /** Points to something beside or behind you. angle: radians, 0 = up. */
    public record Arrow(float angle, int color, String label) {}
    private Canvas c;
    public void draw(Canvas canvas, int w, int h, State s, float time) {
        c = canvas; if (!s.slots.isEmpty()) spells(w, h, s); if (s.stamina >= 0) { int x = Math.min(w / 2 + 95, w - 64), y = h - 10; c.fill(x, y, 60, 6, 0x90100C0A); c.fill(x + 1, y + 1, Math.round(58 * s.stamina), 4, s.boosting ? 0xFFFFF1C0 : s.stamina < 0.99f ? 0xFF4A90B0 : 0xFF6EC1E4); }
        if (s.cloak >= 0) { int x = w / 2 - 20, y = h / 2 + 8; c.fill(x, y, 40, 3, 0x90100C0A); c.fill(x, y, Math.round(40 * s.cloak), 3, s.cloak < 0.2f ? 0xFFE08070 : 0xFFC8D2F0); }
        for (Arrow a : s.arrows) { float r = Math.min(w, h) * 0.24f; c.push(); c.move(w / 2f, h / 2f); c.turn(a.angle); c.move(0, -r); c.sprite("magic/arrow", -5, -5, 11, 9, a.color); c.pop(); if (!a.label.isEmpty()) { int x = w / 2 + (int) (Math.sin(a.angle) * (r - 13)), y = h / 2 - (int) (Math.cos(a.angle) * (r - 13)); c.text(a.label, x - c.width(a.label) / 2, y - 4, 0xFFF3E9D2, true); } }
        if (s.match != null) match(w, h, s.match); if (s.beam != null) beam(w, h, s.beam, time);
        if (s.sayAge < 4 && !s.say.isEmpty()) { float a = Math.min(1, Math.min(s.sayAge * 6, (4 - s.sayAge) * 2)); List<String> l = c.wrap(s.say, Math.min(260, w - 40)); int y = h - 84 - l.size() * 10; for (String t : l) { int tw = c.width(t); c.fill(w / 2 - tw / 2 - 4, y - 1, tw + 8, 10, Canvas.alpha(0x66100C0A, a)); if (a > 0.05f) c.text(t, w / 2 - tw / 2, y, Canvas.alpha(0xFFF3E9D2, a), true); y += 10; } }
    }
    /** In the box of The Four Houses: right -112 to -12, bottom -46 to -14. */
    private void spells(int w, int h, State s) {
        int x = w - 112, y = h - 46; if (s.named > 0 && !s.spell.isEmpty()) { int tw = c.width(s.spell); c.fill(w - 16 - tw, y - 12, tw + 6, 11, Canvas.alpha(0x66100C0A, s.named)); if (s.named > 0.05f) c.text(s.spell, w - 13 - tw, y - 10, Canvas.alpha(0xFFF3E9D2, s.named), true); }
        c.fill(x, y, 100, 32, 0x66100C0A); for (int i = 0; i < s.slots.size(); i++) {
            Slot t = s.slots.get(i); int q = t.now ? 22 : 18, sx = x + 2 + i * 24 + (24 - q) / 2, sy = y + 1 + (22 - q) / 2; c.sprite(t.now ? "magic/seal_on" : "magic/seal", sx, sy, q, q); if (t.icon == null) continue; int o = (q - 16) / 2; c.image(t.icon, sx + o, sy + o, 16, 16, t.wand && !s.disabled ? -1 : 0x60FFFFFF); if (t.ready < 1) { int n = Math.round((q - 2) * (1 - t.ready)); c.fill(sx + 1, sy + 1, q - 2, n, 0xB0100C0A); }
            if (s.digits) c.text("" + (i + 1), sx + q - 6, sy + q - 8, 0xFFFFE9B0, true);
        }
        dot(x + 6, y + 25, s.bolt, 0xFFE8DCC0); dot(x + 54, y + 25, s.ward, 0xFF9CCBFF);
    }
    /** The left one is the bolt, the right one the ward; their shapes differ, too. */
    private void dot(int x, int y, float ready, int col) { c.fill(x, y, 40, 3, 0x80302820); c.fill(x, y, Math.round(40 * ready), 3, ready >= 1 ? col : Canvas.alpha(col, 0.5f)); if (ready >= 1) c.fill(x - 3, y, 2, 3, col); }
    private void match(int w, int h, Match m) {
        int x = w / 2 - 70, y = 40; c.fill(x, y, 140, 15, 0x90100C0A); c.fill(x, y, 4, 15, m.homeColor); c.fill(x + 136, y, 4, 15, m.rivalColor); String a = "" + m.a, b = "" + m.b, t = (m.extra ? "+" : "") + m.left / 1200 + ":" + String.format("%02d", m.left / 20 % 60); c.text(a, x + 10, y + 4, 0xFFFFFFFF, true); c.text(b, x + 130 - c.width(b), y + 4, 0xFFFFFFFF, true); c.text(t, w / 2 - c.width(t) / 2, y + 4, m.extra || m.left < 600 ? 0xFFFFD27A : 0xFFF3E9D2, true); if (m.ours || m.theirs) c.sprite("magic/quaffle", m.ours ? x + 34 : x + 98, y + 4, 8, 8);
        String r = c.tr("quidditch.hogwarts_saga.role." + LobbyView.role[m.role]) + (m.want >= 0 && m.want != m.role ? " > " + c.tr("quidditch.hogwarts_saga.role." + LobbyView.role[m.want]) : ""); int ry = y + 17; c.text(r, w / 2 - c.width(r) / 2, ry, 0xFFC9BDA4, true);
        if (m.pause > 20) { String n = m.pause > 60 ? c.tr("magic.hogwarts_saga.ui.ready") : "" + (m.pause / 20); c.text(n, w / 2 - c.width(n) / 2, h / 2 - 40, 0xFFFFE9B0, true); }
        if (m.caught > 0) { int bx = w / 2 - 30, by = h / 2 + 22; c.fill(bx, by, 60, 5, 0x90100C0A); c.fill(bx + 1, by + 1, Math.round(58 * m.caught), 3, 0xFFFFD24A); } if (m.charge >= 0) { int bx = w / 2 - 20, by = h / 2 + 12; c.fill(bx, by, 40, 4, 0x90100C0A); c.fill(bx, by, Math.round(40 * m.charge), 4, m.charge >= 1 ? 0xFFFFE9B0 : 0xFFE08A3C); }
        String hint = m.mine ? c.tr("magic.hogwarts_saga.ui.hint_ball", m.keyUse, m.keyPass) : LobbyView.role[m.role].equals("beater") ? c.tr("magic.hogwarts_saga.ui.hint_beater", m.keyUse) : m.out && LobbyView.role[m.role].equals("seeker") ? c.tr("magic.hogwarts_saga.ui.hint_snitch") : m.pause > 0 ? c.tr("magic.hogwarts_saga.ui.hint_role", m.keyRole) : ""; if (!hint.isEmpty()) { int tw = c.width(hint); c.fill(w / 2 - tw / 2 - 3, h - 72, tw + 6, 10, 0x66100C0A); c.text(hint, w / 2 - tw / 2, h - 71, 0xFFF3E9D2, true); }
    }
    /** Two streams of light meet in a knot; where it stands says who is winning. */
    private void beam(int w, int h, Beam b, float time) {
        int half = Math.min(110, w / 2 - 12), x = w / 2 - half, y = h / 2 + 38, m = Math.round(half * 2 * Math.clamp(b.balance, 0.04f, 0.96f)); float push = b.good ? 1.5f : 1; for (int i = -8; i <= 8; i++) c.fill(x - 6, y + i, half * 2 + 12, 1, (int) (0x58 * (1 - Math.abs(i) / 9f)) << 24 | 0x0C080A);
        for (int i = 0; i < half * 2; i += 2) { boolean left = i < m; float far = Math.abs(i - m) / (float) half, near = Math.max(0, 1 - far * 4), run = left ? i - time * 70 : i + time * 70; int col = left ? 0xE8402C : 0x2FC05A, soft = left ? 0xFF9A6A : 0x9CFFB8, o = Math.round((float) Math.sin(run * 0.11) * (1.6f + near * 2.6f * push)), o2 = Math.round((float) Math.sin(run * 0.17 + 2) * (2.2f + near * 3)), q = 2 + Math.round(near * 2); c.fill(x + i, y + o - q - 1, 2, q * 2 + 3, 0x50000000 | col); c.fill(x + i, y + o - q + 1, 2, q * 2 - 1, 0xC0000000 | col); c.fill(x + i, y + o, 2, 1, 0xFFFFFFFF); c.fill(x + i, y + o2, 2, 1, 0xA0000000 | soft); }
        int kx = x + m; float beat = (float) Math.sin(time * 21) * 0.5f + 0.5f; c.fill(w / 2, y - 9, 1, 3, 0xB0FFFFFF); c.fill(w / 2, y + 7, 1, 3, 0xB0FFFFFF); for (int i = 9; i > 0; i -= 2) { int q = Math.round(i * (0.8f + 0.25f * beat) * push); int a = i == 1 ? 0xFF : 0x38 + (9 - i) * 10; c.fill(kx - q, y - q / 2, q * 2 + 1, q + 1, a << 24 | 0xFFF0B8); c.fill(kx - q / 2, y - q, q + 1, q * 2 + 1, a << 24 | 0xFFF0B8); } c.fill(kx - 2, y - 2, 5, 5, 0xFFFFFFFF);
        for (int i = 0; i < 8; i++) { float f = (time * 1.9f + i * 0.37f) % 1, a = i * 2.4f + (int) (time * 1.9f + i * 0.37f); int r = Math.round(6 + 16 * f); c.fill(kx + Math.round((float) Math.cos(a) * r), y + Math.round((float) Math.sin(a) * r * 0.7f), f < 0.5f ? 2 : 1, f < 0.5f ? 2 : 1, (int) (255 * (1 - f)) << 24 | (i % 2 == 0 ? 0xFFD27A : 0xFFFFFF)); }
        String t = b.ready > 0 ? c.tr("magic.hogwarts_saga.ui.beam_ready") : c.tr("magic.hogwarts_saga.ui.beam_" + b.mode, b.key); c.text(t, w / 2 - c.width(t) / 2, y + 15, 0xFFF3E9D2, true);
        if (b.mode.equals("pulse") && b.ready <= 0) { int px = w / 2, py = y - 30, r = Math.round(4 + 14 * (1 - b.beat)); c.sprite("magic/ring", px - 5, py - 5, 11, 11, 0xFFFFE9B0); c.sprite("magic/ring", px - r, py - r, r * 2 + 1, r * 2 + 1, b.good ? 0xFFFFFFFF : 0xFFC9BDA4); }
    }
}
