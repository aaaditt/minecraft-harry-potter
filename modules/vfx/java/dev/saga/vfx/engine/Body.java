package dev.saga.vfx.engine;

/** Something an effect follows: an entity in the game, a stand-in on the contact sheet. pt is the partial tick. */
public interface Body {
    boolean alive();
    /** Feet, or the middle of a projectile. */
    V3 at(float pt);
    double width();
    double height();
    V3 look(float pt);
    /** True for the player whose eyes are the camera: effects then keep clear of the view. */
    default boolean self() { return false; }
    /** The surface of the body at this moment: 12 numbers (four corners in the world) for every face, or null where it is not known. The array is shared, do not keep it. */
    default float[] skin(float pt) { return null; }
    default V3 middle(float pt) { return at(pt).add(0, height() * .55, 0); }
}
