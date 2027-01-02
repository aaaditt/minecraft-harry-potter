import com.google.gson.*;
import dev.saga.core.api.*;
import dev.saga.core.api.Objectives.Objective;
import dev.saga.core.api.client.ClientSaga;
import dev.saga.guide.Net;
import dev.saga.guide.StageInfo;
import dev.saga.guide.client.*;
import dev.saga.guide.client.ui.*;
import net.minecraft.client.StringSplitter;
import net.minecraft.core.BlockPos;
import net.minecraft.locale.Language;
import net.minecraft.nbt.*;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.ComponentSerialization;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.network.chat.Style;
import net.minecraft.server.Bootstrap;
import net.minecraft.util.FormattedCharSequence;

import javax.imageio.ImageIO;
import java.awt.Color;
import java.awt.Font;
import java.awt.GradientPaint;
import java.awt.Graphics2D;
import java.awt.Rectangle;
import java.awt.RenderingHints;
import java.awt.Shape;
import java.awt.geom.AffineTransform;
import java.awt.image.BufferedImage;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.List;
import java.util.zip.ZipFile;

/**
 * Paints every page and HUD element of the guide into PNG files at several GUI sizes, with the real layout code, texts and sprites, and checks
 * that no button leaves the window, overlaps another, or cuts its label. It cannot show living portraits or item models (items are drawn from
 * vanilla textures, others as a box). See gen/preview.py for how to start it: args = assets folder, game jar, output folder.
 */
public class Preview {
    static Path assets, out; static ZipFile jar; static final int S = 2; static int problems, pictures;
    static final Map<String, BufferedImage> IMG = new HashMap<>(); static final Map<String, JsonObject> META = new HashMap<>();
    static BufferedImage ascii; static Font title; static final StringSplitter SPLIT = new StringSplitter(Preview::advance);
    static java.awt.FontMetrics tm;

    static boolean isTitle(Style s) { return s.getFont().equals(Canvas.TITLE.getFont()); }
    static float advance(int cp, Style s) {
        if (isTitle(s)) return cp == ' ' ? 4 : (float) title.getStringBounds(new String(Character.toChars(cp)), tm.getFontRenderContext()).getWidth();
        if (cp == ' ') return 4; if (cp > 255) return 6;
        int cx = cp % 16 * 8, cy = cp / 16 * 8; for (int x = 7; x >= 0; x--) for (int y = 0; y < 8; y++) if (ascii.getRGB(cx + x, cy + y) >>> 24 > 0) return x + 2 + (s.isBold() ? 1 : 0);
        return 4;
    }

