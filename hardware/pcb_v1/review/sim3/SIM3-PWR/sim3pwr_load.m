function L = sim3pwr_load(P, mode, o)
% Profile dong tai tren 3V3 (A). mode: 'ble_stream','ble_adv','usb_cap','boot'. o: CI_ms, Icpu, Ibr (burst max), dI_cart(mA)
if nargin<3, o=struct; end
CI = getf(o,'CI_ms',P.CI_ms); dI = getf(o,'dI_extra_mA',0); Ic = getf(o,'I_cpu',P.I_cpu);
Itx = P.I_ble_tx + (Ic-P.I_idle); Irx = P.I_ble_rx + (Ic-P.I_idle);
base = P.I_mic + P.I_cart + dI;
L.mode = mode; L.CI_ms = CI;
switch mode
  case 'ble_stream'
    npk = P.ble_rate_Bps/P.ble_payload*CI/1000;         % goi/event
    ev = npk*P.ble_pkt_ms; txd = npk*P.ble_tx_ms; rxd = npk*P.ble_rx_ms;
    L.T = CI; L.evt = ev; L.levels = [Itx Irx Ic]+base; L.durs = [txd rxd CI-txd-rxd];
    L.npk = npk; L.Ipk = Itx+base;
    L.Iavg = (Itx*txd + Irx*rxd + Ic*(CI-txd-rxd))/CI + base;
  case 'ble_adv'
    T = P.adv_ms; e = P.adv_evt_ms; tx = P.adv_tx_ms;
    L.T=T; L.levels=[Itx Irx P.I_idle]+base; L.durs=[tx e-tx T-e]; L.Ipk=Itx+base;
    L.Iavg = (Itx*tx + Irx*(e-tx) + P.I_idle*(T-e))/T + base;
  case 'usb_cap'
    L.T=100; L.levels=[Ic Ic Ic]+base; L.durs=[0 0 100]; L.Ipk=Ic+base; L.Iavg=Ic+base;
  case 'boot'
    L.Ipk = P.I_wifi_pk+base; L.Iavg = P.I_cpu+base;
end
L.Iavg_A = L.Iavg/1000; L.Ipk_A = L.Ipk/1000;
end
function v = getf(s,f,d), if isfield(s,f), v=s.(f); else, v=d; end, end
