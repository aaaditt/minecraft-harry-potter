package dev.saga.guide.client.ui;

import net.minecraft.network.chat.Component;

/** What screens ask the game for. Kept apart so screens run in the preview tool without a game. */
public interface Host {
    void send(String action, String arg);
    void answer(int session, int choice);
    /** Shows another page, or closes the screen with null. */
    void open(Page p);
    /** Builds the buttons again after something changed. */
    void refresh();
    /** Another module's screen, or "advancements". */
    void other(String screen, String arg);
    boolean has(String screen);
    Component key(String name);
    void sound(String id, float pitch);
    void narrate(Component text);
    boolean inHogwarts();
    double x();
    double y();
    double z();
    float yaw();
    Canvas.Face self();
    void saveOptions();

    Host[] HOLDER = new Host[1];
    static Host get() { return HOLDER[0]; }
}