    static class Pic implements Canvas {
        final int w, h; final BufferedImage im; final Graphics2D g; final ArrayDeque<AffineTransform> stack = new ArrayDeque<>(); final ArrayDeque<Shape> clips = new ArrayDeque<>();
        Pic(int w, int h) {
            this.w = w; this.h = h; im = new BufferedImage(w * S, h * S, BufferedImage.TYPE_INT_ARGB); g = im.createGraphics();
            g.setPaint(new GradientPaint(0, 0, new Color(0x6E8FB5), 0, h * S, new Color(0x4C6B45))); g.fillRect(0, 0, w * S, h * S); g.scale(S, S);
            for (int i = 0; i < w; i += 32) { g.setColor(i / 32 % 2 == 0 ? new Color(0x7A7468) : new Color(0x9A9484)); g.fillRect(i, h / 2 + (i * 7 % 40), 30, h); }
        }
        public int w() { return w; } public int h() { return h; }
        public void fill(int a, int b, int c, int d, int col) { if (c <= a || d <= b) return; g.setColor(new Color(col, true)); g.fillRect(a, b, c - a, d - b); }
        public void sprite(String n, int x, int y, int sw, int sh, int col) {
            BufferedImage i = IMG.computeIfAbsent(n, k -> read(assets.resolve("textures/gui/sprites/ui/" + k + ".png"))); if (i == null) { bad("no sprite " + n); return; }
            BufferedImage t = tint(i, col); JsonObject m = META.computeIfAbsent(n, k -> meta(assets.resolve("textures/gui/sprites/ui/" + k + ".png.mcmeta")));
            if (!m.has("border")) { g.drawImage(t, x, y, sw, sh, null); return; }
            JsonElement b = m.get("border"); int l, r, u, d; if (b.isJsonObject()) { var o = b.getAsJsonObject(); l = o.get("left").getAsInt(); r = o.get("right").getAsInt(); u = o.get("top").getAsInt(); d = o.get("bottom").getAsInt(); } else l = r = u = d = b.getAsInt();
            l = Math.min(l, sw / 2); r = Math.min(r, sw / 2); u = Math.min(u, sh / 2); d = Math.min(d, sh / 2); int iw = m.get("width").getAsInt(), ih = m.get("height").getAsInt(), q = i.getWidth() / iw;      // q file pixels to one GUI pixel
            if (m.has("stretch_inner")) { int[] dx = {x, x + l, x + sw - r, x + sw}, dy = {y, y + u, y + sh - d, y + sh}, sx = {0, l, iw - r, iw}, sy = {0, u, ih - d, ih}; for (int a = 0; a < 3; a++) for (int c = 0; c < 3; c++) g.drawImage(t, dx[a], dy[c], dx[a + 1], dy[c + 1], sx[a] * q, sy[c] * q, sx[a + 1] * q, sy[c + 1] * q, null); return; }
            int[] dx = {x, x + l, x + sw - r, x + sw}, dy = {y, y + u, y + sh - d, y + sh}, sx = {0, l, iw - r, iw}, sy = {0, u, ih - d, ih};
            for (int a = 0; a < 3; a++) for (int c = 0; c < 3; c++) for (int px = dx[a]; px < dx[a + 1]; px += Math.max(1, sx[a + 1] - sx[a])) for (int py = dy[c]; py < dy[c + 1]; py += Math.max(1, sy[c + 1] - sy[c])) {   // the game repeats the middle
                int cw = Math.min(dx[a + 1] - px, sx[a + 1] - sx[a]), ch = Math.min(dy[c + 1] - py, sy[c + 1] - sy[c]); g.drawImage(t, px, py, px + cw, py + ch, sx[a] * q, sy[c] * q, (sx[a] + cw) * q, (sy[c] + ch) * q, null); }
        }
        public void art(String n, int x, int y, int w, int h, int col) {
            BufferedImage i = IMG.computeIfAbsent("art:" + n, k -> read(assets.resolve("textures/gui/art/" + n + ".png"))); if (i == null) { bad("no art " + n); return; }
            BufferedImage t = tint(i, col); for (; t.getWidth() > w * S * 2; ) { BufferedImage q = new BufferedImage(Math.max(1, t.getWidth() / 2), Math.max(1, t.getHeight() / 2), 2); Graphics2D z = q.createGraphics(); z.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BILINEAR); z.drawImage(t, 0, 0, q.getWidth(), q.getHeight(), null); t = q; if (t.getWidth() < 4) break; }
            g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BILINEAR); g.drawImage(t, x, y, w, h, null); g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_NEAREST_NEIGHBOR);
        }
        public void text(FormattedCharSequence s, int x, int y, int col, boolean shadow) {
            if (shadow) glyphs(s, x + 1, y + 1, col & 0xFF000000 | (col >> 2 & 0x3F3F3F)); glyphs(s, x, y, col);
        }
        void glyphs(FormattedCharSequence s, int x, int y, int col) {
            float[] at = {x};
            s.accept((i, st, cp) -> {
                if (isTitle(st)) { g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON); g.setRenderingHint(RenderingHints.KEY_FRACTIONALMETRICS, RenderingHints.VALUE_FRACTIONALMETRICS_ON); g.setFont(title); g.setColor(new Color(col, true)); g.drawString(new String(Character.toChars(cp)), at[0], y + 7f); }
                else if (cp != ' ') { if (cp > 255) bad("character outside the simple font: " + new String(Character.toChars(cp))); int cx = cp % 16 * 8, cy = cp / 16 * 8; AffineTransform k = g.getTransform(); g.translate(at[0], 0); g.drawImage(tint(ascii, col), 0, y, 8, y + 8, cx, cy, cx + 8, cy + 8, null); g.setTransform(k); }
                at[0] += advance(cp, st); return true;
            });
        }
        public int width(FormattedText t) { return (int) Math.ceil(SPLIT.stringWidth(t)); }
        public List<FormattedCharSequence> split(FormattedText t, int wd) { return Language.getInstance().getVisualOrder(SPLIT.splitLines(t, wd, Style.EMPTY)); }
        public void item(String id, int x, int y) {
            BufferedImage i = IMG.computeIfAbsent("item:" + id, k -> { String p = id.substring(id.indexOf(':') + 1); for (String d : new String[]{"item/", "block/"}) try { var e = jar.getEntry("assets/minecraft/textures/" + d + p + ".png"); if (e != null) return ImageIO.read(jar.getInputStream(e)); } catch (IOException e) { throw new UncheckedIOException(e); } return new BufferedImage(1, 1, BufferedImage.TYPE_INT_ARGB); });
            if (i.getWidth() == 1) { fill(x + 2, y + 2, x + 14, y + 14, 0xFFB98B3E); return; } g.drawImage(i, x, y, x + 16, y + 16, 0, 0, 16, 16, null);
        }
        public void face(Face f, int x, int y, int z) { fill(x, y, x + z, y + z, f.uuid().isEmpty() ? 0xFFB4622E : 0xFFD8A888); int u = z / 8; fill(x + u, y + 2 * u, x + z - u, y + z, 0xFFE8C2A0); fill(x + 2 * u, y + 4 * u, x + 3 * u, y + 5 * u, 0xFF202020); fill(x + z - 3 * u, y + 4 * u, x + z - 2 * u, y + 5 * u, 0xFF202020); }
        public boolean portrait(int e, int a, int b, int c, int d) { return false; }
        public void push() { stack.push(g.getTransform()); } public void pop() { g.setTransform(stack.pop()); }
        public void move(float x, float y) { g.translate(x, y); } public void scale(float s) { g.scale(s, s); } public void turn(float r) { g.rotate(r); }
        public void clip(int a, int b, int c, int d) { clips.push(g.getClip() == null ? new Rectangle(0, 0, w, h) : g.getClip()); g.clipRect(a, b, c - a, d - b); } public void unclip() { g.setClip(clips.pop()); }
        public void above() {}
        void save(String n) throws IOException { if (!stack.isEmpty()) bad(n + ": push without pop"); pictures++; ImageIO.write(im, "png", out.resolve(n + ".png").toFile()); }
    }
    static final Map<String, BufferedImage> TINTS = new HashMap<>();
    static BufferedImage tint(BufferedImage i, int c) {
        if (c == -1) return i;
        return TINTS.computeIfAbsent(System.identityHashCode(i) + ":" + c, k -> { BufferedImage o = new BufferedImage(i.getWidth(), i.getHeight(), BufferedImage.TYPE_INT_ARGB); for (int y = 0; y < i.getHeight(); y++) for (int x = 0; x < i.getWidth(); x++) { int p = i.getRGB(x, y), v = 0; for (int s = 0; s < 32; s += 8) v |= (p >>> s & 255) * (c >>> s & 255) / 255 << s; o.setRGB(x, y, v); } return o; });
    }
    static BufferedImage read(Path p) { try { BufferedImage r = ImageIO.read(p.toFile()), o = new BufferedImage(r.getWidth(), r.getHeight(), BufferedImage.TYPE_INT_ARGB); o.createGraphics().drawImage(r, 0, 0, null); return o; } catch (IOException e) { return null; } }
    static JsonObject meta(Path p) { try { return Files.exists(p) ? JsonParser.parseString(Files.readString(p)).getAsJsonObject().getAsJsonObject("gui").getAsJsonObject("scaling") : new JsonObject(); } catch (IOException e) { throw new UncheckedIOException(e); } }
    static void bad(String s) { problems++; System.out.println("PROBLEM " + s); }

    static boolean hogwarts = true; static Page shown; static List<Btn> buttons = new ArrayList<>(); static int W, H;
    static class Fake implements Host {
        public void send(String a, String b) {} public void answer(int s, int c) {} public void open(Page p) {} public void refresh() { if (shown != null) build(); } public void other(String s, String a) {} public boolean has(String s) { return true; }
        public Component key(String n) { return Component.literal(n.equals("menu") ? "H" : n.equals("ping") ? "Y" : "N"); } public void sound(String i, float p) {} public void narrate(Component t) {}
        public boolean inHogwarts() { return hogwarts; } public double x() { return 12; } public double y() { return 81; } public double z() { return 150; } public float yaw() { return 180; } public Canvas.Face self() { return new Canvas.Face("x", "You"); } public void saveOptions() {}
    }
    static void build() { buttons = new ArrayList<>(); shown.size(W, H, buttons); }

    static void page(String name, Page p, int w, int h, Runnable before, String hover) throws IOException {
        W = w; H = h; shown = p; Pic c = new Pic(w, h); if (p instanceof DialoguePage d) d.measure(c); if (p instanceof JournalPage j) j.measure(c);
        build(); if (before != null) { before.run(); build(); } p.age = 10000; if (p.dim()) c.fill(0, 0, w, h, 0xB4100C14);
        p.paint(c, -1, -1); Btn hot = null;
        for (Btn b : buttons) { if (b.id.equals(hover)) hot = b; Kit.button(c, b, b == hot); }
        p.paintOver(c, hot == null ? -1 : hot.x + 20, hot == null ? -1 : hot.y + 5, hot);
        String at = name + "_" + w + "x" + h;
        for (Btn b : buttons) {
            if (b.x < 0 || b.y < 0 || b.x + b.w > w || b.y + b.h > h) bad(at + ": button " + b.id + " leaves the window");
            int room = b.w - 10 - (b.icon.isEmpty() ? 0 : b.icon.startsWith("sprite:") ? 12 : b.icon.startsWith("art:") ? 20 : 19) - (b.value == null ? 0 : c.width(b.value) + 6);
            if (b.look != Btn.Look.CARD && b.look != Btn.Look.CHOICE && c.width(b.label) > (b.look == Btn.Look.TAB ? b.w - 4 : room) && b.hint == null && !b.id.equals("follow") && !b.id.equals("untrack")) bad(at + ": label cut: " + b.label.getString() + " " + c.width(b.label) + " > " + room);
            for (Btn o : buttons) if (o != b && System.identityHashCode(o) > System.identityHashCode(b) && b.x < o.x + o.w && o.x < b.x + b.w && b.y < o.y + o.h && o.y < b.y + b.h) bad(at + ": " + b.id + " overlaps " + o.id);
        }
        c.save(at); shown = null;
    }
    static Component t(String k) { return Component.translatable(k); }
    static void stage(Stage s, Set<String> goals, String... flags) {
        ClientSaga.accept(new ClientSaga.Snapshot(s, SagaState.House.RAVENCLAW, new int[]{120, 95, 214, 160}, EnumSet.of(Anchors.ARRIVAL, Anchors.COURTYARD, Anchors.GREAT_HALL, Anchors.CHARMS, Anchors.DADA, Anchors.LIBRARY, Anchors.POTIONS, Anchors.HAGRID, Anchors.HOGSMEADE, Anchors.QUIDDITCH, Anchors.LAKE, Anchors.FOREST), new int[9], new int[9], new int[9], new int[9], null, Set.of(flags), goals, null));
        List<Objective> l = new ArrayList<>(); var i = StageInfo.of(s);
        if (i.goals().isEmpty()) l.add(new Objective(StageInfo.objective(s), s.anchor == null ? null : Component.literal(s.anchor.id().replace('_', ' ')), s.anchor == null ? null : s.anchor.pos(), 0, 0));
        else for (var g : i.goals()) l.add(new Objective(StageInfo.goal(s, g.id()), Component.literal("some place, third floor"), s.anchor.pos().offset(l.size() * 9, 0, 0), l.size() == 1 ? 1 : 0, 1));
        State.goals = l; State.pick = -1;
    }
    static CompoundTag journal(int chapter) {
        CompoundTag j = new CompoundTag(); ListTag q = new ListTag(); q.add(StringTag.valueOf("sleepwalker")); j.put("quests", q); ListTag cards = new ListTag(); for (int n : new int[]{1, 3, 4, 7, 14, 15, 17, 20, 22}) cards.add(StringTag.valueOf("" + n)); j.put("cards", cards);
        CompoundTag pics = new CompoundTag(); for (String s : new String[]{"c1_mirror", "c2_flight", "c3_lights", "c3_shore", "c4_ball", "c5_club"}) { CompoundTag c = new CompoundTag(); if (!s.equals("c3_lights")) { c.putString("name", "Player Two"); c.putString("uuid", "y"); c.putString("house", "gryffindor"); } if (s.equals("c4_ball")) c.putBoolean("given", true); if (!s.equals("c5_club")) pics.put(s, c); } j.put("pics", pics);
        ListTag log = new ListTag(); String[][] say = {{"Ottilie Finch", "Is this seat free? I have lost my toad. He is called Gerald and he is not very good at being found."}, {"Professor Crane", "You will hear it said that courage is loud. Most of the time it only means that you stay in the room."}, {"", "The lamp goes out."}};
        for (int n = 0; n < 14; n++) { CompoundTag e = new CompoundTag(); e.store("who", ComponentSerialization.CODEC, Component.literal(say[n % 3][0])); e.store("say", ComponentSerialization.CODEC, Component.literal(say[n % 3][1])); log.add(e); } j.put("log", log); j.putInt("log_chapter", chapter);
        ListTag next = new ListTag(); String[][] b = {{"story", "20", "60", "story/c3_patronus"}, {"classes", "9", "55", "classes/charms/adept"}, {"houses", "1", "5", "houses/first_100"}, {"spells", "2", "9", "spells/twenty"}, {"brooms", "1", "8", "brooms/dive"}, {"potions", "5", "5", ""}, {"creatures", "0", "8", ""}, {"relics", "0", "8", ""}, {"explore", "2", "7", "explore/fifteen"}, {"secrets", "1", "5", "secrets/twenty"}, {"side", "1", "3", "side/five"}, {"bosses", "0", "2", ""}, {"wandlore", "0", "1", ""}};
        for (String[] r : b) { CompoundTag c = new CompoundTag(); c.putString("id", r[0]); c.putInt("done", Integer.parseInt(r[1])); c.putInt("all", Integer.parseInt(r[2])); if (!r[3].isEmpty()) c.putString("next", r[3]); next.add(c); } j.put("next", next); j.put("mods", new ListTag()); return j;
    }
    static void hud(String name, int w, int h, java.util.function.Consumer<Pic> d) throws IOException { Pic c = new Pic(w, h); d.accept(c); c.save("hud_" + name + "_" + w + "x" + h); }

    public static void main(String[] a) throws Exception {
        PrintStream console = new PrintStream(new FileOutputStream(FileDescriptor.out), true); net.minecraft.SharedConstants.tryDetectVersion(); Bootstrap.bootStrap(); System.setOut(console);
        assets = Path.of(a[0]); jar = new ZipFile(a[1]); out = Path.of(a[2]); Files.createDirectories(out);
        Map<String, String> words = new HashMap<>(); Language base = Language.getInstance();
        try (var in = Files.newInputStream(assets.resolve("lang/en_us.json"))) { JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject().entrySet().forEach(e -> words.put(e.getKey(), e.getValue().getAsString())); }
        for (var hs : SagaState.House.values()) words.put("house.four_houses." + hs.id(), hs.id().substring(0, 1).toUpperCase() + hs.id().substring(1));
        Set<String> missing = new TreeSet<>();
        Language.inject(new Language() {
            public String getOrDefault(String k, String d) { String v = words.get(k); if (v == null && k.contains("hogwarts_saga") && !k.startsWith("anchor.")) missing.add(k); return v != null ? v : base.getOrDefault(k, d); }
            public boolean has(String k) { return words.containsKey(k) || base.has(k); } public boolean isDefaultRightToLeft() { return false; }
            public FormattedCharSequence getVisualOrder(FormattedText t) { return base.getVisualOrder(t); }
        });
        ascii = read(null, jar, "assets/minecraft/textures/font/ascii.png"); title = Font.createFont(Font.TRUETYPE_FONT, assets.resolve("font/im_fell_english.ttf").toFile()).deriveFont(11f); BufferedImage x = new BufferedImage(1, 1, 2); Graphics2D xg = x.createGraphics(); xg.setRenderingHint(RenderingHints.KEY_FRACTIONALMETRICS, RenderingHints.VALUE_FRACTIONALMETRICS_ON); xg.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON); tm = xg.getFontMetrics(title);
        Host.HOLDER[0] = new Fake();

        var line = new Dialogue.Line(Component.literal("Professor Crane"), Component.literal("The ward is not a wall. It is a question you ask the other person: did you really mean that? Ask it early, and most people have to think about the answer."), "neutral");
        var cold = new Dialogue.Line(Component.literal("The mirror"), Component.literal("Your friend told me where you sleep. I would never ask you to be afraid. I only ask you to listen."), "cold");
        List<Component> four = List.of(Component.literal("I was afraid of the dark water."), Component.literal("Of being sent home."), Component.literal("Nothing. I was not afraid at all, not even when the lamp went out."), Component.literal("I would rather not say."));
        int[][] sizes = {{320, 240}, {427, 240}, {480, 270}, {640, 360}, {960, 540}};
        for (int[] z : sizes) {
            int w = z[0], h = z[1];
            stage(Stage.C3_PATRONUS, Set.of()); State.journal = journal(3); JournalPage.errands = List.of(new com.magicwizard.quest.QuestLogEntry("x", "Feathers for Barnaby", "shop", "Bring three feathers to the scroll shop in Hogsmeade before the snow gets worse.", false, List.of(new com.magicwizard.quest.QuestLogEntry.Need(1, "minecraft:feather", "", "", 1, 3, false)), 1, 1, "", false, false));
            page("menu", new MenuPage(), w, h, null, "tree"); page("travel", new TravelPage(), w, h, null, "hogsmeade"); page("settings", new SettingsPage(), w, h, null, "struggle"); page("travel_castle", new TravelPage(), w, h, () -> buttons.stream().filter(b -> b.id.equals("area0")).findFirst().get().act.run(), "library");
            for (String tab : JournalPage.TABS) page("journal_" + tab, new JournalPage(tab), w, h, null, tab.equals("next") ? "classes" : null);
            page("journal_card", new JournalPage("cards"), w, h, () -> buttons.stream().filter(b -> b.id.equals("card14")).findFirst().get().act.run(), null);
            page("journal_errand", new JournalPage("quests"), w, h, () -> buttons.stream().filter(b -> b.id.equals("fh:x")).findFirst().ifPresent(b -> b.act.run()), null);
            page("journal_classes", new JournalPage("next"), w, h, () -> buttons.stream().filter(b -> b.id.equals("classes")).findFirst().get().act.run(), null);
            DialoguePage d = new DialoguePage(-1, List.of(line), List.of(), n -> {}, () -> {}, null); page("dialogue", d, w, h, () -> { for (int i = 0; i < 200; i++) d.tick(); }, null);
            DialoguePage q = new DialoguePage(-1, List.of(line), four, n -> {}, () -> {}, null); page("dialogue_choices", q, w, h, () -> { for (int i = 0; i < 200; i++) q.tick(); }, "choice1");
            DialoguePage m = new DialoguePage(-1, List.of(cold), List.of(), n -> {}, () -> {}, null); page("dialogue_cold", m, w, h, () -> { for (int i = 0; i < 200; i++) m.tick(); }, null);
            stage(Stage.C6_RELICS, Set.of("c6_relics/cup")); page("menu_goals", new MenuPage(), w, h, null, null); for (int k = 0; k < State.goals.size(); k++) { State.pick = k; page("menu_goals", new MenuPage(), w, h, null, null); }
            stage(Stage.C8_AFTER, Set.of()); page("menu_after", new MenuPage(), w, h, null, null); page("after", new AfterPage(), w, h, null, "bolt_only");
            // the longest texts there are
            for (Stage s : Stage.values()) { stage(s, Set.of()); Pic c = new Pic(w, h); for (Objective o : State.goals) if (State.goals.size() == 1 && c.split(o.text(), Hud.WIDTH - 21).size() > 4) bad("objective of " + s.id() + " needs more than 4 rows"); }
            State.toasts.clear(); State.cards.clear(); State.subtitles.clear(); long now = 100000;
            stage(Stage.C5_LESSON, Set.of()); State.goalsChanged = now - 600; State.side = new Objective(StageInfo.quests().get("light_fingers").title(), Component.literal("Hogsmeade"), new BlockPos(18, 64, 314), 0, 0);
            State.toasts.add(new State.Shown<>(new Net.Toast(Component.literal("+25 Charms"), Component.literal("Lesson 2: Outstanding"), "minecraft:feather"), 6000)); State.front(State.toasts, now - 2000);
            State.subtitles.add(new State.Shown<>(new Net.Subtitle(new Dialogue.Line(Component.literal("Ottilie Finch"), Component.literal("Left corridor! No, the other left. Mind the chandeliers, they are loose, I counted the screws."), "neutral"), 100), 6000)); State.front(State.subtitles, now - 2000);
            State.ask = new State.Shown<>(new Net.Ask(1, Component.literal("Your friend stands before the Whomping Willow. Join?"), 600), 30000); State.ask.from = now - 9000; State.remembered = now - 1000;
            hud("play", w, h, c -> { Hud.card(c, now); Hud.objective(c, 12, 81, 150, 180, true, now); Hud.toast(c, now); Hud.ask(c, now); Hud.subtitle(c, now); Hud.waypoint(c, c.w() * .7f, c.h() * .45f, 87, false); Hud.ping(c, c.w() * .8f, c.h() * .6f, new Net.Ping(net.minecraft.world.phys.Vec3.ZERO, -1, Component.literal("Player Two"), 0xFFB3202C), 31, 1000); }); if (Hud.askEnd > Hud.subtitleTop) bad("question over subtitle at " + w + "x" + h + ": " + Hud.askEnd + " > " + Hud.subtitleTop);
            State.goals = new ArrayList<>(); for (int i = 0; i < 3; i++) State.goals.add(new Objective(Component.literal("Light a lantern at the lake"), Component.literal("Black Lake"), new BlockPos(150 + i * 9, 64, 134), i == 1 ? 1 : 0, 1));
            if (State.tasks(0, 0).size() != 1 || State.tasks(0, 0).get(0).shown().done() != 1 || State.tasks(0, 0).get(0).shown().goal() != 3) bad("equal goals are not one line with 1/3");
            hud("same", w, h, c -> Hud.objective(c, 12, 81, 150, 180, true, now)); page("menu_same", new MenuPage(), w, h, null, null);
            State.goals = List.of(); page("menu_quiet", new MenuPage(), w, h, null, null);
            State.side = null; State.ask = null; State.toasts.clear(); State.subtitles.clear(); State.remembered = 0; stage(Stage.C5_RECRUIT, Set.of()); State.goalsChanged = 0;
            State.cards.add(new State.Shown<>(new Net.Card(5, Component.empty(), Component.empty()), Hud.CARD_MS)); State.front(State.cards, now - 1700);
            hud("chapter", w, h, c -> { Hud.objective(c, 12, 81, 150, 180, true, now); Hud.card(c, now); }); State.cards.clear();
            State.cards.add(new State.Shown<>(new Net.Card(0, StageInfo.chapter(1), StageInfo.title(Stage.C1_TROLL)), Hud.SMALL_MS)); State.front(State.cards, now - 1500);
            State.subtitles.add(new State.Shown<>(new Net.Subtitle(cold, 100), 6000)); State.front(State.subtitles, now - 2000); hogwarts = false;
            hud("card", w, h, c -> { Hud.objective(c, 12, 81, 150, 180, false, now); Hud.card(c, now); Hud.subtitle(c, now); }); State.cards.clear(); State.subtitles.clear(); hogwarts = true;
        }
        // the largest HUD size: task lines and messages stay apart in every window
        for (int[] z : sizes) for (int k : new int[]{75, 100, 125, 150}) { Options.get().hud_size = k; float q = Hud.size(new Pic(z[0], z[1])); if (8 + Hud.WIDTH * q > z[0] - 8 - 104 * q) bad("HUD size " + k + " overlaps at " + z[0]); }
        long then = 100000; stage(Stage.C2_CLUES, Set.of()); State.goalsChanged = 0; State.toasts.add(new State.Shown<>(new Net.Toast(Component.literal("+25 Charms"), Component.literal("Lesson 2: Outstanding"), "minecraft:feather"), 6000)); State.front(State.toasts, then - 2000);
        hud("largest", 320, 240, c -> { Hud.objective(c, 12, 81, 150, 180, true, then); Hud.toast(c, then); }); State.toasts.clear(); Options.get().hud_size = 100;
        for (String[] n : new String[][]{{"Professor Crane", "C"}, {"The mirror", "M"}, {"Ottilie Finch", "O"}, {"", "?"}, {"Madam", "M"}, {"Theodore", "T"}}) if (!DialoguePage.initial(n[0]).equals(n[1])) bad("initial of " + n[0] + " is " + DialoguePage.initial(n[0]));
        // every chapter name fits its card, every journal page works in every stage
        for (Stage s : Stage.values()) { stage(s, Set.of()); State.journal = journal(s.chapter); for (String tab : JournalPage.TABS) { JournalPage p = new JournalPage(tab); W = 320; H = 240; shown = p; Pic c = new Pic(W, H); p.measure(c); build(); p.paint(c, 0, 0); } }
        shown = null; for (float yaw : new float[]{0, 90, 180, -90}) System.out.printf("needle for a goal straight south at yaw %.0f: %.0f degrees%n", yaw, Math.toDegrees(Hud.heading(0, 10, yaw)));
        for (String k : missing) bad("no text " + k);
        System.out.println(pictures + " pictures, " + problems + " problems"); System.exit(problems == 0 ? 0 : 1);
    }
    static BufferedImage read(Path none, ZipFile z, String n) throws IOException { BufferedImage r = ImageIO.read(z.getInputStream(z.getEntry(n))), o = new BufferedImage(r.getWidth(), r.getHeight(), BufferedImage.TYPE_INT_ARGB); o.createGraphics().drawImage(r, 0, 0, null); return o; }
}
