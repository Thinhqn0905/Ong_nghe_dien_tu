% Run D: hinh PNG + bang tom tat (khong chay Simscape).
addpath(fileparts(mfilename('fullpath')));
rd=strtrim(fileread('E:/PROJECTS/ongnghe/temp/work_sim3pwr/rundir.txt')); P=sim3pwr_params();
A=load(fullfile(rd,'runA.mat')); E_=load(fullfile(rd,'runE.mat')); B=load(fullfile(rd,'runB.mat')); C=load(fullfile(rd,'runC.mat')); B2=load(fullfile(rd,'runB2.mat')); B.TH=B2.TH;
for k_=fieldnames(E_.X)', C.NOM.(k_{1}).sim=E_.X.(k_{1}).sim; C.NOM.(k_{1}).dV_max_mV=E_.X.(k_{1}).dV_max_mV; end
pd=fullfile(rd,'png'); if ~exist(pd,'dir'), mkdir(pd); end
set(0,'DefaultFigureVisible','off'); lw=1.3;
% 1: xa pin stream25
S=A.S.stream25; N=C.NOM.stream25; M=N.ana_max;
f=figure('Position',[50 50 1000 700]);
subplot(2,1,1); plot(S.Vbat.Time/3600,S.Vbat.Data,'b','LineWidth',lw); hold on; plot(M.t/3600,M.V33pk+0,'r','LineWidth',lw);
yline(4.0,'k--','STOP 4.0 V'); yline(4.1,'k:','WARN 4.1 V'); yline(P.Vbo,'m--','brownout 2.98 V'); 
xline(M.t_warn_h,'g'); xline(M.t_stop_h,'k','LineWidth',2); xline(M.t_bo_h,'m');
legend('VBAT TB (Simscape)','3V3 dinh dong (Rdo max)','Location','southwest'); ylabel('V'); xlabel('gio'); grid on; title('BLE stream 25 C, pin moi -> 2.9 V (nominal)');
subplot(2,1,2); plot(S.Tj_t/3600,S.Tj,'LineWidth',lw); hold on; plot(A.S.stream40.Tj_t/3600,A.S.stream40.Tj,'LineWidth',lw); yline(150,'r--','Tj max 150 C'); ylabel('Tj LDO (C)'); xlabel('gio'); grid on; legend('Ta 25 C','Ta 40 C'); 
print(f,fullfile(pd,'fig1_discharge_stream.png'),'-dpng','-r110'); close(f);
% 2: so sanh 3 che do
f=figure('Position',[50 50 1000 500]); cn={'stream25','adv25','usbcap25'}; ln={'BLE stream','BLE adv (cho)','USB capture tren pin'};
for k=1:3, s=A.S.(cn{k}); plot(s.Vbat.Time/3600,s.Vbat.Data,'LineWidth',lw); hold on; end
yline(4.0,'k--'); yline(4.1,'k:'); yline(3.5,'r:','3V3 mat on dinh ~3.5 V'); legend(ln,'Location','northeast'); xlabel('gio'); ylabel('VBAT (V)'); grid on; title('VBAT trung binh theo che do (Simscape)');
print(f,fullfile(pd,'fig2_modes.png'),'-dpng','-r110'); close(f);
% 3: FSM zoom quanh STOP
f=figure('Position',[50 50 1000 500]); i=find(M.st==2,1); w=max(1,i-1800):min(numel(M.st),i+100);
yyaxis left; plot(M.fw_t(w)/3600,M.mv(w),'.','MarkerSize',3); yline(4000,'k--'); yline(4100,'k:'); ylabel('mV doc (ADC+chia ap)'); yyaxis right; stairs(M.fw_t(w)/3600,M.st(w),'r','LineWidth',lw); ylabel('0 NORMAL 1 WARN 2 STOP'); ylim([-.2 2.2]); xlabel('gio'); grid on; title('Firmware doc VBAT quanh STOP (stream, 25 C, danh dinh)');
print(f,fullfile(pd,'fig3_fsm_zoom.png'),'-dpng','-r110'); close(f);
% 4: Monte Carlo
f=figure('Position',[50 50 1100 700]); mm={'ble_stream','ble_adv','usb_cap'}; tt={'BLE stream','BLE adv','USB capture/pin'};
for k=1:3, m=C.MC.(mm{k}).M; subplot(2,3,k); histogram([m.t_stop_h],25); xlabel('thoi gian den STOP (gio)'); title(tt{k}); grid on; 
  subplot(2,3,3+k); histogram([m.margin_h],25); xlabel('t_{brownout}-t_{STOP} (gio)'); grid on; end
