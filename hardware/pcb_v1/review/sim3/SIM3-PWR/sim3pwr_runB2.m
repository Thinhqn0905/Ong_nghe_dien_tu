% Run B2 (chay lai nhiet USB sau khi sua ghi log): (1) cua so ms dinh dong/brownout (2) nhiet LDO che do USB-khong-pin (3) kich ban nguoi dung (2 jumper, pin nguoc).
addpath(fileparts(mfilename('fullpath')));
rd=strtrim(fileread('E:/PROJECTS/ongnghe/temp/work_sim3pwr/rundir.txt')); P=sim3pwr_params(); tm=struct();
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
B=load(fullfile(rd,'runB.mat')); TH0=B.TH; save(fullfile(rd,'runB2.mat'),'TH','tm','-v7.3'); disp('runB2 saved');
