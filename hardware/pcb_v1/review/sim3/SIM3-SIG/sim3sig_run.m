function sim3sig_run(RUN)
% Kich ban tat dinh (tuan tu): tuong thich SIM2-S, gain/clip, 16 vs 8 kHz, khoi dong analog, dang song PNG.
M = jsondecode(fileread(fullfile(RUN,'export_meta.json'))); mdl = 'sim3sig_chain'; load_system(fullfile(RUN,[mdl '.slx']));
rows = {}; W = struct();
    function r = go(tag, c, keep)
        c = sim3sig_lib('fill', M, c); t0 = tic; in = sim3sig_lib('mkinput', mdl, RUN, c); out = sim(in);
        if ~isempty(out.ErrorMessage), error(out.ErrorMessage); end
        r = sim3sig_lib('post', out, c, keep); r.sec = toc(t0); r.tag = tag; r.c = c;
        rows(end+1,:) = {tag, c.path, c.src, c.L, c.mode, c.dec, c.G, c.warm, c.st_on, r.snr, r.clipT, r.peakT, r.rmsT, r.sec}; %#ok<AGROW>
        fprintf('%-28s snr=%7.3f clip=%d peak=%d rms=%.1f (%.0fs)\n', tag, r.snr, r.clipT, r.peakT, r.rmsT, r.sec);
    end
d = sim3sig_lib('defaults');
% A. tuong thich SIM2-S (G=24, 8 kHz, nhieu danh dinh: LA50 att20 Lc40 lfx3)
for p = {'dig','ana'}
    c = d; c.path = p{1}; c.G = 24; W.(['heart_' p{1}]) = go(['A_heart_' p{1}], c, true);
    c = d; c.path = p{1}; c.G = 24; c.src = 'lung'; c.lungi = 0; c.mode = 2; c.L = 34.6; W.(['lung_' p{1}]) = go(['A_lung_' p{1}], c, true);
end
% B. gain x muc x duong (tim, 8 kHz)
for p = {'dig','ana'}, for L = [90 112], for G = [0 12 24]
    c = d; c.path = p{1}; c.L = L; c.G = G; go(sprintf('B_%s_L%d_G%d', p{1}, L, G), c, false);
end, end, end
% C. 16 kHz khong decimate (tim va phoi)
c = d; c.dec = 0; c.G = 12; go('C_heart_dig_16k', c, false);
c = d; c.dec = 0; c.G = 24; c.src = 'lung'; c.mode = 2; c.L = 34.6; go('C_lung_dig_16k', c, false);
c = d; c.src = 'heart_real'; c.G = 12; go('C_heart_real_dig', c, false);
% D. khoi dong analog (DSP gia dinh o phia host sau khi bo Td): bo 0 / 3.5 / 14 s
for Td = [0 3.5 14]
    wb = ceil(Td/0.016);
    c = d; c.path = 'ana'; c.dur = 40; c.warm = wb; c.G = 12; c.st_on = false; r0 = go(sprintf('D_ana_Td%.1f_base', Td), c, true);
    c.st_on = true; r1 = go(sprintf('D_ana_Td%.1f_start', Td), c, true); W.(sprintf('D%d', round(Td*10))) = struct('base', r0, 'start', r1);
end
T = cell2table(rows, 'VariableNames', {'tag','path','src','L','mode','dec','G','warm','st_on','snr','clipT','peakT','rmsT','sec'});
writetable(T, fullfile(RUN,'scenarios.csv')); save(fullfile(RUN,'scenario_waves.mat'), 'W', '-v7');
end
