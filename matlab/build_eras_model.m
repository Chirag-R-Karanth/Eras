function model = build_eras_model()
%BUILD_ERAS_MODEL Construct the Simulink model in the current session.
model = 'eras_link_model';
if bdIsLoaded(model)
    return
end

new_system(model);
workspace = get_param(model, 'ModelWorkspace');
profiles = eras_profiles();
assignin(workspace, 'erasInputs', [profiles{5, 3:6}, 15, 128, 5].');

set_param(model, 'Solver', 'FixedStepDiscrete', 'FixedStep', '1', ...
    'StopTime', '0', 'ReturnWorkspaceOutputs', 'on');

add_block('simulink/Sources/Constant', [model '/Scenario'], ...
    'Value', 'erasInputs', 'SampleTime', '1', ...
    'Position', [40 125 130 165]);
add_block('simulink/User-Defined Functions/MATLAB Function', ...
    [model '/Link metrics'], 'Position', [190 115 310 175]);
chart = find(sfroot, '-isa', 'Stateflow.EMChart', 'Path', [model '/Link metrics']);
chart.Script = sprintf(['function metrics = evaluate(inputs)\n' ...
    '%%#codegen\nmetrics = eras_metrics(inputs);\nend\n']);

add_block('simulink/Sinks/To Workspace', [model '/Metrics log'], ...
    'VariableName', 'erasMetrics', 'SaveFormat', 'Array', ...
    'Position', [385 45 480 75]);
add_block('simulink/Signal Routing/Demux', [model '/Split metrics'], ...
    'Outputs', '4', 'Position', [370 110 375 260]);

add_line(model, 'Scenario/1', 'Link metrics/1', 'autorouting', 'on');
add_line(model, 'Link metrics/1', 'Metrics log/1', 'autorouting', 'on');
add_line(model, 'Link metrics/1', 'Split metrics/1', 'autorouting', 'on');

labels = {'Modeled BER', 'Payload Mbps', 'Goodput Mbps', 'One-way ms'};
for index = 1:numel(labels)
    top = 95 + 40*index;
    add_block('simulink/Ports & Subsystems/Out1', [model '/' labels{index}], ...
        'Position', [475 top 505 top+14]);
    add_line(model, sprintf('Split metrics/%d', index), ...
        [labels{index} '/1'], 'autorouting', 'on');
end
end
