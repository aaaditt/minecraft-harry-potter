"""Makes the lesson bot of the running server out of the bots of mastery's simulation, so that both play by the same wits. Used by run.py."""
import re
from pathlib import Path
SIM = Path(__file__).resolve().parents[2] / 'mastery/test/java/dev/saga/mastery/lesson/LessonSim.java'
HEAD = '''package dev.saga.mastery.lesson;

import dev.saga.mastery.lesson.Arena.*;
import java.util.*;

/** Made by core/test/lessonbot.py from LessonSim: the wits of a pupil, without hands. dev.sagatest.Lessons lends the hands. */
public final class LessonBot {
    public interface Hands { /** bolt, ward or spell. */ void press(String how, boolean sneak); void cast(String spell); }
    public static final class Mind {
        public final Pupil real; public final Hands hands; public V pos, look, to; public boolean sneak, landed; public String want; int cool; final double err = 0; final boolean idle = false; public final Random rng = new Random(7);
        public Mind(Pupil real, Hands hands) { this.real = real; this.hands = hands; }
        V eye() { return pos.add(0, real.eye().y() - real.pos().y(), 0); }
        void face(V v) { look = v.sub(eye()).norm(); } void walk(V v, double speed) { to = v; pos = pos.towards(v, speed); } void ground(V v, double speed) { to = v; pos = pos.towards(v, speed); }
        boolean press(Input i, boolean s) { if (cool > 0) return false; cool = 5; hands.press(i.name().toLowerCase(Locale.ROOT), s); return true; }
        boolean bolt(boolean s) { if (cool > 0) return false; cool = 16; hands.press("bolt", s); return true; }
    }
    public static String now(Machine m) { return m.phase() + (m.phase() == Machine.Phase.PLAY && m.game() != null ? " " + m.game().getClass().getSimpleName() : "") + " round " + m.round(); }
    public static String more(Machine m) { return m.phase() != Machine.Phase.PLAY ? "" : m.game() instanceof CharmsGames.Route r ? "stop " + r.i + " " + r.stops : m.game() instanceof TellGame g ? "station " + g.station + " " + g.path + " shades " + g.shades.size() : ""; }
    public static boolean real(Machine m) { return m.phase() == Machine.Phase.PLAY && m.game() instanceof PotionGames.Real; }
    public static boolean over(Machine m) { return m.over(); } public static boolean passed(Machine m) { return m.phase() == Machine.Phase.PASSED; } public static int mistakes(Machine m) { return m.mistakes(); }
    public static void think(Machine m, Mind p, int t) { p.pos = p.real.pos(); p.look = p.real.look(); p.landed = p.real.landed(); p.to = null; play(m, p, t); }
'''
def make(out):
    s = SIM.read_text('utf-8'); a = s.index('    static void play(Machine m, FPupil p, int t)'); b = s.index('    // ------------------------------------------------------------ runs'); s = s[a:b].replace('FPupil', 'Mind')
    s = re.sub(r'm\.input\(p, (Input\.\w+), (\w+)\)', r'p.hands.press(\1.name().toLowerCase(Locale.ROOT), \2)', s); s = s.replace('m.cast(p, ', 'p.hands.cast(')
    s = s.replace('(p == x.owner', '(p.real == x.owner'); s = re.sub(r'([=!]= )p\b(?!\.)', r'\1p.real', s); s = re.sub(r'\.(get|getOrDefault|contains|indexOf|under|fetcher|stirrer)\(p\b', r'.\1(p.real', s)
    # a pressed spell and its name are one act in the game
    s = re.sub(r'p\.hands\.press\(Input\.SPELL\.name\(\)\.toLowerCase\(Locale\.ROOT\), false\); p\.hands\.cast\(', 'p.hands.cast(', s)
    d = Path(out) / 'dev/saga/mastery/lesson'; d.mkdir(parents=True, exist_ok=True); f = d / 'LessonBot.java'; f.write_text(HEAD + s + '}\n', 'utf-8'); return f
if __name__ == '__main__':
    import sys; print(make(sys.argv[1]))
