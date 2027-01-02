package dev.saga.magic.client.ui;

import net.minecraft.nbt.CompoundTag;

/** The ladder on the changing-room wall. */
public final class LobbyView extends View {
    static final String[] HOUSE = {"gryffindor", "hufflepuff", "ravenclaw", "slytherin"}, ROLE = {"seeker", "keeper", "beater", "chaser"}; public static int[] order = {0, 1, 2, 3};
    /** In the order of SagaState.House and Game.Role; the client checks that at start. */
    public static String[] house = HOUSE, role = ROLE; public static int[] color = {0xFFAE1F2B, 0xFFE0B02E, 0xFF2B4C9B, 0xFF1F6B45};
    private final CompoundTag t; private int rival = -1, place = 3, side = -1; private boolean quick;
    public LobbyView(CompoundTag tag) { super(300, 226); t = tag; int mine = t.getIntOr("house", 0), n = t.getIntOr("beaten", 0); for (int i = 0; i < 4; i++) if (i != mine && (rival < 0 || (n >> rival & 1) != 0 && (n >> i & 1) == 0)) rival = i; }
    @Override public String title() { return "magic.hogwarts_saga.ui.ladder"; }
    @Override protected void paint() {
        panel(); center(c.tr(title()), x0 + w / 2, y0 + 8, INK); int mine = t.getIntOr("house", 0), n = t.getIntOr("beaten", 0), k = 0, bw = (w - 32) / 3;
        for (int i = 0; i < 4; i++) { if (i == mine) continue; int x = x0 + 12 + k++ * (bw + 4), y = y0 + 21; boolean on = rival == i; c.fill(x, y, bw, 56, on ? 0x40523C28 : hover(x, y, bw, 56) ? 0x28523C28 : 0x14523C28); frame(x, y, bw, 56, on ? WAX : FADED); c.fill(x + 1, y + 1, bw - 2, 5, color[i]); c.text(cut(c.tr("quidditch.hogwarts_saga.team." + house[i]), bw - 8), x + 4, y + 10, INK); para(k("style." + house[i]), x + 4, y + 22, bw - 8, FADED, 2); c.text((n >> i & 1) != 0 ? k("beaten") : k("not_beaten"), x + 4, y + 44, (n >> i & 1) != 0 ? WAX : FADED); hit(x, y, bw, 56, "rival", i, c.tr("quidditch.hogwarts_saga.team." + house[i])); }
        c.text(k("place"), x0 + 12, y0 + 83, FADED); int rw = (w - 36) / 4; for (int i = 0; i < 4; i++) button(x0 + 12 + i * (rw + 4), y0 + 94, rw, c.tr("quidditch.hogwarts_saga.role." + role[i]), "role", i, place == i, !(quick && role[i].equals("seeker"))); para(k("role." + role[place]), x0 + 12, y0 + 112, w - 24, INK, 2);
        String f = t.getStringOr("friend", ""); int y = y0 + 136; if (!f.isEmpty()) { int fw = (w - 32) / 3; for (int i = -1; i < 2; i++) button(x0 + 12 + (i + 1) * (fw + 4), y, fw, i < 0 ? k("alone") : k(i == 0 ? "with" : "against", f), "side", i, side == i, true); } else c.text(k("no_friend"), x0 + 12, y + 3, FADED);
        button(x0 + 12, y0 + 155, (w - 28) / 2, k("full"), "full", 0, !quick, true); button(x0 + 16 + (w - 28) / 2, y0 + 155, (w - 28) / 2, k("short"), "short", 0, quick, true); para(k(quick ? "short_about" : "full_about"), x0 + 12, y0 + 173, w - 24, FADED, 2);
        String r = k("record", t.getIntOr("won", 0), t.getIntOr("played", 0)); int best = t.getIntOr("best", 0); c.text(cut(r + (best > 0 ? "  " + k("best", best) : ""), w - 100), x0 + 12, y0 + h - 20, INK); button(x0 + w - 82, y0 + h - 24, 70, k("start"), "start", 0, false, rival >= 0);
    }
    @Override public void act(String a, int n) { switch (a) { case "rival" -> rival = n; case "role" -> place = n; case "side" -> side = n; case "full" -> quick = false; case "short" -> { quick = true; if (role[place].equals("seeker")) place = 3; } case "start" -> { send("lobby_start", "rival", rival, "role", place, "side", side, "quick", quick); out.close(); } default -> {} } }
}
