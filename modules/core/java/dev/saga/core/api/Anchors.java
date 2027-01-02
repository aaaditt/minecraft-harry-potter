package dev.saga.core.api;

import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.world.phys.Vec3;

/** Fixed places. Positions are feet positions: standable, lit, reachable on foot, 3 air above. Yaw: 0 = south, 180 = north. */
public enum Anchors {
    // castle
    ARRIVAL("castle", 0, 81, 110, 180, 10, true), COURTYARD("castle", 0, 81, 60, 180, 25, true),
    GREAT_HALL("castle", 40, 81, -10, 180, 16, true), CHARMS("castle", -45, 81, 20, 180, 9, true),
    TRANSFIGURATION("castle", 55, 81, 20, 180, 9, true), GREENHOUSE("castle", -85, 81, 60, 180, 12, true),
    DADA("castle", -45, 91, 20, 180, 9, true), HOSPITAL("castle", 0, 91, 10, 180, 9, false),
    POTIONS("castle", -40, 71, -30, 180, 9, true), LIBRARY("castle", 45, 91, 40, 180, 12, true),
    HEADMASTER("castle", 0, 121, -70, 180, 9, true), GRYFFINDOR("castle", 70, 111, -60, 180, 9, true),
    RAVENCLAW("castle", -70, 111, -60, 180, 9, true), SLYTHERIN("castle", -70, 66, 0, 180, 9, true),
    HUFFLEPUFF("castle", 70, 71, 0, 180, 9, true), REQUIREMENT("castle", -20, 101, -70, 180, 12, true),
    ASTRONOMY("castle", 90, 141, 0, 180, 8, true), KITCHENS("castle", 40, 71, -10, 180, 9, false),
    OWLERY("castle", -95, 111, 20, 90, 6, true), CHAMBER("castle", 0, 30, -20, 180, 30, true),
    // grounds
    /** Sealed street below the map; the first place a new player sees. */
    DIAGON("grounds", 0, 12, 220, 180, 18, true),
    HAGRID("grounds", -145, 64, 60, 90, 12, true), QUIDDITCH("grounds", 230, 64, 0, 270, 50, true),
    HOGSMEADE("grounds", 0, 64, 300, 0, 40, true), SHOP("grounds", 20, 64, 300, 0, 8, false),
    STATION("grounds", 90, 64, 330, 0, 16, true), SHACK("grounds", 150, 64, 270, 270, 14, true),
    GRAVEYARD("grounds", -250, 64, 260, 90, 20, true), LAKE("grounds", 170, 64, 140, 270, 20, true),
    DRAGON("grounds", 330, 64, 200, 270, 28, true),
    // forest
    FOREST("forest", -260, 64, 0, 90, 18, true), WILLOW("forest", -135, 64, -100, 180, 12, true);

    public final String module; public final int x, y, z, radius; public final float yaw;
    /** Shown as a travel target once visited. */
    public final boolean travel;
    Anchors(String module, int x, int y, int z, float yaw, int radius, boolean travel) {
        this.module = module; this.x = x; this.y = y; this.z = z; this.yaw = yaw; this.radius = radius; this.travel = travel;
    }
    public String id() { return name().toLowerCase(java.util.Locale.ROOT); }
    public BlockPos pos() { return new BlockPos(x, y, z); }
    public Vec3 center() { return new Vec3(x + 0.5, y, z + 0.5); }
    /** Lang key owned by the module that builds the place; it names the floor too ("Charms classroom, ground floor"). */
    public Component title() { return Component.translatable("anchor.hogwarts_saga." + id()); }
    public boolean contains(Vec3 p) { return Math.abs(p.y - y) < 12 && p.subtract(x + 0.5, p.y, z + 0.5).horizontalDistanceSqr() <= (double) radius * radius; }
    public static Anchors byId(String id) { for (Anchors a : values()) if (a.id().equals(id)) return a; return null; }
}
