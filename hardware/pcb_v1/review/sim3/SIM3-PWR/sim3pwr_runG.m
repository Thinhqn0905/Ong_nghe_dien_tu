addpath(fileparts(mfilename('fullpath'))); rd=strtrim(fileread('E:/PROJECTS/ongnghe/temp/work_sim3pwr/rundir.txt')); P=sim3pwr_params();
fid=fopen(fullfile(rd,'matlab_version.txt'),'w'); fprintf(fid,'%s\n',version); v=ver; for i=1:numel(v), fprintf(fid,'%s %s\n',v(i).Name,v(i).Version); end; fprintf(fid,'Stateflow license=%d\n',license('test','Stateflow')); fclose(fid);
sim3pwr_chart([4200 4100 4000 3999 3999 3999 4300],P.fw,'sim3pwr_fsm_sf',fullfile(rd,'sim3pwr_fsm_sf.slx'));
