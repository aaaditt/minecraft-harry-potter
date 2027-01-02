package dev.saga.mastery.lesson;

import java.util.List;

/** The games by name, as the lesson files use them. */
final class Games {
    private Games() {}
    static final List<String> NAMES = List.of("trace", "sort", "route", "tell", "patrol", "guard", "motes", "rush", "realbrew", "taste", "order", "creep", "mandrake", "gather", "willow",
            "bow", "niffler", "foal", "tracks", "lure", "course", "hover", "snitch", "post", "orrery", "conjunction", "stars", "walk", "dials", "pattern", "gallery", "chess", "turning", "bout", "beam");
    static Game create(String name) {
        return switch (name) {
            case "trace" -> new TraceGame(); case "sort" -> new CharmsGames.Sort(); case "route" -> new CharmsGames.Route();
            case "tell", "patrol", "guard", "motes" -> new TellGame(name);
            case "rush" -> new PotionGames.Rush(); case "realbrew" -> new PotionGames.Real(); case "taste" -> new PotionGames.Taste(); case "order" -> new PotionGames.Order();
            case "creep" -> new HerbGames.Creep(false); case "mandrake" -> new HerbGames.Creep(true); case "gather" -> new HerbGames.Gather(); case "willow" -> new HerbGames.Willow();
            case "bow" -> new CreatureGames.Bow(); case "niffler" -> new CreatureGames.Niffler(); case "foal" -> new CreatureGames.Foal(); case "tracks" -> new CreatureGames.Tracks(); case "lure" -> new CreatureGames.Lure();
            case "course" -> new FlyGames.Course(); case "hover" -> new FlyGames.Hover(); case "snitch" -> new FlyGames.Snitch(); case "post" -> new FlyGames.Post();
            case "orrery" -> new SkyGames.Orrery(1); case "conjunction" -> new SkyGames.Orrery(2); case "stars" -> new SkyGames.Stars(); case "walk" -> new SkyGames.Walk(); case "dials" -> new SkyGames.Dials();
            case "pattern" -> new ShapeGames.Pattern(); case "gallery" -> new ShapeGames.Gallery(); case "chess" -> new BoardGames.Chess(); case "turning" -> new BoardGames.Turning();
            case "bout" -> new BoutGame(); case "beam" -> new BeamGame();
            default -> throw new IllegalArgumentException("no game " + name);
        };
    }
}
