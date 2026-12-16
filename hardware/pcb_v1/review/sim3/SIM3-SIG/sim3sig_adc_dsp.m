function [pcm, n, clips] = sim3sig_adc_dsp(v, mode, dec, gdb, warm)
%#codegen
% ADC 24-bit (lam tron, bao hoa) -> tu I2S 32-bit (<<8) -> dsp_sos.c
code = round(min(max(v, -1), 1 - 2^-23) * 2^23);
words = int32(code) * int32(256);
[pcm, n, clips] = sim3sig_fw_step(words, mode, dec, gdb, warm);
end
