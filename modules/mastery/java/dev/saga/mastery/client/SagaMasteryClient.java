package dev.saga.mastery.client;

import dev.saga.core.api.*;
import dev.saga.core.api.client.Screens;
import dev.saga.mastery.Net;
import dev.saga.mastery.Things;
import net.fabricmc.fabric.api.client.networking.v1.*;
import net.fabricmc.fabric.api.client.rendering.v1.*;
import net.fabricmc.fabric.api.client.rendering.v1.hud.*;
import net.minecraft.client.Minecraft;
import net.minecraft.nbt.CompoundTag;

public final class SagaMasteryClient {
    private SagaMasteryClient() {}
    public static void initClient() {
        dev.saga.mastery.Stuck.mine = e -> e == Minecraft.getInstance().player && dev.saga.core.api.client.ClientSaga.rank(Subject.HERBOLOGY) >= 3;
        EntityRendererRegistry.register(Things.PROP, PropRenderer::new); EntityRendererRegistry.register(Things.ACTOR, ActorRenderer::new); EntityRendererRegistry.register(Things.THROWN, ThrownRenderer::new);
        ClientPlayNetworking.registerGlobalReceiver(Net.State.TYPE, (p, ctx) -> { SkillScreen.book = read(p.tag()); if (p.open() != -1 && ctx.client().gui.screen() == null) ctx.client().gui.setScreen(new SkillScreen(Math.max(-1, p.open()))); });
        ClientPlayConnectionEvents.DISCONNECT.register((h, mc) -> { SkillScreen.book = new Book(); strip = null; });
        ClientPlayNetworking.registerGlobalReceiver(Net.Strip.TYPE, (p, ctx) -> { if (p.subject() < 0) { if (strip != null && !going) { going = true; since = System.currentTimeMillis(); } return; } if (strip == null || going) since = System.currentTimeMillis(); going = false; strip = new StripView.State(p.subject(), p.title().getString(), p.part(), p.parts(), p.progress() / 100f, p.lives(), p.allowed()); });
        HudElementRegistry.attachElementBefore(VanillaHudElements.CHAT, Saga.id("lesson_strip"), (g, dt) -> {
            StripView.State s = strip; Minecraft mc = Minecraft.getInstance(); if (s == null || mc.gui.hud.isHidden()) return; float k = dev.saga.core.api.client.Ui.ease((System.currentTimeMillis() - since) / 250f); if (going && k >= 1) { strip = null; return; }
            // The bar glides; the server speaks only five times a second.
            drawn = Math.abs(s.progress() - drawn) > .35f ? s.progress() : drawn + (s.progress() - drawn) * .12f; StripView.draw(new GameCanvas(g, mc.font), g.guiWidth(), 3, new StripView.State(s.subject(), s.title(), s.part(), s.parts(), drawn, s.lives(), s.allowed()), going ? 1 - k : k);
        });
        Screens.register("skills", id -> { Subject s = Subject.byId(id); Minecraft.getInstance().gui.setScreen(new SkillScreen(s == null ? -1 : s.ordinal())); });
    }
    private static StripView.State strip; private static long since; private static boolean going; private static float drawn;
    private static Book read(CompoundTag t) {
        Book b = new Book(); b.rank = ints(t, "rank", 9); b.xp = ints(t, "xp", 9); b.path = ints(t, "path", 9); b.notes = ints(t, "notes", 9); b.next = ints(t, "next", 9); b.why = ints(t, "why", 9); b.when = ints(t, "when", 9); b.grade = ints(t, "grade", 27); b.here = ints(t, "here", 9);
        String m = t.getStringOr("mates", ""); b.mates = m.isEmpty() ? new String[0] : m.split("\n"); b.mateRanks = t.getIntArray("mate_ranks").orElse(new int[0]); b.masteries = t.getIntOr("masteries", 0); b.free = t.getBooleanOr("free", false); b.busy = t.getBooleanOr("busy", false); b.chapter = t.getIntOr("chapter", 1); b.fav = t.getIntOr("fav", -1); b.defence = t.getStringOr("defence", "crane"); return b;
    }
    private static int[] ints(CompoundTag t, String k, int n) { int[] a = t.getIntArray(k).orElse(new int[0]); return a.length == n ? a : new int[n]; }
}
