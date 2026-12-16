function varargout = sim3sig_lib(fn, varargin)
% Thu vien: thiet lap ca, tao SimulationInput, tinh SNR sau DSP.
[varargout{1:nargout}] = feval(fn, varargin{:});
end

function c = defaults()
c = struct('path','dig','src','heart','bpm',72,'lungi',0,'L',90,'LA',50,'att',20,'Lc',40,'dsens',0,'eps',0,'lfx',3, ...
    'mode',1,'dec',1,'G',12,'warm',16,'dur',24,'st_on',false);
end

function c = fill(M, c)
% M = export_meta.json (da jsondecode). Cac he so quy doi giong SIM2-S.evaluate().
LREF = M.LREF; d = M.PATH.(c.path);
c.sens = d.sens; g = 10^(c.dsens/20);
c.a_sig = 10^((c.L-LREF)/20)*g; c.a_amb = 10^((c.LA-c.att-LREF)/20)*g; c.a_con = 10^((c.Lc-LREF)/20)*g;
c.el_std = M.(['el_std_' c.path])*10^(c.eps/20); c.el_x = sqrt(10^(c.lfx/10)-1);
end

function in = mkinput(mdl, RUN, c)
in = Simulink.SimulationInput(mdl);
in = in.setVariable('sg_c', c, 'Workspace', 'global-workspace');
in = in.setVariable('sg_RUN', RUN, 'Workspace', 'global-workspace');
end

function r = post(out, c, keep)
% Tra SNR (S/N), clip, dem mau, dang song (neu keep).
fs = 16000/(1+c.dec); band = [20 200]; if c.mode==2, band = [100 1000]; end
j = @(t) join_frames(out.(['sg_o' t '_pcm']), out.(['sg_o' t '_n']));
ys = j('S'); yn = j('N'); yt = j('T'); nT = squeeze(out.sg_oT_n); ck = squeeze(out.sg_oT_clips);
sk = fs; ys1 = ys(sk+1:end); yn1 = yn(sk+1:end);
Ps = bandp(ys1, fs, band); Pn = bandp(yn1, fs, band);
r = struct('snr', 10*log10(Ps/Pn), 'clipT', ck(end), 'nT', nT(:)', 'peakT', max(abs(yt)), 'rmsT', sqrt(mean(yt.^2)), 'fs', fs);
if keep, r.ys = int16(ys); r.yn = int16(yn); r.yt = int16(yt); end
end

function y = join_frames(pcm, n)
pcm = squeeze(pcm); n = squeeze(n); y = zeros(sum(n),1); o = 0;
for k = 1:size(pcm,2), y(o+1:o+n(k)) = double(pcm(1:n(k),k)); o = o+n(k); end
end

function p = bandp(y, fs, band)
nps = 8192*fs/8000; [S,f] = pwelch(y, hann(nps,'periodic'), nps/2, nps, fs);
m = f>=band(1) & f<band(2); p = sum(S(m))*(f(2)-f(1));
end
