function s = sim3sig_ble(nT, CI, ppe, Q, phi, per, warm, rs)
% Mo hinh hang doi BLE notify theo capture_ble_app.c + ble_stetho.c.
%  nT   : so mau PCM16 moi khoi DMA 256 (16 ms) do DSP tra ve (0 trong warmup); CI [s]; ppe: goi/su kien ket noi
%  Q    : so goi toi da cho trong hang (mbuf/ACL buffer; ble_gatts_notify_custom loi => drops++ va mau mat)
%  phi  : pha su kien ket noi [s]; per: ti le loi goi lop lien ket (goi nam lai hang, mat 1 khe)
% Chia manh: toi da floor((MTU-3-8)/2)=118 mau/goi (MTU 247). 1 goi Status JSON/giay cung dung hang va khe.
MTU = 247; maxs = floor((MTU-3-8)/2); air = 2.468e-3;      % air: 1 goi 251 B + ACK tren PHY 1M (tinh tu cau truc goi)
K = numel(nT); ta = []; sz = []; isau = [];
for k = 1:K
    if nT(k) > 0
        m = ceil(nT(k)/maxs); rem = nT(k);
        for i = 1:m, c = min(maxs, rem); rem = rem - c; ta(end+1) = k*0.016; sz(end+1) = c; isau(end+1) = 1; end %#ok<AGROW>
    end
end
Tend = K*0.016;
for t = 1:floor(Tend), ta(end+1) = t; sz(end+1) = 0; isau(end+1) = 0; end %#ok<AGROW>
[ta, ix] = sort(ta); sz = sz(ix); isau = isau(ix);
qt = zeros(1,0); qs = zeros(1,0); qa = zeros(1,0); p = 1; na = numel(ta);
drops = 0; lost = 0; sent = 0; lat = zeros(1,0); maxq = 0; npk = sum(isau); tot = sum(sz);
te = phi;
while te < Tend + 5
    while p <= na && ta(p) <= te
        if numel(qt) >= Q
            if isau(p), drops = drops+1; lost = lost+sz(p); end
        else, qt(end+1) = ta(p); qs(end+1) = sz(p); qa(end+1) = isau(p); end %#ok<AGROW>
        p = p+1; maxq = max(maxq, numel(qt));
    end
    for i = 1:ppe
        if isempty(qt), break; end
        if rand(rs) < per, continue; end
        if qa(1), lat(end+1) = te + (i-1)*air - qt(1); sent = sent+1; end %#ok<AGROW>
        qt(1) = []; qs(1) = []; qa(1) = [];
    end
    te = te + CI;
end
s = struct('npk',npk,'drops',drops,'loss_frac',lost/max(tot,1),'lat_med_ms',1e3*median(lat),'lat_p95_ms',1e3*prctile(lat,95), ...
    'lat_max_ms',1e3*max([lat 0]),'maxq',maxq,'kbps',tot*2*8/Tend/1e3 + 0, 'ok',drops==0);
end
