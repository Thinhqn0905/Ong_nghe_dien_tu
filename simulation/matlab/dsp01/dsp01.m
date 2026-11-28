function dsp01(configPath, outputDir)
% Tính DSP01 trực tiếp từ JSON, độc lập với Python.
config = jsondecode(fileread(configPath));
dsp = config.dsp;
logGrid = round(logspace(log10(dsp.sweep_min_hz), log10(dsp.sweep_max_hz), 601), 9);
logGrid([1 end]) = [dsp.sweep_min_hz dsp.sweep_max_hz];
frequency = unique([logGrid(:); dsp.checkpoint_hz(:); dsp.relative_reference_hz]);
cutoffs = sort(dsp.model_cutoffs_hz(:));
reference = frequency == dsp.relative_reference_hz;
assert(all(diff(frequency) > 0) && nnz(reference) == 1, 'Invalid frequency grid.');

if ~isfolder(outputDir)
    mkdir(outputDir);
end
toolbox = ver('signal');
assert(~isempty(toolbox), 'Signal Processing Toolbox is required for freqs.');
versionFile = fopen(fullfile(outputDir, 'matlab_version.json'), 'w', 'n', 'UTF-8');
assert(versionFile ~= -1, 'Cannot open MATLAB version file.');
versionCleanup = onCleanup(@() fclose(versionFile));
fprintf(versionFile, '%s\n', jsonencode(struct('MATLAB', version, 'Signal_Processing_Toolbox', toolbox.Version)));
clear versionCleanup

responseFile = fopen(fullfile(outputDir, 'response_matlab.csv'), 'w', 'n', 'UTF-8');
assert(responseFile ~= -1, 'Cannot open MATLAB response file.');
responseCleanup = onCleanup(@() fclose(responseFile));
fprintf(responseFile, 'frequency_hz,cutoff_hz,gain_db,relative_to_100hz_db,implementation\n');

magnitudeDb = zeros(numel(frequency), numel(cutoffs));
transferDb = magnitudeDb;
for index = 1:numel(cutoffs)
    cutoff = cutoffs(index);
    magnitudeDb(:, index) = 20 * log10(frequency ./ hypot(frequency, cutoff));
    transfer = freqs([1 0], [1 2*pi*cutoff], 2*pi*frequency);
    transferDb(:, index) = 20 * log10(abs(transfer(:)));
end
for row = 1:numel(frequency)
    for index = 1:numel(cutoffs)
        fprintf(responseFile, '%.17g,%.17g,%.17g,%.17g,matlab_magnitude\n', ...
            frequency(row), cutoffs(index), magnitudeDb(row, index), ...
            magnitudeDb(row, index) - magnitudeDb(reference, index));
        fprintf(responseFile, '%.17g,%.17g,%.17g,%.17g,matlab_freqs\n', ...
            frequency(row), cutoffs(index), transferDb(row, index), ...
            transferDb(row, index) - transferDb(reference, index));
    end
end
clear responseCleanup

assert(all(abs(magnitudeDb - transferDb) <= 1e-10, 'all'), 'DSP01 methods disagree.');
assert(all(diff(magnitudeDb, 1, 1) > 0, 'all') && all(diff(transferDb, 1, 1) > 0, 'all'), ...
    'DSP01 gain must increase strictly.');
fprintf('DSP01 MATLAB: %d frequencies, %d cutoffs.\n', numel(frequency), numel(cutoffs));
end
