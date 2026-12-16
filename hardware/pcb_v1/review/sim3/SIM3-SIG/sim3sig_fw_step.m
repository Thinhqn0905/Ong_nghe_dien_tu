function [pcm, n, clips] = sim3sig_fw_step(words, mode, dec, gdb, warm)
%#codegen
% Tai hien dsp_sos.c (double, cung thu tu phep tinh). 1 goi = 1 khoi DMA 256 tu I2S 32-bit.
% words: int32 [256x1] (24-bit MSB-aligned); warm: so khoi bi bo (nhu warmup_remaining trong capture_ble_app.c).
persistent aa bp ph dcx dcy gl cnt clipc md
if isempty(cnt)
    aa = zeros(2,2); bp = zeros(2,2); ph = 0; dcx = 0; dcy = 0; cnt = 0; clipc = 0;
    g = min(max(double(gdb), -12), 24); gl = 10^(g/20);
    md = double(mode); if md ~= 1 && md ~= 2, md = 0; end
end
pcm = zeros(256,1,'int16'); n = 0;
if cnt < warm
    cnt = cnt + 1; clips = clipc; return;
end
% he so [b0 b1 b2 a1 a2] sao chep nguyen van tu dsp_sos.c
AA = [0.05639757834907701 0.11279515669815401 0.05639757834907701 -0.2459452006514431 0.05354502050960894;
      1.0 2.0 1.0 -0.34027211798158363 0.45760923396027303];
if md == 1 && dec ~= 0
    BP = [0.027859766117136038 0.055719532234272076 0.027859766117136038 -1.4867224117354048 0.6000125837297466;
          1.0 -2.0 1.0 -1.9779155805740032 0.9781786648753787];
elseif md == 2 && dec ~= 0
    BP = [0.28148417518832386 0.5629683503766477 0.28148417518832386 -0.022696465215157197 0.18175005619503645;
          1.0 -2.0 1.0 -1.9445046114319595 0.9460636916528802];
elseif md == 1
    BP = [0.007820208033497191 0.015640416066994383 0.007820208033497191 -1.7428734165194086 0.7745023986807323;
          1.0 -2.0 1.0 -1.9889644585120367 0.9890306372815112];
elseif md == 2
    BP = [0.09366783470795143 0.18733566941590285 0.09366783470795143 -0.9712141483599797 0.3518159306791161;
          1.0 -2.0 1.0 -1.972280073372098 0.9726782747532423];
else
    BP = zeros(2,5);
end
for i = 1:256
    s24 = floor(double(words(i)) / 256);          % (int32_t)w >> 8 (dich so hoc)
    x = s24 / 8388608.0;
    if dec ~= 0
        for s = 1:2
            y = AA(s,1)*x + aa(s,1);
            aa(s,1) = AA(s,2)*x - AA(s,4)*y + aa(s,2);
            aa(s,2) = AA(s,3)*x - AA(s,5)*y;
            x = y;
        end
        phase = ph; ph = 1 - ph;
        if phase ~= 0, continue; end
    end
    if md ~= 0
        for s = 1:2
            y = BP(s,1)*x + bp(s,1);
            bp(s,1) = BP(s,2)*x - BP(s,4)*y + bp(s,2);
            bp(s,2) = BP(s,3)*x - BP(s,5)*y;
            x = y;
        end
        yy = x;
    else
        yy = x - dcx + 0.996 * dcy;
        dcx = x; dcy = yy;
    end
    yy = yy * gl;
    sc = yy * 32767.0;
    if sc > 32767.0
        clipc = clipc + 1; v = int16(32767);
    elseif sc < -32768.0
        clipc = clipc + 1; v = int16(-32768);
    elseif sc ~= sc
        v = int16(0);
    else
        if sc >= 0, r = fix(sc + 0.5); else, r = fix(sc - 0.5); end
        if r > 32767, clipc = clipc + 1; v = int16(32767);
        elseif r < -32768, clipc = clipc + 1; v = int16(-32768);
        else, v = int16(r); end
    end
    n = n + 1; pcm(n) = v;
end
clips = clipc;
end
