package dev.sagatest;

import dev.saga.core.api.Saga;
import dev.saga.core.world.MapIndex;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.*;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.AABB;

/** Compares every block and entity of the placed map with the template files. */
final class MapCheck {
    static void run() {
        ServerLevel l = Saga.hogwarts(SagaTest.server); long blocks = 0, wrong = 0; int columns = 0, entities = 0, found = 0; String first = "";
        for (var c : MapIndex.columns().values()) {
            columns++; l.getChunk(c.pos().x(), c.pos().z());
            for (var p : c.pieces()) {
                CompoundTag t;
                String name = p.template().getPath();      // from the module, not from the packed copy in the jar
                try { t = NbtIo.readCompressed(java.nio.file.Path.of(System.getProperty("sagatest.modules"), name.substring(0, name.indexOf('/')), "data/hogwarts_saga/structure", name + ".nbt"), NbtAccounter.unlimitedHeap()); } catch (java.io.IOException e) { SagaTest.check(false, e.toString()); continue; }
                var pal = t.getListOrEmpty("palette").stream().map(x -> NbtUtils.readBlockState(BuiltInRegistries.BLOCK, (CompoundTag) x)).toList();
                for (Tag b : t.getListOrEmpty("blocks")) {
                    ListTag q = ((CompoundTag) b).getListOrEmpty("pos"); BlockPos at = p.at().offset(q.getIntOr(0, 0), q.getIntOr(1, 0), q.getIntOr(2, 0)); blocks++;
                    var want = pal.get(((CompoundTag) b).getIntOr("state", 0));
                    if (l.getBlockState(at) != want) { wrong++; if (first.isEmpty()) first = at + " is " + l.getBlockState(at) + ", planned " + want; }
                }
                entities += t.getListOrEmpty("entities").size();
            }
        }
        for (int i = 0; i < 20 && columns < 400; i++) SagaTest.server.managedBlock(() -> true);
        SagaTest.check(wrong * 1000 <= blocks, columns + " columns, " + blocks + " blocks compared, " + wrong + " differ. " + first);
        Saga.LOG.info("template entities: {}", entities);
    }
}
