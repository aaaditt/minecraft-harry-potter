package dev.saga.story.script;

import net.minecraft.world.phys.Vec3;

import java.lang.reflect.*;
import java.util.*;
import java.util.function.IntConsumer;

/** Situations the bots do not get into by themselves: everybody busy when a skip is offered, an answer that never comes, a player who leaves in the middle of a ride, private lines, defences that leave nothing behind. */
public final class EngineCheck {
    static int bad, now, foes; static final List<IntConsumer> asked = new ArrayList<>(); static final List<String> said = new ArrayList<>(); static final Set<String> props = new TreeSet<>(); static final Set<Integer> live = new TreeSet<>(), shining = new TreeSet<>(); static int swoops; static final Set<String> busy = new HashSet<>(); static final Map<String, Integer> nums = new HashMap<>();
    static void check(String what, boolean ok) { System.out.println((ok ? "ok   " : "FAIL ") + what); if (!ok) bad++; }
    static Object none(Class<?> c) { return c == boolean.class ? (Object) false : c == int.class ? (Object) 0 : c == double.class ? (Object) 0.0 : null; }
    static Hero hero(String n) {
        return (Hero) Proxy.newProxyInstance(EngineCheck.class.getClassLoader(), new Class<?>[]{Hero.class}, (p, m, a) -> switch (m.getName()) {
            case "id" -> UUID.nameUUIDFromBytes(n.getBytes()); case "name", "toString" -> n; case "pos" -> Vec3.ZERO; case "look" -> new Vec3(1, 0, 0); case "busy" -> busy.contains(n); case "has" -> owns.contains(n + " " + a[0]); case "equals" -> p == a[0]; case "hashCode" -> n.hashCode();
            default -> m.isDefault() ? InvocationHandler.invokeDefault(p, m, a) : none(m.getReturnType()); });
    }
    static final Set<String> owns = new HashSet<>(); static final List<String> told = new ArrayList<>();
    static final World W = (World) Proxy.newProxyInstance(EngineCheck.class.getClassLoader(), new Class<?>[]{World.class}, (p, m, a) -> switch (m.getName()) {
        case "now" -> now; case "rng" -> new Random(now); case "ask" -> { asked.add((IntConsumer) a[3]); yield null; } case "path" -> List.of(Vec3.ZERO, new Vec3(20, 0, 0)); case "ground" -> a[0]; case "num" -> { if (a.length == 1) yield nums.getOrDefault(a[0], 0); nums.put((String) a[0], (Integer) a[1]); yield null; }
        case "prop" -> { props.add((String) a[0]); yield null; } case "drop" -> { props.remove(a[0]); yield null; } case "hasProp" -> props.contains(a[0]); case "say" -> { said.add(a[0] + " " + a[1]); yield null; } case "has" -> true; case "length" -> 10; case "tell" -> { told.add(a[1] + " " + a[2]); yield null; }
        case "foe" -> { live.add(++foes); yield foes; } case "alive" -> live.contains(a[0]); case "foeAt" -> Vec3.ZERO; case "dismiss" -> { live.remove(a[0]); yield null; } case "shine" -> { shining.add((Integer) a[0]); yield null; } case "swoop" -> { swoops++; yield null; }
        default -> m.isDefault() ? InvocationHandler.invokeDefault(p, m, a) : none(m.getReturnType()); });
    static void run(Track t, int ticks) { for (int i = 0; i < ticks; i += 2) { now += 2; t.tick(); } }

