% Run B: (1) cua so ms dinh dong/brownout (2) nhiet LDO che do USB-khong-pin (3) kich ban nguoi dung (2 jumper, pin nguoc).
addpath(fileparts(mfilename('fullpath')));
rd=strtrim(fileread('E:/PROJECTS/ongnghe/temp/work_sim3pwr/rundir.txt')); P=sim3pwr_params(); tm=struct();
% ---- (1) cua so ms: ten, mode profile, DoD, CI, Rdo, Tstop
F={ 'f_dod00','ble_stream',0.00,30,P.Rdo_max; 'f_dod10','ble_stream',0.10,30,P.Rdo_max; 'f_dod15','ble_stream',0.15,30,P.Rdo_max; ...
    'f_dod20','ble_stream',0.20,30,P.Rdo_max; 'f_dod40','ble_stream',0.40,30,P.Rdo_max; 'f_dod80','ble_stream',0.80,30,P.Rdo_max; ...
    'f_dod90','ble_stream',0.90,30,P.Rdo_max; 'f_dod95','ble_stream',0.95,30,P.Rdo_max; ...
    'f_ci75_d15','ble_stream',0.15,7.5,P.Rdo_max; 'f_ci50_d15','ble_stream',0.15,50,P.Rdo_max; 'f_typ_d15','ble_stream',0.15,30,P.Rdo_typ; ...
    'f_adv_d15','ble_adv',0.15,30,P.Rdo_max; 'f_boot_d15','boot',0.15,30,P.Rdo_max; 'f_str355_d15','stress355',0.15,30,P.Rdo_max; 'f_str355_d80','stress355',0.80,30,P.Rdo_max};
FS=struct();
for k=1:size(F,1)
  nm=F{k,1}; md=F{k,2}; Tend=0.5; if strcmp(md,'boot'), Tend=0.6; end
  o=struct('CI_ms',F{k,4}); ts=sim3pwr_prof(P,md,o,Tend);
  oo=struct('soc0',1-F{k,3},'Rdo',F{k,5},'prof',ts,'MaxStep',2e-5,'Tstop',Tend,'stopsim',false,'name','sim3pwr_fast','rundir','');
  lm='ble_stream'; oo.CI_ms=F{k,4};
  try
    t0=tic; R=sim3pwr_slow(P,lm,25,oo); tm.(nm)=toc(t0);
    i=R.V33.Time>0.005; v33=R.V33.Data(i); vb=R.Vbat.Data(i);
    R.v33min=min(v33); R.vbmin=min(vb); R.itmax=max(ts.Data)*1e3; R.tjmax=max(R.Tj);
    dn=max(1,floor(numel(R.V33.Time)/4000)); R.dec_t=R.V33.Time(1:dn:end); R.dec_v33=R.V33.Data(1:dn:end); R.dec_vb=R.Vbat.Data(1:dn:end);
    R.dec_i=interp1(ts.Time,ts.Data,R.dec_t,'previous')*1e3;
    R=rmfield(R,{'V33','Vbat','P','Tj_t','soc_t','soc','Ibat','Ibat_t','Vcell','Tj'}); FS.(nm)=R;
    fprintf('%s: V33min=%.3f Vbatmin=%.3f Ipk=%.0f mA wall=%.1fs\n',nm,R.v33min,R.vbmin,R.itmax,tm.(nm));
  catch e, FS.(nm)=struct('FAIL',getReport(e,'basic')); fprintf('%s FAIL %s\n',nm,e.message); end
end
% ---- (2) nhiet USB khong pin (const)
Th={ 'u65_25',0.0648,5.0,25,184; 'u65_40',0.0648,5.0,40,184; 'u109_25',0.109,5.0,25,184; 'u109_40',0.109,5.0,40,184; 'u109_525_40',0.109,5.25,40,184; ...
     'u355_525_25',0.355,5.25,25,184; 'u355_525_40',0.355,5.25,40,184; 'u355_525_40_120',0.355,5.25,40,120 };
TH=struct();
for k=1:size(Th,1)
  nm=Th{k,1}; oo=struct('Iconst_A',Th{k,2},'usbV',Th{k,3},'Tamb_C',Th{k,4},'thJA',Th{k,5},'j1','usb','Tstop',60,'stopsim',false,'name','sim3pwr_thm','rundir',rd);
  try
    t0=tic; R=sim3pwr_slow(P,'usb_cap',Th{k,4},oo); tm.(nm)=toc(t0);
    R.Tj_end=R.Tj(end); R.v33_end=R.V33.Data(end); R.vin_end=R.Vbat.Data(end); R.P_end=R.P.Data(end);
    R=rmfield(R,{'V33','Vbat','P','Tj_t','soc_t','soc','Ibat','Ibat_t','Vcell','Tj'}); TH.(nm)=R;
    fprintf('%s: Vin=%.3f V33=%.3f P=%.3f W Tj=%.1f C\n',nm,R.vin_end,R.v33_end,R.P_end,R.Tj_end);
  catch e, TH.(nm)=struct('FAIL',getReport(e,'basic')); fprintf('%s FAIL %s\n',nm,e.message); end
end
% ---- (3) kich ban nguoi dung
U=struct(); 
Uc={ 'both_s100',1.00,5.0,false,'both'; 'both_s80',0.80,5.0,false,'both'; 'both_s50',0.50,5.0,false,'both'; 'both_s30',0.30,5.0,false,'both'; 'both_s15',0.15,5.0,false,'both'; ...
     'both_s100_525',1.00,5.25,false,'both'; 'both_s15_475',0.15,4.75,false,'both'; 'rev_bat',1.0,5.0,true,'bat'; 'rev_both',1.0,5.0,true,'both' };
for k=1:size(Uc,1)
  nm=Uc{k,1}; oo=struct('soc0',Uc{k,2},'usbV',Uc{k,3},'rev',Uc{k,4},'j1',Uc{k,5},'Tstop',5,'stopsim',false,'name','sim3pwr_usr','rundir','');
  try
    t0=tic; R=sim3pwr_slow(P,'ble_stream',25,oo); tm.(nm)=toc(t0);
    R.ibat_end=R.Ibat(end); R.vbat_end=R.Vbat.Data(end); R.v33_end=R.V33.Data(end); R.vcell_end=R.Vcell(end); R.soc_end=R.soc(end); R.soc_start=R.soc(1);
    R=rmfield(R,{'V33','Vbat','P','Tj_t','soc_t','soc','Ibat','Ibat_t','Vcell','Tj'}); U.(nm)=R;
    fprintf('%s: Ibat=%.4f A (+=xa) Vbat=%.3f V33=%.3f Vpack=%.3f\n',nm,R.ibat_end,R.vbat_end,R.v33_end,R.vcell_end);
  catch e, U.(nm)=struct('FAIL',getReport(e,'basic')); fprintf('%s FAIL %s\n',nm,e.message); end
end
save(fullfile(rd,'runB.mat'),'FS','TH','U','tm','-v7.3'); disp('runB saved');
