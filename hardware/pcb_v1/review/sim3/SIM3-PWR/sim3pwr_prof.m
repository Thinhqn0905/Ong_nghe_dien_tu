function ts = sim3pwr_prof(P, mode, o, Tend)
% Chuoi dong 3V3 (A) theo thoi gian cho cua so ms: 'ble_stream','ble_adv','boot','stress355'. Canh 2 us.
if nargin<3, o=struct; end
L=sim3pwr_load(P,'ble_stream',o); Ic=getf(o,'I_cpu',P.I_cpu); base=P.I_mic+P.I_cart+getf(o,'dI_extra_mA',0);
Itx=P.I_ble_tx+(Ic-P.I_idle)+base; Irx=P.I_ble_rx+(Ic-P.I_idle)+base; Ib=Ic+base;
t=0; v=Ib; e=2e-6;
add=@(t0,dur,lvl,pre) deal([t t0-e t0 t0+dur t0+dur+e],[v pre lvl lvl pre]);
seg=[]; % cap [t lvl]
push=@(t0,dur,lvl,pre) [t0 pre; t0+e lvl; t0+dur lvl; t0+dur+e pre];
S=[0 Ib];
switch mode
  case 'ble_stream'
    CI=L.CI_ms*1e-3; ev=L.evt*1e-3; k=0;
    while k*CI<Tend
      x=k*CI+0.001; npk=max(1,round(L.npk)); 
      for p=1:npk
        S=[S; push(x,P.ble_tx_ms*1e-3,Itx,Ib)]; x=x+(P.ble_tx_ms+0.15)*1e-3;
        S=[S; push(x,P.ble_rx_ms*1e-3,Irx,Ib)]; x=x+(P.ble_rx_ms+0.15)*1e-3;
      end
      k=k+1;
    end
  case 'ble_adv'
    k=0; while k*0.1<Tend, x=k*0.1+0.001; for ch=1:3, S=[S; push(x,0.376e-3,Itx,P.I_idle+base)]; x=x+0.6e-3; end, k=k+1; end
    S(1,2)=P.I_idle+base; S(2:end,2)=S(2:end,2);
  case 'boot'   % ASSUME moc thoi gian; muc dong: 128-bit dual 160 MHz Typ2 81.1 mA (Bang 6-6), dinh PHY 355 mA (Bang 6-4 can tren)
    S=[0 40+base; 0.05 81.1+base];
    for pk=[0.10 0.15 0.20 0.25], S=[S; push(pk,P.boot_pk_ms*1e-3,P.I_wifi_pk+base,81.1+base)]; end
    S=[S; 0.40 Ib];
  case 'stress355'
    for pk=0.05:0.1:Tend-0.05, S=[S; push(pk,0.005,P.I_wifi_pk+base,Ib)]; end
end
S=sortrows(S); [~,iu]=unique(S(:,1),'stable'); S=S(iu,:); S=[S; Tend S(end,2)];
ts=timeseries(S(:,2)*1e-3,S(:,1));
end
function v=getf(s,f,d), if isfield(s,f), v=s.(f); else, v=d; end, end
