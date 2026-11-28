function ana_dsp_check(output_dir)
% ANA_DSP02: checkpoint độc lập bằng công thức HPF bậc một.
f = [20;30;40;60;100;500;1000;2000];
fc = [20,40,60];
rows = zeros(numel(f)*numel(fc), 4);
k = 1;
for j = 1:numel(fc)
    for i = 1:numel(f)
        g = -10*log10(1 + (fc(j)/f(i))^2);
        ref = -10*log10(1 + (fc(j)/100)^2);
        rows(k,:) = [f(i), fc(j), g, g-ref];
        k = k+1;
    end
end
if ~exist(output_dir, 'dir'), mkdir(output_dir); end
t = array2table(rows, 'VariableNames', {'frequency_hz','cutoff_hz','gain_db','relative_to_100hz_db'});
writetable(t, fullfile(output_dir, 'checkpoints_matlab.csv'));
fid = fopen(fullfile(output_dir, 'matlab_version.txt'), 'w');
fprintf(fid, '%s\n', version);
fclose(fid);
end