print(f,fullfile(pd,'fig4_montecarlo.png'),'-dpng','-r110'); close(f);
% 5: cua so ms
f=figure('Position',[50 50 1000 700]); ks={'f_dod15','f_boot_d15'}; 
for k=1:2, r=B.FS.(ks{k}); subplot(2,2,2*k-1); plot(r.dec_t,r.dec_v33,'LineWidth',lw); hold on; plot(r.dec_t,r.dec_vb,'LineWidth',lw); yline(P.Vbo,'m--'); legend('3V3','VBAT'); ylabel('V'); xlabel('s'); grid on; title(strrep(ks{k},'_','\_')); subplot(2,2,2*k); plot(r.dec_t,r.dec_i,'LineWidth',lw); ylabel('mA'); xlabel('s'); grid on; end
print(f,fullfile(pd,'fig5_fast_window.png'),'-dpng','-r110'); close(f);
% 6: do nhay nguong STOP
f=figure('Position',[50 50 800 450]); fn=fieldnames(C.THR); T=[0 25 40]; thr=[3800 3900 4000 4100 4200]; Z=zeros(numel(thr),3);
for a=1:numel(thr), for b=1:3, Z(a,b)=C.THR.(sprintf('s%d_T%d',thr(a),T(b))).t_stop_h; end, end
bar(thr,Z); legend('0 C','25 C','40 C'); xlabel('STOP mV'); ylabel('gio den STOP (stream)'); grid on; print(f,fullfile(pd,'fig6_stop_threshold.png'),'-dpng','-r110'); close(f);
% --- tom tat
fp=fopen(fullfile(rd,'summary.txt'),'w'); pr=@(varargin) fprintf(fp,varargin{:});
for k=1:size(cn,1), pr('%s: Simscape tend=%.2fh Vend=%.3f wall=%.1fs Tjmax=%.1f\n',cn{k},A.S.(cn{k}).Vbat.Time(end)/3600,A.S.(cn{k}).Vbat.Data(end),A.S.(cn{k}).wall_s,max(A.S.(cn{k}).Tj)); end
fn=fieldnames(C.NOM); for k=1:numel(fn), n=C.NOM.(fn{k}); 
  for v={'ana_typ','ana_max','sim'}, if isfield(n,v{1}), m=n.(v{1}); pr('NOM %s %s: Iavg=%.1f Ipk=%.1f AH=%.3f warn=%.3fh stop=%.3fh bo=%.3fh dropPk=%.3fh dropAvg=%.3fh end=%.2fh socStop=%.3f mAh=%.0f V33pkStop=%.3f VdcStop=%.3f margin=%.2fh postStop=%.2fh\n',fn{k},v{1},m.Iavg_mA,m.Ipk_mA,m.AH,m.t_warn_h,m.t_stop_h,m.t_bo_h,m.t_dropout_pk_h,m.t_dropout_avg_h,m.t_end_h,m.soc_stop,m.mAh_used,m.V33pk_stop,m.Vdc_stop,m.margin_h,m.post_stop_h); end, end
  if isfield(n,'dV_max_mV'), pr('   max|dV| analytic-vs-Simscape = %.1f mV\n',n.dV_max_mV); end
end
for k=1:3, m=C.MC.(mm{k}).M; c=C.MC.(mm{k}).c; ts=[m.t_stop_h]; mg=[m.margin_h]; 
  pr('MC %s: n=%d fail=%d t_stop median=%.2f p5=%.2f p95=%.2f min=%.2f max=%.2f | warn med=%.2f | mAh med=%.0f | margin med=%.2f p5=%.2f | P(bo<stop)=%.4f (%d) | bo_h med=%.2f | V33pk@stop min=%.3f p5=%.3f | post-stop med=%.2f p5=%.2f\n',mm{k},numel(m),C.MC.(mm{k}).nfail,median(ts),prctile(ts,5),prctile(ts,95),min(ts),max(ts),median([m.t_warn_h]),median([m.mAh_used]),median(mg),prctile(mg,5),mean([m.bo_before_stop]),sum([m.bo_before_stop]),median([m.t_bo_h]),min([m.V33pk_stop]),prctile([m.V33pk_stop],5),median([m.post_stop_h]),prctile([m.post_stop_h],5)); end
fn=fieldnames(C.SEN); for k=1:numel(fn), m=C.SEN.(fn{k}); pr('SEN %s: stop=%.3fh bo=%.3fh margin=%.2fh Iavg=%.1f Ipk=%.1f mAh=%.0f\n',fn{k},m.t_stop_h,m.t_bo_h,m.margin_h,m.Iavg_mA,m.Ipk_mA,m.mAh_used); end
fn=fieldnames(C.THR); for k=1:numel(fn), m=C.THR.(fn{k}); pr('THR %s: stop=%.3fh bo=%.2fh margin=%.2fh mAh=%.0f soc=%.3f\n',fn{k},m.t_stop_h,m.t_bo_h,m.margin_h,m.mAh,m.soc_stop); end
fn=fieldnames(B.FS); for k=1:numel(fn), r=B.FS.(fn{k}); if isfield(r,'FAIL'), pr('FS %s FAIL\n',fn{k}); else, pr('FS %s: V33min=%.3f Vbatmin=%.3f Ipk=%.0f Tj=%.1f wall=%.1f\n',fn{k},r.v33min,r.vbmin,r.itmax,r.tjmax,r.wall_s); end, end
fn=fieldnames(B.TH); for k=1:numel(fn), r=B.TH.(fn{k}); if isfield(r,'FAIL'), pr('TH %s FAIL\n',fn{k}); else, pr('TH %s: Vin=%.3f V33=%.3f P=%.3f W Tj=%.1f wall=%.1f\n',fn{k},r.vin_end,r.v33_end,r.P_end,r.Tj_end,r.wall_s); end, end
fn=fieldnames(B.U); for k=1:numel(fn), r=B.U.(fn{k}); if isfield(r,'FAIL'), pr('U %s FAIL %s\n',fn{k},r.FAIL(1:min(end,200))); else, pr('U %s: Ibat=%.4f A Vbat=%.3f V33=%.3f Vpack=%.3f soc %.3f->%.3f\n',fn{k},r.ibat_end,r.vbat_end,r.v33_end,r.vcell_end,r.soc_start,r.soc_end); end, end
fclose(fp); disp(fileread(fullfile(rd,'summary.txt')));
