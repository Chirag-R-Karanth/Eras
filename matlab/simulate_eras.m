function results = simulate_eras(options)
%SIMULATE_ERAS Run all six profiles in MATLAB or Simulink.
arguments
    options.Engine (1,1) string {mustBeMember(options.Engine, ["matlab", "simulink"])} = "matlab"
    options.EbN0dB (1,1) double {mustBeInRange(options.EbN0dB, -30, 60)} = 15
    options.PacketBytes (1,1) double {mustBeInteger, mustBeInRange(options.PacketBytes, 1, 65535)} = 128
    options.DistanceKm (1,1) double {mustBeInRange(options.DistanceKm, 0, 100000)} = 5
    options.Trials (1,1) double {mustBeInteger, mustBeInRange(options.Trials, 1, 10000000)} = 100000
    options.Seed (1,1) double {mustBeInteger, mustBeInRange(options.Seed, 0, 2^32-1)} = 42
end

profiles = eras_profiles();
results = profiles(:, 1:2);
metrics = NaN(height(profiles), 4);
sampled = NaN(height(profiles), 1);
if options.Engine == "simulink"
    model = build_eras_model();
end

for index = 1:height(profiles)
    inputs = [profiles{index, 3:6}, options.EbN0dB, ...
        options.PacketBytes, options.DistanceKm].';
    if options.Engine == "simulink"
        simulation = Simulink.SimulationInput(model);
        simulation = simulation.setVariable('erasInputs', inputs, 'Workspace', model);
        output = sim(simulation);
        metrics(index, :) = reshape(output.get('erasMetrics'), 1, 4);
    else
        metrics(index, :) = eras_metrics(inputs).';
    end

    ber = metrics(index, 1);
    if ~isnan(ber)
        seed = mod(options.Seed + index - 1, 2^32);
        stream = RandStream('mt19937ar', 'Seed', seed);
        sampled(index) = mean(rand(stream, options.Trials, 1) < ber);
    end
end

results.modeled_ber = metrics(:, 1);
results.sampled_ber = sampled;
results.payload_mbps = metrics(:, 2);
results.goodput_mbps = metrics(:, 3);
results.one_way_ms = metrics(:, 4);
end
