function T = sim3sig_ble_table(RUN)
% Bang thong luong/mat goi BLE theo CI x goi/su kien x toc do lay mau (nT ly tuong, khong DSP).
rs = RandStream('mt19937ar','Seed',20261216); CIs = [7.5 15 30 50]/1e3; PPE = 2:6; Qs = [6 12 24]; rows = {};
for dec = [0 1]
  nT = 256/(1+dec)*ones(1,1500); nT(1:16) = 0;
  for Q = Qs, for CI = CIs, for ppe = PPE
    ok = 0; dr = 0; lat = []; lf = 0; mq = 0;
    for r = 1:50
        s = sim3sig_ble(nT, CI, ppe, Q, rand(rs)*CI, 0, 16, rs);
        ok = ok + s.ok; dr = dr + s.drops; lat(end+1) = s.lat_p95_ms; lf = lf + s.loss_frac; mq = max(mq, s.maxq); %#ok<AGROW>
    end
    rows(end+1,:) = {16/(1+dec), Q, CI*1e3, ppe, ok/50, lf/50, mean(lat), mq, ppe/CI*236/1e3*8}; %#ok<AGROW>
  end, end, end
end
T = cell2table(rows,'VariableNames',{'fs_kHz','Q','CI_ms','ppe','P_noloss','loss_frac','lat_p95_ms','maxq','cap_kbps_payload'});
writetable(T, fullfile(RUN,'ble_table.csv'));
end
