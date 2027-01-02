package dev.saga.magic.mixin;

import com.llamalad7.mixinextras.injector.*;
import com.llamalad7.mixinextras.injector.wrapoperation.*;
import org.spongepowered.asm.mixin.*;
import org.spongepowered.asm.mixin.injection.*;
import org.spongepowered.asm.mixin.injection.callback.*;
import com.magicwizard.house.sorting.QuestionBank;

/** The hat asks four questions, not seven. */
@Mixin(value = QuestionBank.class, remap = false)
abstract class QuestionBankMixin {
    @ModifyReturnValue(method = "questionsPerSort", at = @At("RETURN"))
    private static int saga$four(int n) { return Math.min(n, 4); }
}
