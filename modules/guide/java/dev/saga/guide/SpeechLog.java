package dev.saga.guide;

import dev.saga.core.api.Dialogue;
import dev.saga.core.api.SagaState;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.ComponentSerialization;
import net.minecraft.server.level.ServerPlayer;

/** Everything that was said to a player, by chapter, so the journal can show it again. Saved in SagaState.data("guide") under log/&lt;uuid&gt;/&lt;chapter&gt;. */
final class SpeechLog {
    private SpeechLog() {}
    static final int PER_CHAPTER = 200;

    static void add(ServerPlayer p, Dialogue.Line l) {
        SagaState st = SagaState.get(p); var ops = p.registryAccess().createSerializationContext(net.minecraft.nbt.NbtOps.INSTANCE);
        CompoundTag e = new CompoundTag();
        e.putString("at", st.stage().id());
        e.store("who", ComponentSerialization.CODEC, ops, l.speaker() == null ? Component.empty() : l.speaker());
        e.store("say", ComponentSerialization.CODEC, ops, l.text());
        ListTag list = list(st, p, st.chapter());
        // A scene that is played again after a failure does not fill the pages with copies.
        for (int i = list.size() - 1; i >= Math.max(0, list.size() - 24); i--) if (list.get(i).equals(e)) return;
        list.add(e); while (list.size() > PER_CHAPTER) list.remove(0);
        st.setDirty();
    }
    static ListTag list(SagaState st, ServerPlayer p, int chapter) {
        CompoundTag log = child(child(st.data("guide"), "log"), p.getStringUUID()); String key = "c" + chapter;
        if (log.get(key) instanceof ListTag l) return l;
        ListTag l = new ListTag(); log.put(key, l); return l;
    }
    static CompoundTag child(CompoundTag t, String key) {
        if (t.get(key) instanceof CompoundTag c) return c;
        CompoundTag c = new CompoundTag(); t.put(key, c); return c;
    }
}
