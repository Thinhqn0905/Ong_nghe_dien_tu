function M = sim3pwr_eval(P, mode, c, Vdc_fun)
% Danh gia giai phap xa pin + firmware (trung binh dong + burst giai tich) cho 1 mau tham so c.
% c: Rscale, T, CI_ms, I_cpu, I_mic, Rdo, Vreg, r14, r15, adc_off_mV, seed. Vdc_fun (tuy chon): @(t_s) Vbat_dc tu Simscape.
rng(c.seed);
o=struct('CI_ms',c.CI_ms,'I_cpu',c.I_cpu); P.I_mic=c.I_mic;
L=sim3pwr_load(P,mode,o); Iavg=L.Iavg_A; B=sim3pwr_batt(P,c.Rscale,c.T,Iavg);
Rfix=P.R_hold+P.Q1_Rds+P.R_J1;
Fv=griddedInterpolant({B.soc,B.Tvec},B.V0_mat,'linear','nearest'); Fr=griddedInterpolant({B.soc,B.Tvec},B.R0_mat,'linear','nearest');
Q=B.AH*3600;                                     % As
tend=1.1*Q/Iavg; dt=1.0; t=(0:dt:tend)';
soc=max(1-Iavg*t/Q,0);
Rp=Fr(soc,B.Tmodel*ones(size(soc)))+Rfix;
if nargin>3 && ~isempty(Vdc_fun), Vdc=Vdc_fun(t); else, Vdc=Fv(soc,B.Tmodel*ones(size(soc)))-Iavg*Rp; end
Ipk=L.Ipk_A; Vin_pk=Vdc-(Ipk-Iavg)*Rp;
Vreg=c.Vreg; V33pk=min(Vreg-P.Rs_ldo*Ipk, Vin_pk-c.Rdo*Ipk-P.Rs_ldo*Ipk);
V33avg=min(Vreg, Vdc-c.Rdo*Iavg);
iBO=find(V33pk<P.Vbo,1); if isempty(iBO), t_bo=inf; else, t_bo=t(iBO); end
iDr=find(Vin_pk-c.Rdo*Ipk<Vreg,1); if isempty(iDr), t_dr=inf; else, t_dr=t(iDr); end   % mat on dinh o dinh dong
iDa=find(Vdc-c.Rdo*Iavg<Vreg,1);  if isempty(iDa), t_da=inf; else, t_da=t(iDa); end
% --- firmware: doc moi 0.1 s tu cua so V<4.45 V (truoc do NORMAL chac chan: V-0.25 V sag > 4150)
i0=find(Vdc<4.45,1); if isempty(i0), i0=1; end
tf=(t(i0):P.fw.period:tend)'; nf=numel(tf);
Vd=interp1(t,Vdc,tf,'linear','extrap'); socf=interp1(t,soc,tf); Rpf=interp1(t,Rp,tf);
% trang thai dong tai thoi diem doc (pha ngau nhien)
ph=rand(nf,1)*L.T; Iinst=phase_current(P,L,ph);
Vs=Vd-(Iinst*1e-3-Iavg).*Rpf;           % ap tai VBAT luc lay mau
ratio=c.r15/(c.r14+c.r15); noise=randn(nf,1)*P.adc_noise_mV;
mv=round(((Vs*1000*ratio + c.adc_off_mV + noise)*(P.R14+P.R15)/P.R15));  % firmware gia dinh ti le danh dinh 160k/51k
st=sim3pwr_fsm(double(mv),P.fw);
iw=find(st==1,1); is=find(st==2,1);
M.t_warn_h = nan; M.t_stop_h = nan; M.soc_stop = nan; M.V33pk_stop = nan; M.mAh_used = nan;
if ~isempty(iw), M.t_warn_h=(tf(iw))/3600; end
if ~isempty(is)
  ts=tf(is); M.t_stop_h=ts/3600; M.soc_stop=interp1(t,soc,ts); M.V33pk_stop=interp1(t,V33pk,ts);
  M.Vdc_stop=interp1(t,Vdc,ts); M.mAh_used=Iavg*ts/3.6; M.stop_true_mV_dc=interp1(t,Vdc,ts)*1000;
end
M.t_bo_h=t_bo/3600; M.t_dropout_pk_h=t_dr/3600; M.t_dropout_avg_h=t_da/3600; M.t_end_h=tend/3600;
M.bo_before_stop = isfinite(t_bo) && (isempty(is) || t_bo<=tf(is));
M.margin_h = M.t_bo_h - M.t_stop_h;
M.V33pk_min = min(V33pk); M.Iavg_mA=Iavg*1e3; M.Ipk_mA=Ipk*1e3; M.AH=B.AH; M.Q21=B.Q21;
% sau STOP: tai chuyen sang quang ba (ASSUME) -> thoi gian con lai den brownout
if ~isempty(is)
  L2=sim3pwr_load(P,'ble_adv',o); I2=L2.Iavg_A; Ip2=L2.Ipk_A; soc_s=M.soc_stop; ts=tf(is);
  t2=(0:1:3*3600*10)'; s2=max(soc_s-I2*t2/Q,0); Rp2=Fr(s2,B.Tmodel*ones(size(s2)))+Rfix;
  Vd2=Fv(s2,B.Tmodel*ones(size(s2)))-I2*Rp2; Vp2=Vd2-(Ip2-I2)*Rp2;
  V332=min(Vreg-P.Rs_ldo*Ip2, Vp2-c.Rdo*Ip2-P.Rs_ldo*Ip2); k=find(V332<P.Vbo,1);
  if isempty(k), M.post_stop_h=inf; else, M.post_stop_h=t2(k)/3600; end
else, M.post_stop_h=nan; end
M.fw_t=tf; M.mv=mv; M.st=st; M.t=t; M.Vdc=Vdc; M.V33pk=V33pk; M.soc=soc;
end
function I=phase_current(P,L,ph)
% dong tuc thoi (mA) tai pha ph (ms) trong chu ky
lv=L.levels;
switch L.mode
 case 'ble_stream'
   I=lv(3)*ones(size(ph)); inev=ph<L.evt; y=mod(ph,P.ble_pkt_ms);
   tx=inev & y<P.ble_tx_ms; rx=inev & y>=P.ble_tx_ms+0.15 & y<P.ble_tx_ms+0.15+P.ble_rx_ms;
   I(tx)=lv(1); I(rx)=lv(2);
 case 'ble_adv'
   e=cumsum([0 L.durs]); I=lv(3)*ones(size(ph)); I(ph<e(2))=lv(1); I(ph>=e(2)&ph<e(3))=lv(2);
 otherwise, I=lv(3)*ones(size(ph));
end
end
