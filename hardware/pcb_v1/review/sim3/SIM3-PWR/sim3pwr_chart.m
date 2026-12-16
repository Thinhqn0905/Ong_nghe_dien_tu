function st = sim3pwr_chart(mv, fw, mdl, savepath)
% Stateflow chart tuong duong battery_state.c. Dau vao: mv (NaN=invalid) moi 100 ms. Tra ve status 0..3 theo buoc.
% Chart: 4 state (NORMAL/WARN/STOP/BYPASS), junction + condition action de giu dung thu tu cua C (dem truoc, xet sau).
if nargin<3, mdl='sim3pwr_fsm_sf'; end
if bdIsLoaded(mdl), close_system(mdl,0); end
new_system(mdl); open_system(mdl); set_param(mdl,'Solver','FixedStepDiscrete','FixedStep','0.1');
add_block('sflib/Chart',[mdl '/FSM']); rt=sfroot; ch=rt.find('-isa','Stateflow.Chart','Path',[mdl '/FSM']);
ch.ActionLanguage='MATLAB';
D=@(n,scope,type) Stateflow.Data(ch); 
d=Stateflow.Data(ch); d.Name='mv'; d.Scope='Input'; d.DataType='double';
d=Stateflow.Data(ch); d.Name='status'; d.Scope='Output'; d.DataType='double';
for nm={'stop_mv','warn_mv','hyst','deb'}, d=Stateflow.Data(ch); d.Name=nm{1}; d.Scope='Parameter'; end
for nm={'sr','tr'}, d=Stateflow.Data(ch); d.Name=nm{1}; d.Scope='Local'; d.DataType='double'; d.Props.InitialValue='0'; end
mk=@(nm,pos,ent) mkstate(ch,nm,pos,ent);
sN=mk('NORMAL',[200 200 120 60],'status=0;'); sW=mk('WARN',[500 200 120 60],'status=1;');
sS=mk('STOP',[350 450 120 60],'status=2;'); sB=mk('BYPASS',[650 450 120 60],'status=3;');
J=@(p) mkjunc(ch,p);
j0=J([400 60]); jNa=J([150 330]); jNb=J([150 400]); jWa=J([560 330]); jWb=J([560 400]);
T=@(src,dst,lab,ord) mktrans(ch,src,dst,lab,ord);
% mac dinh (battery_start)
td=Stateflow.Transition(ch); td.Destination=j0; td.SourceOClock=0; td.DestinationOClock=0; td.LabelString=''; td.ExecutionOrder=1;
T(j0,sS,'[(mv<0) || mv<stop_mv]',1); T(j0,sW,'[mv<=warn_mv]',2); T(j0,sN,'[true]',3);
% NORMAL: invalid -> STOP ; dem stop ; xet stop ; dem chuyen ; xet chuyen
T(sN,sS,'[(mv<0)]',1);
T(sN,jNa,'[true]{sr=(mv<stop_mv)*(sr+1);}',2);
T(jNa,sS,'[sr>=deb]',1);
T(jNa,jNb,'[true]{tr=(mv<=warn_mv)*(tr+1);}',2);
T(jNb,sW,'[tr>=deb]{tr=0;}',1); T(jNb,sN,'[true]',2);
% WARN
T(sW,sS,'[(mv<0)]',1);
T(sW,jWa,'[true]{sr=(mv<stop_mv)*(sr+1);}',2);
T(jWa,sS,'[sr>=deb]',1);
T(jWa,jWb,'[true]{tr=(mv>=warn_mv+hyst)*(tr+1);}',2);
T(jWb,sN,'[tr>=deb]{tr=0;}',1); T(jWb,sW,'[true]',2);
% Simulink I/O
add_block('simulink/Sources/From Workspace',[mdl '/In'],'VariableName','sim3pwr_mvts','Interpolate','off','OutputAfterFinalValue','Holding final value','SampleTime','0.1');
add_block('simulink/Sinks/To Workspace',[mdl '/Out'],'VariableName','sim3pwr_st','SaveFormat','Array','SampleTime','0.1');
add_line(mdl,'In/1','FSM/1'); add_line(mdl,'FSM/1','Out/1');
set_param(mdl,'StopTime',num2str(0.1*(numel(mv)-1)));
mv(isnan(mv))=-1; assignin('base','sim3pwr_mvts',timeseries(mv(:),0.1*(0:numel(mv)-1)'));
% tham so chart: dat bang bien workspace
assignin('base','stop_mv',fw.stop); assignin('base','warn_mv',fw.warn); assignin('base','hyst',fw.hyst); assignin('base','deb',fw.deb);
o=sim(mdl); st=o.get('sim3pwr_st'); st=st(:);
if nargin>3, save_system(mdl,savepath); end
close_system(mdl,0);
end
function s=mkstate(ch,nm,pos,ent)
 s=Stateflow.State(ch); s.Name=nm; s.Position=pos; s.LabelString=[nm sprintf('\nentry: %s',ent)];
end
function j=mkjunc(ch,p), j=Stateflow.Junction(ch); j.Position.Center=p; j.Position.Radius=6; end
function mktrans(ch,src,dst,lab,ord)
 t=Stateflow.Transition(ch); t.Source=src; t.Destination=dst; t.LabelString=lab; t.ExecutionOrder=ord;
end
