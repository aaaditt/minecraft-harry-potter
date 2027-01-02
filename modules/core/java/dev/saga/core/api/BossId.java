package dev.saga.core.api;

/** The seven fights. marker = arena centre in the saga_map files. */
public enum BossId {
    TROLL("boss.troll", Anchors.POTIONS, 10), BASILISK("boss.basilisk", Anchors.CHAMBER, 28), DEMENTORS("boss.dementors", Anchors.LAKE, 20),
    DRAGON("boss.dragon", Anchors.DRAGON, 28), VOLDEMORT_RETURN("boss.voldemort_return", Anchors.GRAVEYARD, 20),
    NAGINI("boss.nagini", Anchors.SHACK, 18), VOLDEMORT_FINAL("boss.voldemort_final", Anchors.COURTYARD, 25);
    public final String marker; public final Anchors anchor; public final int radius;
    BossId(String marker, Anchors anchor, int radius) { this.marker = marker; this.anchor = anchor; this.radius = radius; }
    public String id() { return name().toLowerCase(java.util.Locale.ROOT); }
}
