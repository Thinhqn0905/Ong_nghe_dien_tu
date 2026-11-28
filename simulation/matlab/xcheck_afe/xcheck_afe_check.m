function xcheck_afe_check(outdir)
% Tính độc lập bằng tổng trở phức và tích phân số.
output = fopen(fullfile(outdir, 'matlab_checkpoints.csv'), 'w');
assert(output >= 0, 'Could not open CSV');
cleanup = onCleanup(@() fclose(output));
fprintf(output, 'metric,value\n');

modes = {'diff', 'SE'};
sensitivity = 10 .^ ([-32, -38] / 20);
fullScale = rms([1.5, 0]);
write('adc_full_scale', fullScale);
for i = 1:numel(modes)
    write(['sensitivity_', modes{i}], 1e3 * sensitivity(i));
end
for spl = [30, 94, 110, 120]
    p = 2e-5 * exp(log(10) * spl / 20);
    write(sprintf('pressure_%d', spl), p);
    for i = 1:numel(modes)
        for gain = [1, 10, 20, 40]
            v = gain * p * sensitivity(i);
            suffix = sprintf('%d_%s_%d', spl, modes{i}, gain);
            write(['adc_', suffix], v);
            write(['headroom_', suffix], 10 * log10(fullScale^2 / v^2));
        end
    end
end

cases = {'fig26_rc', 'adc_16k', 'multi_16k', 'multi_16k_half_c', 'multi_48k'};
sampleRates = [0, 16000, 16000, 16000, 48000];
capScales = [1, 1, 1, 0.5, 1];
for i = 1:numel(cases)
    s = 2i * pi * [20, 100];
    c = capScales(i);
    prefix = cases{i};
    transfer = divider(s, 60000, 1e-6 * c);
    write([prefix, '_output_hz'], corner(60000, 1e-6 * c));
    if sampleRates(i)
        hz = 19e-6 * sampleRates(i);
        transfer = transfer .* s ./ (s + 2 * pi * hz);
        write([prefix, '_internal_hz'], hz);
    end
    if i >= 3
        transfer = transfer .* divider(s, 47180, 1e-6 * c);
        feedbackZ = 1000 + 1 ./ (s * 47e-6 * c);
        transfer = transfer .* (1 + 19000 ./ feedbackZ) / 20;
        write([prefix, '_input_hz'], corner(47180, 1e-6 * c));
        write([prefix, '_feedback_pole_hz'], corner(1000, 47e-6 * c));
        write([prefix, '_feedback_zero_hz'], corner(20000, 47e-6 * c));
    end
    write([prefix, '_20_over_100'], 20 * log10(abs(transfer(1) / transfer(2))));
end

for resistance = [180, 1000, 10000, 19000, 47000, 60000]
    write(sprintf('thermal_%d', resistance), sqrt(4 * 1.380649e-23 * 298.15 * resistance) * 1e9);
end
for band = [20 20 50; 60 500 2000]
    for flicker = [0, 10, 100, 1000]
        vrms = sqrt(integral(@(f) 8.7^2 * (1 + flicker ./ f), band(1), band(2), 'AbsTol', 1e-9));
        write(sprintf('opamp_%d_%d_%d', band(1), band(2), flicker), vrms / 1000);
    end
end
for fs = [16000, 48000]
    write(sprintf('lrck_hz_%d', fs), fs);
    write(sprintf('bclk_hz_%d', fs), fs * 64);
    write(sprintf('mclk_hz_%d', fs), fs * 256);
end

versionFile = fopen(fullfile(outdir, 'matlab_version.txt'), 'w');
assert(versionFile >= 0, 'Could not open version file');
fprintf(versionFile, '%s (%s)\n', version, version('-release'));
fclose(versionFile);
fprintf('MATLAB checkpoints written.\n');

    function write(key, value)
        fprintf(output, '%s,%.17g\n', key, value);
    end
end

function value = divider(s, resistance, capacitance)
value = resistance ./ (resistance + 1 ./ (s * capacitance));
end

function value = corner(resistance, capacitance)
value = (resistance * capacitance)^(-1) / (2 * pi);
end
