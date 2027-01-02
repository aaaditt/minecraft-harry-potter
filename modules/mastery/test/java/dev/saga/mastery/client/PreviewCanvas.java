package dev.saga.mastery.client;

import com.google.gson.*;
import java.awt.*;
import java.awt.image.BufferedImage;
import java.io.File;
import java.nio.file.*;
import java.util.*;
import java.util.List;
import java.util.zip.*;
import javax.imageio.ImageIO;

/**
 * Draws the skill screen into pictures without Minecraft and checks that no text or button leaves the page. args: assets folder, client jar (for the font), output folder.
 * Exit code 1 if something sticks out or a key has no text.
 */
public final class PreviewCanvas implements Canvas {
    static JsonObject lang; static BufferedImage font; static Path assets; static int problems; static final Map<String, BufferedImage> SPRITES = new HashMap<>();
    final BufferedImage im; final Graphics2D g; final String name; int x0, y0, x1, y1;
    PreviewCanvas(int w, int h, String name) { this.name = name; im = new BufferedImage(w * 2, h * 2, BufferedImage.TYPE_INT_ARGB); g = im.createGraphics(); g.scale(2, 2); g.setPaint(new GradientPaint(0, 0, new Color(0x51703F), 0, h, new Color(0x2E3B2C))); g.fillRect(0, 0, w, h); g.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BILINEAR); int pw = SkillView.size(w, h)[0], ph = SkillView.size(w, h)[1]; x0 = (w - pw) / 2; y0 = (h - ph) / 2; x1 = x0 + pw; y1 = y0 + ph; }
    static void bad(String s) { problems++; System.out.println("PROBLEM " + s); }
    static int glyph(int c) { if (c == ' ') return 4; int i = c < 256 ? c : '?'; for (int x = 7; x >= 0; x--) for (int y = 0; y < 8; y++) if (font.getRGB(i % 16 * 8 + x, i / 16 * 8 + y) >>> 24 != 0) return x + 2; return 4; }
    static char map(char c) { return c == '\u00b7' ? '.' : c; }
    public void fill(int x, int y, int w, int h, int argb) { g.setColor(new Color(argb, true)); g.fillRect(x, y, w, h); }
    public void text(String s, int x, int y, int argb) { scaled(s, x, y, 1, argb); }
    public int width(String s) { int w = 0; for (char c : s.toCharArray()) w += glyph(map(c)); return w; }
    public List<String> wrap(String s, int width) { List<String> l = new ArrayList<>(); String line = ""; for (String w : s.split(" ")) { String n = line.isEmpty() ? w : line + " " + w; if (width(n) > width && !line.isEmpty()) { l.add(line); line = w; } else line = n; } l.add(line); return l; }
    /** Our sprites and the shared ones of guide; those with a border are stretched as their .mcmeta says. */
    public void sprite(String n, int x, int y, int w, int h) {
        BufferedImage s = SPRITES.computeIfAbsent(n, k -> { try { return ImageIO.read(file(k, ".png")); } catch (Exception e) { bad("no sprite " + k); return new BufferedImage(1, 1, 2); } });
        if (quick) return;
        int[] m = SLICES.computeIfAbsent(n, k -> { try { File f = file(k, ".png.mcmeta"); if (!f.exists()) return new int[0]; JsonObject q = JsonParser.parseString(Files.readString(f.toPath())).getAsJsonObject().getAsJsonObject("gui").getAsJsonObject("scaling"); return q.get("type").getAsString().equals("nine_slice") && q.get("border").isJsonPrimitive() ? new int[]{q.get("border").getAsInt(), q.get("width").getAsInt(), q.get("height").getAsInt()} : new int[0]; } catch (Exception e) { bad(k + ": " + e); return new int[0]; } });
        if (m.length > 0) { int b = m[0], sw = m[1], sh = m[2], k = s.getWidth() / sw, q = Math.min(b, Math.min(w, h) / 2); int[] dx = {x, x + q, x + w - q, x + w}, dy = {y, y + q, y + h - q, y + h}, ux = {0, q * k, (sw - q) * k, sw * k}, uy = {0, q * k, (sh - q) * k, sh * k}; for (int i = 0; i < 3; i++) for (int l = 0; l < 3; l++) g.drawImage(s, dx[i], dy[l], dx[i + 1], dy[l + 1], ux[i], uy[l], ux[i + 1], uy[l + 1], null); return; }
        g.drawImage(s, x, y, w, h, null);
    }
    static File file(String n, String end) { return (n.startsWith("ui/") ? guide : assets).resolve("textures/gui/sprites/" + n + end).toFile(); }
    public int titleWidth(String s) { return (int) Math.ceil(titleFont.getStringBounds(s, g.getFontRenderContext()).getWidth()); }
    public void title(String s, float x, float y, float scale, int argb) { if (!free && (x < x0 + 3 || y < y0 + 1 || x + titleWidth(s) * scale > x1 - 2)) bad(name + ": title outside: " + s); g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON); g.setColor(new Color(argb, true)); g.setFont(titleFont.deriveFont(11f * scale)); g.drawString(s, x, y + 7.5f * scale); }
    public void line(double ax, double ay, double bx, double by, float thick, int argb) { g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON); g.setColor(new Color(argb, true)); g.setStroke(new BasicStroke(thick, BasicStroke.CAP_BUTT, BasicStroke.JOIN_MITER)); g.draw(new java.awt.geom.Line2D.Double(ax, ay, bx, by)); }
    public void spin(String n, int cx, int cy, int w, int h, float degrees) { var t = g.getTransform(); g.translate(cx, cy); g.rotate(Math.toRadians(degrees)); g.translate(-w / 2.0, -h / 2.0); sprite(n, 0, 0, w, h); g.setTransform(t); }
    public void above() {}
    static Path guide; static Font titleFont; boolean free; static boolean quick; private static final Map<String, int[]> SLICES = new HashMap<>();
    public String tr(String k, Object... a) { if (!lang.has(k)) { bad("no text " + k); return k; } try { return a.length == 0 ? lang.get(k).getAsString() : String.format(lang.get(k).getAsString().replaceAll("%(?![\\d$s%])", "%%"), a); } catch (IllegalFormatException e) { bad(k + ": " + e); return k; } }
    private void scaled(String s, int x, int y, float scale, int argb) {
        if (!free && (x < x0 + 3 || y < y0 + 2 || x + width(s) * scale > x1 - 2 || y + 8 * scale > y1 - 1)) bad(name + ": text outside: " + s);
        float at = x; for (char ch : s.toCharArray()) { int c = map(ch); if (c != ' ') for (int i = 0; i < 8; i++) for (int j = 0; j < 8; j++) if (font.getRGB(c % 16 * 8 + i, c / 16 * 8 + j) >>> 24 != 0) { g.setColor(new Color(argb, true)); g.fill(new java.awt.geom.Rectangle2D.Float(at + i * scale, y + j * scale, scale, scale)); } at += glyph(c) * scale; }
    }
    static Book book(int kind) {
        Book b = new Book(); Random r = new Random(kind); if (kind == 0) { for (int i = 0; i < 9; i++) { b.why[i] = 1; b.when[i] = new int[]{1, 1, 1, 2, 2, 3, 3, 4, 5}[i]; } b.next[0] = 1; b.here[0] = 1; return b; }
        for (int i = 0; i < 9; i++) { int k = b.rank[i] = kind == 2 ? 4 : i % 5; b.xp[i] = k == 4 ? 545 : dev.saga.mastery.Xp.NEED[k] + r.nextInt(100); b.path[i] = k >= 3 ? 1 + r.nextInt(2) : 0; b.notes[i] = r.nextInt(256); b.here[i] = i % 3 == 0 ? 1 : 0; for (int l = 0; l < 3; l++) b.grade[i * 3 + l] = l < k ? 1 + r.nextInt(3) : 0; b.why[i] = 1 + i % 8; b.when[i] = 6; b.next[i] = k == 4 ? 0 : i % 2 == 0 ? k == 0 ? 1 : 11 + k : 0; }
        b.mates = kind == 3 ? new String[]{"Robin", "Alex", "Sam", "Noa", "Kim", "Jo", "Max"} : new String[]{"Robin"}; b.mateRanks = new int[b.mates.length * 9]; for (int i = 0; i < b.mateRanks.length; i++) b.mateRanks[i] = r.nextInt(5); b.masteries = kind == 2 ? 9 : 1; b.free = kind == 2; b.busy = kind == 3; b.fav = 3; b.defence = "lupin"; return b;
    }
    static void shot(Path out, String name, int w, int h, Book b, java.util.function.Consumer<SkillView> set) throws Exception { shot(out, name, w, h, b, set, -1, -1); }
    static void shot(Path out, String name, int w, int h, Book b, java.util.function.Consumer<SkillView> set, int mx, int my) throws Exception {
        SkillView v = new SkillView(); v.book = b; set.accept(v); PreviewCanvas c = new PreviewCanvas(w, h, name); c.free = true; for (int i = 1; i < 30; i++) v.draw(c, w, h, mx, my, i * .1f); c = new PreviewCanvas(w, h, name); v.draw(c, w, h, mx, my, 3); Set<String> seen = new HashSet<>();
        for (SkillView.Hit k : v.hits) { if (k.x() < c.x0 || k.y() < c.y0 || k.x() + k.w() > c.x1 || k.y() + k.h() > c.y1) bad(name + ": button outside: " + k); if (!seen.add(k.action())) bad(name + ": twice: " + k.action()); for (SkillView.Hit q : v.hits) if (q != k && k.meets(q)) bad(name + ": overlap " + k.action() + " and " + q.action()); }
        BufferedImage big = new BufferedImage(w * 2, h * 2, BufferedImage.TYPE_INT_RGB); big.createGraphics().drawImage(c.im, 0, 0, null); if (!name.startsWith("all")) ImageIO.write(big, "png", new File(out.toFile(), name + ".png"));
    }
    public static void main(String[] a) throws Exception {
        assets = Path.of(a[0]); lang = JsonParser.parseString(Files.readString(assets.resolve("lang/en_us.json"))).getAsJsonObject(); guide = Path.of(a[3]); try (var mods = Files.newDirectoryStream(Path.of(a[4]))) { for (Path q : mods) { Path f = q.resolve("assets/hogwarts_saga/lang/en_us.json"); if (Files.exists(f)) for (var e : JsonParser.parseString(Files.readString(f)).getAsJsonObject().entrySet()) if (e.getKey().startsWith("anchor.")) lang.add(e.getKey(), e.getValue()); } } titleFont = Font.createFont(Font.TRUETYPE_FONT, guide.resolve("font/im_fell_english.ttf").toFile()).deriveFont(11f); try (ZipFile z = new ZipFile(a[1])) { font = ImageIO.read(z.getInputStream(z.getEntry("assets/minecraft/textures/font/ascii.png"))); }
        Path out = Path.of(a[2]); Files.createDirectories(out);
        shot(out, "start", 320, 240, book(0), v -> {}); shot(out, "overview", 427, 240, book(1), v -> v.focus = 4); shot(out, "overview_wide", 640, 360, book(3), v -> v.shown = 2); shot(out, "page", 427, 240, book(1), v -> { v.subject = 2; v.node = 2; }); shot(out, "path", 320, 240, book(1), v -> { v.subject = 3; v.node = 3; }, 62, 150); shot(out, "notes", 320, 240, book(1), v -> { v.subject = 7; v.notes = true; }); shot(out, "page_wide", 640, 360, book(1), v -> { v.subject = 3; v.node = 4; }); shot(out, "busy", 320, 240, book(3), v -> { v.subject = 4; v.node = 4; });
        PreviewCanvas st = new PreviewCanvas(320, 110, "strip"); st.free = true; StripView.draw(st, 320, 3, new StripView.State(0, "Charms, Lesson 1", 1, 3, .62f, -1, 0), 1); StripView.draw(st, 320, 38, new StripView.State(7, "Transfiguration, exam", 2, 4, .3f, 2, 5), 1); StripView.draw(st, 320, 73, new StripView.State(1, "Defence Against the Dark Arts, exam", 0, 3, .9f, 5, 5), 1); ImageIO.write(st.im, "png", out.resolve("strip.png").toFile());
        quick = true;                                                                            // from here on only places and texts are checked
        for (int kind = 0; kind < 4; kind++) for (int[] size : new int[][]{{320, 240}, {427, 240}, {480, 270}, {640, 360}}) { int k = kind; for (int s = -1; s < 9; s++) for (int n = 0; n < 6; n++) { int subject = s, node = n; shot(out, "all " + kind + " " + size[0] + " subject " + s + " node " + n, size[0], size[1], book(k), v -> { v.subject = subject; v.node = Math.min(node, 4); v.notes = node == 5; }); } }
        int checked = 0;
        PreviewCanvas small = new PreviewCanvas(320, 240, "texts");      // the screen cuts these after four lines
        for (String k : lang.keySet()) { boolean path = k.matches("path\\.hogwarts_saga\\.\\w+\\.[12]\\.[ab]"), rank = k.startsWith("mastery.hogwarts_saga.new."); if (!path && !rank) continue; checked++; String s = lang.get(k).getAsString(); if (k.endsWith(".b")) s = small.tr("mastery.hogwarts_saga.screen.then", s); if (small.wrap(s, 134).size() > 4) bad("cut: " + k + ": " + s); }
        if (checked < 60) bad("only " + checked + " texts found");
        System.out.println(problems == 0 ? "SCREEN GOOD" : problems + " problems"); System.exit(problems == 0 ? 0 : 1);
    }
}
