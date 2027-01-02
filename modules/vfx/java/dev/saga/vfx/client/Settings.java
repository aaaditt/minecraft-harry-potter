package dev.saga.vfx.client;

/** Player settings, read live from the system properties that the guide's settings page writes. */
final class Settings {
    private Settings() {}
    private static float percent(String key, int def) { return Math.clamp(Integer.getInteger("saga.opt." + key, def) / 100f, 0, 1); }
    static float shake() { return percent("camera_shake", 100); }
    static float roll() { return percent("camera_roll", 100); }
    static float flashes() { return percent("flashes", 100); }
    static float fov() { return percent("fov_change", 100); }
    static float blur() { return percent("blur", 100); }
    static float particles() { return Math.max(.25f, percent("particles", 100)); }
    /** How dark and colourless the world gets near Voldemort. */
    static float dread() { return percent("dread_screen", 100); }
    /** Figures that are gone at the second look, and the player's own name at the edge of sight. */
    static boolean jumpScares() { return !"false".equals(System.getProperty("saga.opt.jump_scares")); }
    /** Breath and whispers behind the player. */
    static boolean whispers() { return !"false".equals(System.getProperty("saga.opt.whispers")); }
    /** The player wants little motion: no shake, no blur or no moving menus. Pictures then fade instead of moving. */
    static boolean calm() { return "false".equals(System.getProperty("saga.opt.motion")) || shake() == 0 || blur() == 0; }
}
