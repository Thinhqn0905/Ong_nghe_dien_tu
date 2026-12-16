function R = sim3sig_bitexact(RUN, scratch)
% So sanh bit-exact: dsp_sos.c (gcc host, harness fw_ref.exe) so voi mo hinh Simulink sim3sig_fwtest.
rng(7); fs = 16000; N = 64000; t = (0:N-1)'/fs;
pack = @(x) int32(round(min(max(x,-1),1-2^-23)*2^23))*int32(256) + int32(randi([0 255],size(x)));  % byte thap bat ky -> kiem >>8
V = {};
V{1} = pack(0.2*sin(2*pi*80*t).*(mod(t,0.8)<0.1) + 0.01*randn(N,1));
V{2} = int32(randi([-2^31 2^31-1],N,1));                      % ngau nhien toan thang: clip nhieu
V{3} = pack(0.5*chirp(t,10,4,7000));
V{4} = pack([zeros(8000,1); 0.3*ones(8000,1); -0.3*ones(8000,1); 0.001*randn(N-24000,1)]);
gains = [-12 -5 0 7 12 24]; names = {'heart_like','rand_fullscale','chirp','dc_steps'};
R = struct('vec',{},'mode',{},'dec',{},'gain',{},'maxlsb',{},'nmis',{},'n',{},'clipC',{},'clipSL',{},'nsamples',{}); c = 0;
mdl = 'sim3sig_fwtest'; addpath(RUN); load_system(fullfile(RUN,[mdl '.slx']));
for v = 1:4
  for mode = 0:2
    for dec = 0:1
      for g = gains(mod([v+mode+dec, v+mode+dec+3],6)+1)
        c = c+1; w = V{v};
        fid = fopen(fullfile(scratch,'bx_in.i32'),'wb'); fwrite(fid,w,'int32'); fclose(fid);
        cmd = sprintf('"%s" "%s" "%s" %d %d %d "%s"', fullfile(scratch,'fw_ref.exe'), fullfile(scratch,'bx_in.i32'), fullfile(scratch,'bx_out.i16'), mode, dec, g, fullfile(scratch,'bx_clip.txt'));
        [st,msg] = system(cmd); assert(st==0, msg);
        fid = fopen(fullfile(scratch,'bx_out.i16'),'rb'); yc = fread(fid,Inf,'int16'); fclose(fid);
        clipC = str2double(fileread(fullfile(scratch,'bx_clip.txt')));
        assignin('base','fw_words',double(w)); assignin('base','fw_mode',mode); assignin('base','fw_dec',dec);
        assignin('base','fw_gdb',g); assignin('base','fw_warm',0); assignin('base','fw_stop',(N/256-1)*0.016);
        o = sim(mdl); pcm = squeeze(o.fw_o_pcm); nn = squeeze(o.fw_o_n); ck = squeeze(o.fw_o_clips);
        ys = zeros(0,1);
        for k = 1:size(pcm,2), ys = [ys; double(pcm(1:nn(k),k))]; end %#ok<AGROW>
        assert(numel(ys)==numel(yc), 'do dai khac nhau: %d vs %d', numel(ys), numel(yc));
        d = abs(ys - yc);
        R(c) = struct('vec',names{v},'mode',mode,'dec',dec,'gain',g,'maxlsb',max(d),'nmis',sum(d>0),'n',numel(yc),'clipC',clipC,'clipSL',ck(end),'nsamples',N);
      end
    end
  end
end
fprintf('bitexact: %d ca, max |diff| = %g LSB, tong mau khac = %d / %d, clip khac ca = %d\n', numel(R), max([R.maxlsb]), sum([R.nmis]), sum([R.n]), sum([R.clipC]~=[R.clipSL]));
writetable(struct2table(R), fullfile(RUN,'bitexact_results.csv'));
end
