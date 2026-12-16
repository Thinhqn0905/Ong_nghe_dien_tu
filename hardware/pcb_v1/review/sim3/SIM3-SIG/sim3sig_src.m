function x = sim3sig_src(name, c, R)
% Nguon va nhieu don vi (doc tu file f64 cua lan chay) cho khoi Signal From Workspace.
N = round(c.dur*16000);
switch name
    case 'xh'
        switch c.src
            case 'heart', x = readf64(fullfile(R,sprintf('heart_%d.f64', c.bpm)));
            case 'heart_real', x = readf64(fullfile(R,'heart_real.f64'));
            case 'lung', x = readf64(fullfile(R,sprintf('lung_%d.f64', c.lungi)));
        end
        x = repmat(x, ceil(N/numel(x)), 1);
    case 'xa', x = readf64(fullfile(R,'noise_amb.f64'));
    case 'xc', x = readf64(fullfile(R,'noise_con.f64'));
    case 'xe1', x = readf64(fullfile(R,'noise_el_hi.f64'));
    case 'xe2', x = readf64(fullfile(R,'noise_el_lo.f64'));
    case 'xst'
        if c.st_on, x = readf64(fullfile(R,'startup_adc_fs.f64')); else, x = zeros(N,1); end
end
x = x(1:N);
end
