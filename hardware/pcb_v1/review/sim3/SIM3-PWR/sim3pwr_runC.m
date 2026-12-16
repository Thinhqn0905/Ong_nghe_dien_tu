% Run C: Monte Carlo (parfor, 4 worker) + doi chieu Simscape + do nhay nguong STOP + hinh.
addpath(fileparts(mfilename('fullpath')));
rd=strtrim(fileread('E:/PROJECTS/ongnghe/temp/work_sim3pwr/rundir.txt')); P=sim3pwr_params(); tm=struct();
A=load(fullfile(rd,'runA.mat')); 
if isempty(gcp('nocreate')), parpool('Processes',4); end
N=400; rng(2026);
mkc=@(i) struct('Rscale',0.75+0.75*rand,'T',40*rand,'CI_ms',7.5+42.5*rand,'I_cpu',P.I_cpu_lo+(P.I_cpu-P.I_cpu_lo)*rand,'I_mic',0.3+0.7*rand, ...
   'Rdo',P.Rdo_typ+(P.Rdo_max-P.Rdo_typ)*rand,'Vreg',P.Vreg*(1+P.Vtol*(2*rand-1)),'r14',P.R14*(1+P.Rtol*(2*rand-1)),'r15',P.R15*(1+P.Rtol*(2*rand-1)), ...
   'adc_off_mV',P.adc_err_mV*(2*rand-1),'seed',i);
modes={'ble_stream','ble_adv','usb_cap'}; MC=struct();
for m=1:numel(modes)
  cs=arrayfun(mkc,1:N); out=cell(N,1); t0=tic;
  parfor i=1:N
    try, M=sim3pwr_eval(P,modes{m},cs(i)); M=rmfield(M,{'fw_t','mv','st','t','Vdc','V33pk','soc'}); out{i}=M; catch ex, out{i}=struct('FAIL',ex.message); end
  end
  tm.(['mc_' modes{m}])=toc(t0);
  ok=cellfun(@(x) ~isfield(x,'FAIL'),out); fprintf('%s: %d/%d ok, %.1fs\n',modes{m},sum(ok),N,tm.(['mc_' modes{m}]));
  MC.(modes{m}).c=cs(ok); MC.(modes{m}).M=[out{ok}]; MC.(modes{m}).nfail=sum(~ok);
end
% ---- nominal: giai tich vs Simscape (doi chieu) + do nhay
nom=struct('Rscale',1,'T',25,'CI_ms',P.CI_ms,'I_cpu',P.I_cpu,'I_mic',P.I_mic,'Rdo',P.Rdo_typ,'Vreg',P.Vreg,'r14',P.R14,'r15',P.R15,'adc_off_mV',0,'seed',1);
NOM=struct(); cs={'stream25','ble_stream',25;'stream40','ble_stream',40;'stream0','ble_stream',0;'adv25','ble_adv',25;'usbcap25','usb_cap',25};
for k=1:size(cs,1)
  c=nom; c.T=cs{k,3}; c.Rdo=P.Rdo_max; M=sim3pwr_eval(P,cs{k,2},c); NOM.(cs{k,1}).ana_max=M; c.Rdo=P.Rdo_typ; NOM.(cs{k,1}).ana_typ=sim3pwr_eval(P,cs{k,2},c);
  S=A.S.(cs{k,1});
  if isfield(S,'Vbat')
    Vf=@(t) interp1(S.Vbat.Time,S.Vbat.Data,min(t,S.Vbat.Time(end)),'linear'); NOM.(cs{k,1}).sim=sim3pwr_eval(P,cs{k,2},c,Vf);
    tt=(0:60:S.Vbat.Time(end))'; NOM.(cs{k,1}).dV_max_mV=max(abs(Vf(tt)-interp1(NOM.(cs{k,1}).ana_typ.t,NOM.(cs{k,1}).ana_typ.Vdc,tt,'linear','extrap')))*1e3;
  end
end
% do nhay: nguong STOP, CI, I_cpu 240 MHz, +10 mA cartridge, T
SEN=struct(); base=nom; base.Rdo=P.Rdo_max; 
sen={'stop3800',struct('stop',3800,'warn',3900);'stop3900',struct('stop',3900,'warn',4000);'stop4000',struct('stop',4000,'warn',4100);'stop4200',struct('stop',4200,'warn',4300); ...
     'ci75',struct('CI_ms',7.5);'ci50',struct('CI_ms',50);'cpu240',struct('I_cpu',P.I_cpu240);'cart10',struct('dI',10)};
for k=1:size(sen,1)
  Pk=P; c=base; f=sen{k,2}; 
  if isfield(f,'stop'), Pk.fw.stop=f.stop; Pk.fw.warn=f.warn; end
  if isfield(f,'CI_ms'), c.CI_ms=f.CI_ms; end, if isfield(f,'I_cpu'), c.I_cpu=f.I_cpu; end, if isfield(f,'dI'), Pk.I_cart=f.dI; end
  M=sim3pwr_eval(Pk,'ble_stream',c); M=rmfield(M,{'fw_t','mv','st','Vdc','V33pk','soc'}); SEN.(sen{k,1})=M;
end
% STOP theo nguong x ca 3 che do x T (do nhay vung)
THR=struct();
for thr=[3800 3900 4000 4100 4200]
  for T=[0 25 40]
    Pk=P; Pk.fw.stop=thr; Pk.fw.warn=thr+100; c=base; c.T=T; M=sim3pwr_eval(Pk,'ble_stream',c);
    THR.(sprintf('s%d_T%d',thr,T))=struct('stop',thr,'T',T,'t_stop_h',M.t_stop_h,'t_bo_h',M.t_bo_h,'margin_h',M.margin_h,'mAh',M.mAh_used,'soc_stop',M.soc_stop);
  end
end
save(fullfile(rd,'runC.mat'),'MC','NOM','SEN','THR','tm','-v7.3'); disp('runC saved');
