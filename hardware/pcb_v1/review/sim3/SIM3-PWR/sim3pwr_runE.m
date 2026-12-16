% Run E: doi chieu giai tich vs Simscape (bo 60 s dau: qua do khoi dong tu cap/LP bang 0).
addpath(fileparts(mfilename('fullpath')));
rd=strtrim(fileread('E:/PROJECTS/ongnghe/temp/work_sim3pwr/rundir.txt')); P=sim3pwr_params(); A=load(fullfile(rd,'runA.mat')); C=load(fullfile(rd,'runC.mat'));
nom=struct('Rscale',1,'T',25,'CI_ms',P.CI_ms,'I_cpu',P.I_cpu,'I_mic',P.I_mic,'Rdo',P.Rdo_typ,'Vreg',P.Vreg,'r14',P.R14,'r15',P.R15,'adc_off_mV',0,'seed',1);
cs={'stream25','ble_stream',25;'stream40','ble_stream',40;'stream0','ble_stream',0;'adv25','ble_adv',25;'usbcap25','usb_cap',25}; X=struct();
for k=1:size(cs,1)
  S=A.S.(cs{k,1}); c=nom; c.T=cs{k,3}; tS=S.Vbat.Time; vS=S.Vbat.Data; ok=tS>=120;
  Vf=@(t) interp1(tS(ok),vS(ok),min(max(t,tS(find(ok,1))),tS(end)),'linear');
  X.(cs{k,1}).sim=sim3pwr_eval(P,cs{k,2},c,Vf); X.(cs{k,1}).ana=sim3pwr_eval(P,cs{k,2},c);
  tt=(120:60:tS(end))'; M=X.(cs{k,1}).ana; dv=Vf(tt)-interp1(M.t,M.Vdc,tt,'linear','extrap'); X.(cs{k,1}).dV_max_mV=max(abs(dv))*1e3; X.(cs{k,1}).dV_med_mV=median(abs(dv))*1e3;
  X.(cs{k,1}).Ibat_mean=mean(S.Ibat(2:end)); X.(cs{k,1}).t_end_sim_h=tS(end)/3600; X.(cs{k,1}).t_V33lt29_ana_h=interp1(M.t(M.Vdc>0)',M.t(M.Vdc>0)',0)/3600;
  fprintf('%s: dVmax=%.1f mV dVmed=%.1f mV | stop sim=%.3f ana=%.3f h | warn sim=%.3f ana=%.3f | Ibat mean=%.4f A | tend sim=%.2f h\n',cs{k,1},X.(cs{k,1}).dV_max_mV,X.(cs{k,1}).dV_med_mV,X.(cs{k,1}).sim.t_stop_h,M.t_stop_h,X.(cs{k,1}).sim.t_warn_h,M.t_warn_h,X.(cs{k,1}).Ibat_mean,X.(cs{k,1}).t_end_sim_h);
  X.(cs{k,1}).sim=rmfield(X.(cs{k,1}).sim,{'mv'}); 
end
save(fullfile(rd,'runE.mat'),'X','-v7.3'); disp('runE saved');
