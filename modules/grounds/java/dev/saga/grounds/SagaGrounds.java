package dev.saga.grounds;

/** Land, village, station, pitch and hidden sets. The places are data (saga_map/grounds.json, made by gen/); the code is the modelled things ({@link Props}), the train's windows and the carriages. */
public final class SagaGrounds {
    private SagaGrounds() {}
    public static void init() { Props.init(); TrainWindow.init(); Carriages.init(); }
}