    public static void main(String[] x) {
        Hero ann = hero("Ann"), ben = hero("Ben"); List<Hero> here = new ArrayList<>(List.of(ann, ben));
        Track t = new Track("offer").add("never", new Beat() { protected boolean tick() { return false; } }.patience(1)); t.open(W, () -> List.copyOf(here));
        busy.addAll(List.of("Ann", "Ben")); run(t, 400); check("nobody free: nobody asked", asked.isEmpty());
        busy.clear(); run(t, 10); check("asked as soon as somebody is free", asked.size() == 2);
        run(t, 600); check("not asked again while the question is open", asked.size() == 2);
        run(t, 700); check("asked again when no answer ever came", asked.size() == 4);
        asked.getLast().accept(1); check("a yes moves on", t.over());

        Track r = new Track("ride").add("boat", new Beats.Ride("boat", "p", 400)); r.open(W, () -> List.copyOf(here)); run(r, 40); check("two boats", props.size() == 2); here.remove(ben); run(r, 400); check("no boat is left behind", r.over() && props.isEmpty()); here.add(ben);

        said.clear(); Track v = new Track("voice").add("a", new Beats.Whisper("s")); v.open(W, () -> List.copyOf(here)); run(v, 20); check("each hears an own line " + said, said.equals(List.of("[Ann] s_a", "[Ben] s_b")));
        said.clear(); here.remove(ben); v = new Track("voice2").add("a", new Beats.Whisper("s")); v.open(W, () -> List.copyOf(here)); run(v, 20); check("one player hears the common line", said.equals(List.of("[Ann] s")));

        Track f = new Track("gate").add("fight", new Beats.Fight("eater", "p", 6, 3, 16).lit().scouts(40).swoop(5)); f.open(W, () -> List.copyOf(here)); run(f, 30); check("a scout's light before the first enemy", foes == 0 && props.size() == 1);
        run(f, 4000); check("the wave ends, " + swoops + " swoops", f.over() && swoops >= 1); check("every enemy was lit", shining.size() == foes && foes >= 6); check("no light stays", props.isEmpty() && live.isEmpty());

        Vec3 a = Beats.air(Vec3.ZERO, q -> q.x < 5 && q.x > -9 && q.y < 9); check("a ring leaves the rock: " + a, a.x >= 5 || a.y >= 9 || a.x <= -9); check("a ring in the open stays", Beats.air(Vec3.ZERO, q -> false).equals(Vec3.ZERO));
        // a click never goes unanswered
        here.clear(); here.add(ann); Track d = new Track("door").add("way", new Beats.Cast("any", "gate|bucket", "door", "p@6,0,0", "bucket", "p@6,0,0").hand().aside("bucket", null, 1, 0, false)); d.open(W, () -> List.copyOf(here)); run(d, 10); Beat b = d.now(); props.clear();
        check("the quest door opens by hand, without a wand", b.use(ann, "door") && told.isEmpty()); b.use(ann, "bucket"); run(d, 60); check("so does the rest, and the way is clear", d.over());
        d = new Track("any").add("way", new Beats.Cast("any", "ice", "x", "q")); d.open(W, () -> List.copyOf(here)); run(d, 4); d.now().use(ann, "x"); run(d, 4); check("any spell: no wand, so the touch counts", d.over());
        owns.add("Ann wand"); d = new Track("any2").add("way", new Beats.Cast("any", "ice", "x", "q")); d.open(W, () -> List.copyOf(here)); run(d, 4); d.now().use(ann, "x"); check("any spell, with a wand: told to take it " + told, told.equals(List.of("tell.take_wand any")) && !d.over()); d.now().use(ann, "x"); run(d, 4); check("the second touch counts", d.over());
        owns.clear(); told.clear(); d = new Track("one").add("way", new Beats.Cast("reparo", "ice", "x", "q")); d.open(W, () -> List.copyOf(here)); run(d, 4); for (int i = 0; i < 3; i++) d.now().use(ann, "x"); check("a certain spell, no wand: told where to get one, every time " + told, told.equals(Collections.nCopies(3, "tell.no_wand reparo")));
        owns.addAll(List.of("Ann wand", "Ann spell:reparo")); told.clear(); d.now().cast(ann, "lumos"); check("the wrong spell is named " + told, told.equals(List.of("tell.wrong reparo"))); run(d, 1500); d.now().use(ann, "x"); run(d, 4); check("after more than a minute the touch counts", d.over());

        System.out.println(bad + " problems in the engine check"); System.exit(bad == 0 ? 0 : 1);
    }
}
