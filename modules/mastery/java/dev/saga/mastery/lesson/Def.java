package dev.saga.mastery.lesson;

import com.google.gson.*;
import java.util.ArrayList;
import java.util.List;

/** One lesson or exam from data/hogwarts_saga/lessons/&lt;id&gt;.json. */
public final class Def {
    public final String id, subject, room, face; public final int number; public final boolean exam, repeat; public final int lives, lanes; public final double radius, time;
    /** Spells taught when it is passed, and those that need a better grade. */
    public final List<String> teach = new ArrayList<>(), teachExceeds = new ArrayList<>(), teachOutstanding = new ArrayList<>();
    public final List<Round> rounds = new ArrayList<>(); public final List<Round> casts = new ArrayList<>();
    public final boolean question, versus;

    public Def(String id, JsonObject o) {
        Round r = new Round(o);
        this.id = id; subject = r.s("subject", ""); number = r.i("number", 1); exam = r.b("exam"); repeat = r.b("repeat"); room = r.s("room", ""); face = r.s("face", "");
        lives = r.i("lives", 0); lanes = r.i("lanes", 1); radius = r.d("radius", 16); time = r.d("time", 0); question = r.b("question"); versus = r.b("versus");
        strings(o, "teach", teach); strings(o, "teach_exceeds", teachExceeds); strings(o, "teach_outstanding", teachOutstanding);
        for (JsonElement e : o.getAsJsonArray("rounds")) rounds.add(new Round(e.getAsJsonObject()));
        if (o.has("casts")) for (JsonElement e : o.getAsJsonArray("casts")) casts.add(new Round(e.getAsJsonObject()));
        if (rounds.isEmpty() || subject.isEmpty()) throw new IllegalArgumentException("lesson " + id + " has no rounds or no subject");
    }
    private static void strings(JsonObject o, String key, List<String> into) { if (o.has(key)) for (JsonElement e : o.getAsJsonArray(key)) into.add(e.getAsString()); }

    /** Numbers of one round, with defaults. */
    public static final class Round {
        private final JsonObject o;
        public Round(JsonObject o) { this.o = o; }
        public int i(String k, int d) { return o.has(k) ? o.get(k).getAsInt() : d; }
        public double d(String k, double d) { return o.has(k) ? o.get(k).getAsDouble() : d; }
        public String s(String k, String d) { return o.has(k) ? o.get(k).getAsString() : d; }
        public boolean b(String k) { return o.has(k) && o.get(k).getAsBoolean(); }
        public int[] ints(String k, int... d) {
            if (!o.has(k)) return d;
            JsonArray a = o.getAsJsonArray(k); int[] out = new int[a.size()];
            for (int i = 0; i < out.length; i++) out[i] = a.get(i).getAsInt();
            return out;
        }
        public List<String> list(String k) { List<String> out = new ArrayList<>(); strings(o, k, out); return out; }
    }
}
