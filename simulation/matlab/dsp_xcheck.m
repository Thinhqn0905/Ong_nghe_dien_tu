function dsp_xcheck()
% Tính từ cấu hình và WAV gốc, ghi CSV trước bước đối chiếu.
job = jsondecode(fileread('job.json'));
cfg = jsondecode(fileread('source/phase1.json'));
fs = cfg.acquisition.sample_rate_hz;
hz = job.checkpoints_hz(:);
w = 2*pi*hz/fs;
q = exp(-1i*w);
modes = ["heart", "lung"];
response = table();
sections = table();
for mode = modes
    band = cfg.dsp.(mode + "_band_hz");
    [z,p,k] = butter(job.order, band/(fs/2), 'z');
    [sos,g] = zp2sos(z,p,k);
    assert(size(sos,1) == job.order && all(abs(p) < 1), 'SOS không ổn định.');
    h = g*ones(size(q));
    logDerivative = zeros(size(q));
    for s = 1:size(sos,1)
        b = sos(s,1:3);
        a = sos(s,4:6);
        B = b(1) + b(2)*q + b(3)*q.^2;
        A = a(1) + a(2)*q + a(3)*q.^2;
        h = h.*(B./A);
        logDerivative = logDerivative + (b(2)*q + 2*b(3)*q.^2)./B ...
            - (a(2)*q + 2*a(3)*q.^2)./A;
    end
    response = [response; table(repmat(mode,numel(hz),1),hz,20*log10(abs(h)), ...
        rad2deg(unwrap(angle(h))),real(logDerivative)*1000/fs, ...
        'VariableNames',{'mode','frequency_hz','gain_db','phase_deg','group_delay_ms'})];
    sections = [sections; table(repmat(mode,size(sos,1),1),(1:size(sos,1))', ...
        repmat(g,size(sos,1),1),sos(:,1),sos(:,2),sos(:,3),sos(:,4),sos(:,5),sos(:,6), ...
        'VariableNames',{'mode','section','gain','b0','b1','b2','a0','a1','a2'})];
end
writetable(response,'matlab_response.csv');
writetable(sections,'matlab_sos.csv');

cutoffs = cfg.dsp.model_cutoffs_hz;
hp = zeros(numel(cutoffs),5);
for j = 1:numel(cutoffs)
    fc = cutoffs(j);
    [b,a] = butter(1,2*pi*fc,'high','s');
    [b,a] = bilinear(b,a,fs);
    c = pi*fc/fs;
    assert(max(abs([b,a] - [1,-1,1+c,c-1]/(1+c))) <= 1e-12, 'Sai hệ số HPF.');
    hp(j,:) = [fc,b,a];
end
writetable(array2table(hp,'VariableNames',{'cutoff_hz','b0','b1','a0','a1'}),'matlab_hpf.csv');
energy = table();
metadata = table();
firs = table();
for r = 1:numel(job.records)
    record = job.records(r);
    if ~isfile(record.wav)
        continue
    end
    info = audioinfo(record.wav);
    [x,nativeFs] = audioread(record.wav);
    assert(info.BitsPerSample == 16 && size(x,2) == 1 && nativeFs == record.native_fs_hz, ...
        'WAV cần là mono PCM16 với Fs gốc theo đặc tả.');
    up = fs/nativeFs;
    [native,defaultFir] = resample(x,up,1);
    fir = fir1(record.taps-1,record.fir_cutoff_hz/(fs/2),kaiser(record.taps,job.kaiser_beta));
    matched = resample(x,up,1,up*fir);
    assert(numel(native) == up*numel(x) && numel(matched) == numel(native), 'Sai độ dài replay.');
    id = string(record.id);
    for variant = ["default", "matched"]
        if variant == "default"
            before = native;
            taps = defaultFir(:)/up;
        else
            before = matched;
            taps = fir(:);
        end
        firs = [firs; table(repmat(id,numel(taps),1),repmat(variant,numel(taps),1), ...
            (0:numel(taps)-1)',taps,'VariableNames',{'signal','variant','index','coefficient'})];
        metadata = [metadata; table(id,variant,nativeFs,numel(x),fs,numel(before), ...
            numel(taps),max(abs(before)), 'VariableNames', ...
            {'signal','variant','native_fs_hz','native_samples','fs_hz','samples','taps','peak_FS'})];
        [p0,e0] = bandPower(before,fs,job.bands_hz);
        for j = 1:size(hp,1)
            after = filter(hp(j,2:3),hp(j,4:5),before);
            [p1,e1] = bandPower(after,fs,job.bands_hz);
            count = size(job.bands_hz,1);
            assert(all(p0 > 0), 'Thiếu năng lượng tham chiếu.');
            energy = [energy; table(repmat(id,count,1),repmat(variant,count,1), ...
                repmat(hp(j,1),count,1),job.bands_hz(:,1),job.bands_hz(:,2),p0,p1, ...
                100*(p0-p1)./p0,repmat(max(e0,e1),count,1), 'VariableNames', ...
                {'signal','variant','cutoff_hz','band_low_hz','band_high_hz', ...
                 'before_FS2','after_FS2','loss_pct','parseval_error_FS2'})];
        end
    end
end
if ~isempty(energy)
    writetable(energy,'matlab_energy.csv');
    writetable(metadata,'matlab_replay.csv');
    writetable(firs,'matlab_fir.csv');
end
signalToolbox = ver('signal');
tool = struct('matlab',version,'release',version('-release'),'signal',signalToolbox.Version);
fid = fopen('matlab_version.json','wt','n','UTF-8');
fprintf(fid,'%s\n',jsonencode(tool));
fclose(fid);
fprintf('MATLAB %s, Fs=%d Hz, %d checkpoint, %d dòng replay.\n', ...
    version,fs,height(response),height(energy));
end

function [power,error] = bandPower(x,fs,bands)
% Parseval một phía, cửa sổ chữ nhật, mép trên mở.
n = numel(x);
spectrum = fft(x);
k = (0:floor(n/2))';
hz = k*(1/(n*(1/fs)));
bins = abs(spectrum(k+1)/n).^2;
last = numel(bins) - (mod(n,2) == 0);
bins(2:last) = 2*bins(2:last);
error = abs(sum(bins)-mean(x.^2));
power = zeros(size(bands,1),1);
for j = 1:size(bands,1)
    power(j) = sum(bins(hz >= bands(j,1) & hz < bands(j,2)));
end
end
