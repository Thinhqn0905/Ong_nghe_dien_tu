% Run A: (1) FSM tuong duong C/MATLAB/Stateflow (2) xa pin Simscape trung binh dong cac che do (3) nhiet LDO.
addpath(fileparts(mfilename('fullpath')));
rd=strtrim(fileread('E:/PROJECTS/ongnghe/temp/work_sim3pwr/rundir.txt')); P=sim3pwr_params(); tm=struct();
t0=tic; try, E=sim3pwr_fsm_equiv(P,'E:/PROJECTS/ongnghe/temp/work_sim3pwr/cshim',300,12); disp(E); catch ex, E=struct('FAIL',getReport(ex,'basic')); disp(E.FAIL); end, tm.fsm=toc(t0);
S=struct();
cases={'stream25','ble_stream',25,struct();'stream40','ble_stream',40,struct();'stream0','ble_stream',0,struct(); ...
       'adv25','ble_adv',25,struct();'usbcap25','usb_cap',25,struct()};
for k=1:size(cases,1)
  nm=cases{k,1}; o=cases{k,4}; o.name='sim3pwr_mdl'; o.rundir=rd; 
  try
    t0=tic; R=sim3pwr_slow(P,cases{k,2},cases{k,3},o); tm.(nm)=toc(t0); S.(nm)=R;
    fprintf('%s: wall %.1fs, tend=%.2f h, Vbat end %.3f, max Tj %.1f\n',nm,tm.(nm),R.Vbat.Time(end)/3600,R.Vbat.Data(end),max(R.Tj));
  catch e, S.(nm)=struct('FAIL',getReport(e,'basic')); fprintf('%s FAIL: %s\n',nm,e.message); end
end
save(fullfile(rd,'runA.mat'),'E','S','tm','-v7.3'); disp('runA saved');
