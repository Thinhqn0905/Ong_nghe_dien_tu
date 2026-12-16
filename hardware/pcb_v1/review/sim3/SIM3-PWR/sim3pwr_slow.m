function R = sim3pwr_slow(P, mode, T_C, o)
% Chay Simscape (mo hinh trung binh dong) cho 1 ca. o: Rscale, thJA, soc0, Tstop, j1, usbV, rev, Iconst_A (ghi de), Tamb_C, name, rundir
if nargin<4, o=struct; end
f=@(n,d) fieldgetter(o,n,d);
L = sim3pwr_load(P,mode,o); Iavg = f('Iconst_A',L.Iavg_A);
B = sim3pwr_batt(P,f('Rscale',1),T_C,Iavg);
oo = struct('P',P,'B',B,'soc0',f('soc0',1),'Iconst_A',Iavg,'Tamb_C',f('Tamb_C',T_C),'thJA',f('thJA',P.thJA),'Rdo',f('Rdo',P.Rdo_typ),'Vreg',P.Vreg, ...
   'j1',f('j1','bat'),'usbV',f('usbV',P.usbV),'rev',f('rev',false),'stopsim',f('stopsim',true), ...
   'Tstop',f('Tstop',1.3*B.AH*3600/Iavg),'sw',f('sw',[0 0 0]));
if isfield(o,'prof'), oo.prof=o.prof; assignin('base','sim3pwr_profin',o.prof); end
oo.MaxStep=f('MaxStep',inf);
name = f('name','sim3pwr_mdl');
sim3pwr_build(name,oo);
tic; so = sim(name); R.wall_s = toc;
R.Vbat=so.sim3pwr_Vbat; R.V33=so.sim3pwr_V33; R.P=so.sim3pwr_Pldo;
sl=so.simlog;
R.Tj_t=sl.CJ.T.series.time; R.Tj=sl.CJ.T.series.values('K')-273.15;
if ~strcmp(f('j1','bat'),'usb')
 R.soc_t=sl.BAT.stateOfCharge.series.time; R.soc=sl.BAT.stateOfCharge.series.values;
 R.Ibat=sl.BAT.i.series.values('A'); R.Ibat_t=sl.BAT.i.series.time; R.Vcell=sl.BAT.v.series.values('V');
else, R.soc_t=0; R.soc=nan; R.Ibat=nan; R.Ibat_t=0; R.Vcell=nan; end
R.B=B; R.L=L; R.Iavg_A=Iavg;
if isfield(o,'rundir') && ~isempty(o.rundir), save_system(name,fullfile(o.rundir,[name '.slx'])); end
close_system(name,0);
end
function v=fieldgetter(o,n,d), if isfield(o,n), v=o.(n); else, v=d; end, end
