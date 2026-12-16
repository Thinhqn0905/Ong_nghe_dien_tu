% Doi chung doc lap (MATLAB R2025a): DSP firmware SOS + decimate + pwelch bang SNR, tu dau vao truoc-DSP da luu.
d = getenv('SIM2S_RUN'); P = jsondecode(fileread(fullfile(d,'xcheck_params.json')));
fid=fopen(fullfile(d,'xcheck_sig_pre_dsp.f64'),'r'); xs=fread(fid,Inf,'float64'); fclose(fid);
fid=fopen(fullfile(d,'xcheck_noise_pre_dsp.f64'),'r'); xn=fread(fid,Inf,'float64'); fclose(fid);
g = 10^(P.G/20)*32767;
f = @(x) sosfilt(P.sos_bp, downsample(sosfilt(P.sos_aa, x),2))*g;
bp = @(y) bandpwr(y, 8000, P.band);
Ps = bp(f(xs)); Pn = bp(round(f(xn)));  % noise qua lam tron PCM16
fprintf('MATLAB Ps=%.6g Pn=%.6g SNR=%.4f dB | python SNR=%.4f dB | diff=%.4f dB\n', Ps, Pn, 10*log10(Ps/Pn), P.snr_py, 10*log10(Ps/Pn)-P.snr_py);
function p = bandpwr(y, fs, band)
  [S,fr] = pwelch(y, hann(8192,'periodic'), 4096, 8192, fs);
  m = fr>=band(1) & fr<band(2); p = sum(S(m))*(fr(2)-fr(1));
end
