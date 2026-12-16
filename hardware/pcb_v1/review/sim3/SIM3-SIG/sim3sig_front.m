function [vs, vn, vel, vst] = sim3sig_front(xh, xa, xc, xe1, xe2, xst, hac, sos, sens, a_sig, a_amb, a_con, el_std, el_x, st_on)
%#codegen
% Tien-xu-ly: p(khoang chestpiece) -> adapter FIR (B2) -> HP mic (+HP AFE analog) -> do nhay -> FS; nhieu dien tu cong sau.
persistent zs zn zhs zhn
if isempty(zs)
    zs = zeros(numel(hac)-1,1); zn = zeros(numel(hac)-1,1);
    zhs = zeros(2,size(sos,1)); zhn = zeros(2,size(sos,1));
end
ps = a_sig * xh; pn = a_amb * xa + a_con * xc;
[ys, zs] = filter(hac, 1, ps, zs); [yn, zn] = filter(hac, 1, pn, zn);
for k = 1:size(sos,1)
    [ys, zhs(:,k)] = filter(sos(k,1:3), sos(k,4:6), ys, zhs(:,k));
    [yn, zhn(:,k)] = filter(sos(k,1:3), sos(k,4:6), yn, zhn(:,k));
end
vs = ys * sens; vn = yn * sens;
vel = el_std * (xe1 + el_x * xe2);
vst = st_on * xst;
end
