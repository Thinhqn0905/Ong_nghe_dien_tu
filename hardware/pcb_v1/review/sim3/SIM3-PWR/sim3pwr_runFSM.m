addpath(fileparts(mfilename('fullpath')));
rd=strtrim(fileread('E:/PROJECTS/ongnghe/temp/work_sim3pwr/rundir.txt')); P=sim3pwr_params();
t0=tic; E=sim3pwr_fsm_equiv(P,'E:/PROJECTS/ongnghe/temp/work_sim3pwr/cshim',300,12); E.wall_s=toc(t0); disp(E);
save(fullfile(rd,'runFSM.mat'),'E');
