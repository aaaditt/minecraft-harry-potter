package dev.saga.mastery;

import dev.saga.core.api.*;
import net.fabricmc.fabric.api.entity.event.v1.*;
import net.fabricmc.fabric.api.entity.event.v1.effect.ServerMobEffectEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.*;
import net.fabricmc.fabric.api.event.player.UseEntityCallback;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.item.ItemEntity;

/** Classes, exams, ranks and what they are worth. */
public final class SagaMastery {
    private SagaMastery() {}
    public static void init() {
        Things.init(); Net.init(); Skills.provide(SkillsImpl.I);
        // Without the vfx module the lessons draw simple particles themselves, so that every cue can still be seen.
        Sessions.plain = !FabricLoader.getInstance().getModContainer(Saga.MOD_ID).map(m -> m.getMetadata().getCustomValue("saga:modules")).map(v -> { for (var x : v.getAsArray()) if (x.getAsString().equals("vfx")) return true; return false; }).orElse(false);

        ServerLifecycleEvents.SERVER_STARTED.register(s -> Lessons.load(s.getResourceManager()));
        ServerLifecycleEvents.END_DATA_PACK_RELOAD.register((s, rm, ok) -> { if (ok) Lessons.load(s.getResourceManager()); });
        ServerLifecycleEvents.SERVER_STOPPING.register(s -> { Moment.clear(); Sessions.closeAll(); Teachers.clear(); Perks.clear(); Paths.clear(); Notes.clear(); });
        ServerLifecycleEvents.SERVER_STOPPED.register(s -> { Data.clear(); Net.clear(); ServerArena.forgetAll(); });

        ServerPlayerEvents.JOIN.register(p -> { ServerPupil.takeBack(p); Data.forget(p); Net.dirty(p); });
        ServerPlayerEvents.LEAVE.register(p -> { Moment.forget(p); Sessions.leave(p, ""); Perks.forget(p); Paths.forget(p); Notes.forget(p); Net.forget(p); Data.forget(p); });
        ServerPlayerEvents.COPY_FROM.register((from, to, alive) -> Data.forget(to));
        // Leftovers of lessons: tagged animals and brooms from a crash, lent items thrown away.
        ServerEntityEvents.ALLOW_LOAD.register((e, l, reason, disk) -> !(e instanceof ItemEntity i && ServerPupil.isLent(i.getItem())) && !ServerArena.stray(e));
        Lethal.register(Lethal.Order.LESSON, (p, src) -> { if (Sessions.of(p) == null) return false; p.setHealth(p.getMaxHealth() / 2); Sessions.leave(p, "hurt"); return true; });
        ServerLivingEntityEvents.ALLOW_DAMAGE.register((e, src, amount) -> {
            if (!(e instanceof ServerPlayer p) || Sessions.of(p) == null || src.is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) return true;
            if (src.getEntity() == null || src.getEntity() == p) return false;          // bumps, falls and splashes in class do not hurt
            // an animal from outside is the teacher's business: it is sent off and hurts nobody
            if (src.getEntity() instanceof net.minecraft.world.entity.Mob m && Bosses.fightOf(p) == null) { Sessions.sendOff(m, p); return false; }
            Sessions.leave(p, "hurt"); return true;                                     // somebody really attacks: class is over
        });
        ServerLivingEntityEvents.AFTER_DAMAGE.register((e, src, base, taken, blocked) -> { Notes.hurt(e, src.getEntity()); Paths.damaged(e, src, taken); });
        ServerEntityEvents.ENTITY_UNLOAD.register(Paths::gone);
        SagaEvents.ALLOW_DRINK.register(SagaEvents.SHOW, Paths::drink);
        ServerLivingEntityEvents.AFTER_DEATH.register((e, src) -> Notes.killed(e, src.getEntity()));
        ServerMobEffectEvents.ALLOW_ADD.register((x, who, ctx) -> Perks.effect(x, who));
        UseEntityCallback.EVENT.register((p, l, hand, e, hit) -> Notes.feed(p, hand, e));

        SagaEvents.ALLOW_CAST.register(Sessions::wand);
        SagaEvents.SPELL_CAST.register((p, id) -> { Sessions.cast(p, id); Notes.cast(p, id); Perks.cast(p); Paths.cast(p, id); });
        SagaEvents.SPELL_HIT.register((p, id, t, b) -> { Notes.hit(p, id, t); Perks.hit(p, id, t); Paths.hit(p, id, t); });
        SagaEvents.HAPPENED.register((p, what, n) -> { Sessions.happened(p, what); Notes.happened(p, what); Paths.happened(p, what); });
        SagaEvents.POTION_BREWED.register((p, id, strikes) -> Notes.brewed(p, id));
        SagaEvents.ANCHOR_REACHED.register((p, a, first) -> Notes.reached(p, a));
        SagaEvents.STAGE_CHANGED.register((s, a, b) -> { for (ServerPlayer p : StoryMode.followers(s)) Net.dirty(p); if (b.ordinal() > a.ordinal()) Perks.stage(s); });
        SagaEvents.ENTERED.register((p, login) -> { ServerPupil.takeBack(p); Net.dirty(p); });
        SagaEvents.NPC_TALK.register(SagaEvents.SHOW, Teachers::talk);          // the story speaks first

        SagaTick.every("mastery", "lessons", 1, s -> { Moment.tickAll(); Sessions.tick(s); });
        SagaTick.every("mastery", "jobs", 1, s -> { Teachers.jobs(s); Perks.swoops(); Paths.tick(s); });
        SagaTick.every("mastery", "bows", 2, Perks::bows);
        SagaTick.every("mastery", "perks", 10, s -> { Perks.slow(s); for (ServerPlayer p : s.getPlayerList().getPlayers()) Paths.bottles(p); });
        SagaTick.every("mastery", "notes", 10, Notes::tick);
        SagaTick.every("mastery", "sync", 10, Net::flush);
        SagaTick.every("mastery", "quills", 40, s -> { Teachers.quills(s); for (ServerPlayer p : s.getPlayerList().getPlayers()) if (Sessions.of(p) == null) ServerPupil.takeBack(p);      // a lent thing hidden in a chest
             s.getPlayerList().getPlayers().forEach(Garden::remind); });
    }
}
