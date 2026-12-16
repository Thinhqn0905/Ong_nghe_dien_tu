function T = sim3sig_mc(RUN, name, N, Lc, seed)
% Monte Carlo parsim (<=4 worker): tim, duong so (BLE), gain +12 dB. Luu thong ke, khong luu dang song.
rs = RandStream('mt19937ar','Seed',seed); M = jsondecode(fileread(fullfile(RUN,'export_meta.json')));
mdl = 'sim3sig_chain'; load_system(fullfile(RUN,[mdl '.slx']));
d = sim3sig_lib('defaults'); bpms = [60 72 90 105 120]; CIs = [7.5 15 30 50]; U = @(a,b) a + (b-a)*rand(rs);
P = repmat(struct('L',0,'LA',0,'att',0,'Lc',0,'dsens',0,'eps',0,'lfx',0,'bpm',0,'dec',0,'CI',0,'ppe',0,'phi',0), N, 1);
for i = 1:N
    P(i) = struct('L',U(Lc-10,Lc+10),'LA',U(40,60),'att',U(10,30),'Lc',U(30,50),'dsens',U(-1,1),'eps',U(-2,2),'lfx',U(0,6), ...
        'bpm',bpms(randi(rs,5)),'dec',randi(rs,2)-1,'CI',CIs(randi(rs,4)),'ppe',randi(rs,5)+1,'phi',rand(rs));
end
in(1:N) = Simulink.SimulationInput(mdl); C = cell(N,1);
for i = 1:N
    c = d; c.L = P(i).L; c.LA = P(i).LA; c.att = P(i).att; c.Lc = P(i).Lc; c.dsens = P(i).dsens; c.eps = P(i).eps; c.lfx = P(i).lfx;
    c.bpm = P(i).bpm; c.dec = P(i).dec; c.G = 12; c = sim3sig_lib('fill', M, c); C{i} = c;
    in(i) = sim3sig_lib('mkinput', mdl, RUN, c);
end
if isempty(gcp('nocreate')), parpool('Processes', 4); end
pctRunOnAll(sprintf('addpath(''%s''); addpath(''%s'')', fileparts(which('sim3sig_lib')), RUN));
t0 = tic; out = parsim(in, 'UseParallel', true, 'TransferBaseWorkspaceVariables', 'off', 'ShowProgress', 'off'); tw = toc(t0);
R = struct('snr',nan,'clipT',nan,'sec',nan,'ok',false,'drops',nan,'loss',nan,'lat95',nan,'maxq',nan);
R = repmat(R, N, 1);
for i = 1:N
    if ~isempty(out(i).ErrorMessage), warning('ca %d: %s', i, out(i).ErrorMessage); continue; end
    r = sim3sig_lib('post', out(i), C{i}, false);
    s = sim3sig_ble(r.nT, P(i).CI/1e3, P(i).ppe, 12, P(i).phi*P(i).CI/1e3, 0, C{i}.warm, rs);
    R(i) = struct('snr',r.snr,'clipT',r.clipT,'sec',out(i).SimulationMetadata.TimingInfo.ExecutionElapsedWallTime,'ok',s.ok,'drops',s.drops,'loss',s.loss_frac,'lat95',s.lat_p95_ms,'maxq',s.maxq);
end
T = [struct2table(P) struct2table(R)]; T.dec = 8000*(2-T.dec); T.Properties.VariableNames{'dec'} = 'fs_out';
writetable(T, fullfile(RUN, ['mc_' name '.csv'])); fprintf('MC %s: N=%d, wall=%.0f s, sum sim=%.0f s\n', name, N, tw, sum(T.sec,'omitnan'));
end
