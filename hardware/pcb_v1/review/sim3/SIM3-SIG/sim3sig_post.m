function sim3sig_post(RUN)
% PNG + thong ke tu scenario_waves.mat va mc_*.csv
S = load(fullfile(RUN,'scenario_waves.mat')); W = S.W; fp = @(f) fullfile(RUN,f);
% 1. dang song dau ra app (PCM16 sau DSP, 8 kHz), cua so 4 s
f = figure('Visible','off','Position',[50 50 1100 700]); tl = tiledlayout(f,4,1,'TileSpacing','compact');
cases = {'heart_dig','heart_ana','lung_dig','lung_ana'}; ttl = {'Tim, ICS-43434 (so), S1=90 dB SPL, G=+24 dB','Tim, ICS-40730 (analog), S1=90 dB SPL, G=+24 dB','Phoi, ICS-43434, 34.6 dB SPL, G=+24 dB','Phoi, ICS-40730, 34.6 dB SPL, G=+24 dB'};
for i = 1:4
    r = W.(cases{i}); t = (0:numel(r.yt)-1)/r.fs; m = t >= 8 & t < 12; nexttile(tl);
    plot(t(m), double(r.yt(m)), 'Color',[.2 .2 .2]); hold on; plot(t(m), double(r.ys(m)), 'r', 'LineWidth',1); grid on;
    title(sprintf('%s: SNR=%.1f dB', ttl{i}, r.snr)); ylabel('PCM16 (LSB)'); if i==4, xlabel('t (s), sau Td'); end
    if i==1, legend('tin hieu + nhieu (ra app)','tin hieu rieng (S)','Location','northeast'); end
end
exportgraphics(f, fp('fig_waveforms.png'), 'Resolution', 130); close(f);
% 2. khoi dong analog
f = figure('Visible','off','Position',[50 50 1100 650]); tiledlayout(f,2,1,'TileSpacing','compact'); out = {};
nexttile; xs = readf64(fullfile(RUN,'startup_adc_fs.f64')); tt = (0:numel(xs)-1)/16000; plot(tt, xs, 'k'); yline([-1 1],'r--'); grid on; xlim([0 20]); ylim([-1.2 1.2]);
title('Dien ap chan ADC kenh analog sau cap nguon (SIM2-A, R1=100k/C2=22u), don vi FS=1.5 V'); ylabel('x/FS');
nexttile; hold on; cl = {'r','b','k'}; k = 0;
for Td = [0 3.5 14]
    k = k+1; w = W.(sprintf('D%d', round(Td*10))); fs = w.base.fs; res = double(w.start.yt) - double(w.base.yt); sg = sqrt(mean(double(w.base.yt).^2));
    nw = fs; nb = floor(numel(res)/nw); rr = zeros(nb,1); for j = 1:nb, rr(j) = sqrt(mean(res((j-1)*nw+1:j*nw).^2)); end
    plot(Td + (0:nb-1) + 0.5, 20*log10(max(rr/sg,1e-6)), '-o', 'Color', cl{k}); 
    v20 = find(rr/sg < 0.1, 1); v40 = find(rr/sg < 0.01, 1);
    out{end+1} = sprintf('Td=%.1f s: max|res|=%d LSB, rms_res(1 s dau)=%.1f LSB (%.1f dB so voi tin hieu), cua so 1 s dau <-20 dB: %s, <-40 dB: %s, clip_DSP=%d', Td, round(max(abs(res))), rr(1), 20*log10(max(rr(1),1e-9)/sg), tern(isempty(v20),'khong',sprintf('+%d s',v20-1)), tern(isempty(v40),'khong',sprintf('+%d s',v40-1)), w.start.clipT); %#ok<AGROW>
end
xlabel('t tu luc cap nguon (s)'); ylabel('rms phan du / rms tin hieu (dB)'); grid on; xlim([0 40]); legend('Td=0','Td=3.5 s','Td=14 s'); ylim([-130 10]);
title('Phan du do qua do khoi dong o dau ra DSP (host) theo thoi gian bo Td');
exportgraphics(f, fp('fig_startup.png'), 'Resolution', 130); close(f);
% ADC chay bao hoa bao lau
sat = find(abs(xs) >= 1, 1, 'last'); out{end+1} = sprintf('ADC bao hoa (|x|>=FS) lan cuoi tai t=%.2f s; |x|>0.1 FS den t=%.2f s; |x|>0.01 FS den t=%.2f s', tt(sat), tt(find(abs(xs)>0.1,1,'last')), tt(find(abs(xs)>0.01,1,'last')));
% 3. Monte Carlo
for nm = {'L90','L70'}
    fn = fp(['mc_' nm{1} '.csv']); if ~isfile(fn), continue; end
    T = readtable(fn); n = height(T); ok20 = T.snr > 20; nl = T.drops == 0; j = ok20 & nl;
    wil = @(k) wilson(k, n);
    out{end+1} = sprintf('MC %s: N=%d, P(SNR>20)=%.3f %s, P(khong mat goi)=%.3f %s, P(ca hai)=%.3f %s, P(clip)=%.3f', nm{1}, n, mean(ok20), wil(sum(ok20)), mean(nl), wil(sum(nl)), mean(j), wil(sum(j)), mean(T.clipT>0)); %#ok<AGROW>
    for fs = [16000 8000], for CI = [7.5 15 30 50]
        m = T.fs_out == fs & T.CI == CI; out{end+1} = sprintf('  %s fs=%5d CI=%4.1f ms: n=%3d  P(no loss)=%.2f  P(joint)=%.2f  loss(mean)=%.3f', nm{1}, fs, CI, sum(m), mean(nl(m)), mean(j(m)), mean(T.loss(m))); end, end %#ok<AGROW>
    for ppe = 2:6, m = T.ppe == ppe; out{end+1} = sprintf('  %s ppe=%d: P(no loss)=%.2f', nm{1}, ppe, mean(nl(m))); end %#ok<AGROW>
    out{end+1} = sprintf('  %s thoi gian mo phong/ca (s): trung vi %.1f, tong %.0f', nm{1}, median(T.sec), sum(T.sec)); %#ok<AGROW>
    f = figure('Visible','off','Position',[50 50 900 360]); tiledlayout(f,1,2);
    nexttile; histogram(T.snr, 30); xline(20,'r'); xlabel('SNR tim sau DSP (dB)'); title(['MC ' nm{1}]); grid on;
    nexttile; scatter(T.L, T.snr, 10, double(nl), 'filled'); colormap(gca, [.8 0 0; 0 .6 0]); yline(20,'r'); xlabel('S1 dinh (dB SPL)'); ylabel('SNR (dB)'); title('xanh = khong mat goi'); grid on;
    exportgraphics(f, fp(['fig_mc_' nm{1} '.png']), 'Resolution', 120); close(f);
end
fid = fopen(fp('post_summary.txt'),'w'); fprintf(fid,'%s\n',out{:}); fclose(fid); fprintf('%s\n',out{:});
end
function s = tern(c,a,b), if c, s = a; else, s = b; end, end
function s = wilson(k,n), z = 1.96; p = k/n; c = (p+z^2/(2*n))/(1+z^2/n); h = z*sqrt(p*(1-p)/n+z^2/(4*n^2))/(1+z^2/n); s = sprintf('[%.3f;%.3f]', c-h, c+h); end
function x = readf64(f), fid = fopen(f,'rb'); x = fread(fid,Inf,'float64'); fclose(fid); end
