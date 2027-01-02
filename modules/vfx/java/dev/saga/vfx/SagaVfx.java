package dev.saga.vfx;

import dev.saga.core.api.Fx;

/** Entry point of the vfx module: what the server sends and which sounds exist. All drawing is in the client package. */
public final class SagaVfx {
    private SagaVfx() {}
    public static void init() {
        Net.register(); Sounds.register();
        FxImpl fx = new FxImpl(); fx.listen(); Fx.provide(fx);
    }
}
