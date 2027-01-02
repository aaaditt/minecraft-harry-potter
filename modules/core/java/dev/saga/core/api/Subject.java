package dev.saga.core.api;

import net.minecraft.network.chat.Component;

/** The nine subjects in the order in which the story meets them. Each opens when its teacher is visited, at any time. color = light in the world and rank threads; ink = text and frames on parchment (contrast at least 5). */
public enum Subject {
    CHARMS(0xFFF2C14E, 0xFF7A5200, Anchors.CHARMS), DEFENCE(0xFFD0583A, 0xFF8F2F18, Anchors.DADA), FLYING(0xFF6EC1E4, 0xFF1C5A78, Anchors.QUIDDITCH),
    POTIONS(0xFF9C4F96, 0xFF6B2F68, Anchors.POTIONS), HERBOLOGY(0xFF8AE697, 0xFF4E5A10, Anchors.GREENHOUSE), CREATURES(0xFF8A5A34, 0xFF5E3A1C, Anchors.HAGRID),
    ASTRONOMY(0xFF4F5BD0, 0xFF343C94, Anchors.ASTRONOMY), TRANSFIGURATION(0xFF3FA79E, 0xFF1A5F59, Anchors.TRANSFIGURATION), DUELLING(0xFFD9D4E8, 0xFF55497A, Anchors.REQUIREMENT);
    public final int color, ink; public final Anchors place;
    Subject(int color, int ink, Anchors place) { this.color = color; this.ink = ink; this.place = place; }
    public String id() { return name().toLowerCase(java.util.Locale.ROOT); }
    public Component title() { return Component.translatable("subject.hogwarts_saga." + id()); }
    public static Subject byId(String id) { for (Subject s : values()) if (s.id().equals(id)) return s; return null; }
}
