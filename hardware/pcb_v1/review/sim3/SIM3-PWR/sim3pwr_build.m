function name = sim3pwr_build(name, o)
% Dung mo hinh Simscape: pin 3xAA -> R_hold -> Q1 -> J1 -> VBAT -> AP2112 (behavioral) -> 3V3 + tai (dong 3V3), nhiet Tj (Simscape thermal).
% o: .P .B(sim3pwr_batt) .soc0 .Iconst_A | .prof(timeseries A) .Tamb_C .thJA .Rdo .Vreg .j1('bat'|'usb'|'both') .usbV .rev .stopsim .Tstop
%    .sw=[bat q1 vs] co dao chan (3 so 0/1) xac dinh bang smoke test.
P=o.P; B=o.B; sw=getf(o,'sw',[0 0 0]);
if bdIsLoaded(name), close_system(name,0); end
new_system(name); load_system({'ee_lib','fl_lib','nesl_utility','simulink'});
ad=@(src,nm) add_block(src,[name '/' nm]);
ph=@(nm) get_param([name '/' nm],'PortHandles');
Lc=@(nm,k) getc(ph(nm).LConn,k); Rc=@(nm,k) getc(ph(nm).RConn,k);
ln=@(a,b) tryln(name,a,b);
ELEC='fl_lib/Electrical/'; 
ad('nesl_utility/Solver Configuration','SC'); set_param([name '/SC'],'UseLocalSolver','off');
ad([ELEC 'Electrical Elements/Electrical Reference'],'GND1'); ad('nesl_utility/Solver Configuration','SC2'); set_param([name '/SC2'],'UseLocalSolver','off');
ln(Rc('SC',1),Lc('GND1',1));
nousb=~strcmp(getf(o,'j1','bat'),'usb');
if nousb
% pin
ad('ee_lib/Sources/Battery (Table-Based)','BAT'); bp=[name '/BAT'];
set_param(bp,'SOC_vec',mat2str(B.soc),'T_vec',mat2str(B.Tvec),'V0_mat',mat2str(B.V0_mat,8),'R0_mat',mat2str(B.R0_mat,8), ...
  'R0_dis_mat',mat2str(B.R0_mat,8),'R0_ch_mat',mat2str(B.R0_mat,8),'AH',num2str(B.AH,8), ...
  'temperature',num2str(B.Tmodel),'stateOfCharge_specify','on','stateOfCharge_priority','High','stateOfCharge',num2str(o.soc0));
ad('ee_lib/Passive/Resistor','RHOLD'); set_param([name '/RHOLD'],'R',num2str(P.R_hold));
ad('ee_lib/Semiconductors & Converters/P-Channel MOSFET','Q1');
set_param([name '/Q1'],'Rds',num2str(P.Q1_Rds),'Id',num2str(P.Q1_Id),'Vgs',num2str(P.Q1_Vgs),'Vth',num2str(P.Q1_Vth));
ad('ee_lib/Passive/Resistor','R1G'); set_param([name '/R1G'],'R','10e3');
end
ad('ee_lib/Passive/Resistor','RJ1'); set_param([name '/RJ1'],'R',num2str(P.R_J1));
ad('ee_lib/Passive/Capacitor','C1'); set_param([name '/C1'],'c',num2str(P.C1));
if nousb
bpos=1+sw(1); bneg=3-bpos; if getf(o,'rev',false), [bpos,bneg]=deal(bneg,bpos); end
bt=@(k) (k==1)*Lc('BAT',1) + (k==2)*Rc('BAT',1);
ln(bt(bpos),Lc('RHOLD',1)); ln(bt(bneg),Lc('GND1',1));
dpin=1+sw(2); spin=3-dpin;   % Q1 R1/R2: D (phia pin) / S (phia tai)
ln(Rc('RHOLD',1),Rc('Q1',dpin)); ln(Rc('Q1',spin),Lc('RJ1',1));
ln(Lc('Q1',1),Lc('R1G',1)); ln(Rc('R1G',1),Lc('GND1',1));
else
 ad('ee_lib/Passive/Resistor','RFL'); set_param([name '/RFL'],'R','1e9'); ln(Lc('RJ1',1),Lc('RFL',1)); ln(Rc('RFL',1),Lc('GND1',1));
end
% VBAT node = RJ1.R
ln(Rc('RJ1',1),Lc('C1',1)); ln(Rc('C1',1),Lc('GND1',1));
% USB
j1=getf(o,'j1','bat');
if any(strcmp(j1,{'usb','both'}))
  ad([ELEC 'Electrical Sources/DC Voltage Source'],'USB'); set_param([name '/USB'],'v0',num2str(o.usbV));
  ad('ee_lib/Passive/Resistor','RUSB'); set_param([name '/RUSB'],'R',num2str(P.usbR));
  ln(Lc('USB',1),Lc('RUSB',1)); ln(Rc('USB',1),Lc('GND1',1)); ln(Rc('RUSB',1),Rc('RJ1',1));
end
% cam bien ap
vs=@(nm) deal(0); 
ad([ELEC 'Electrical Sensors/Voltage Sensor'],'VSin'); ad('nesl_utility/PS-Simulink Converter','P2S_vin');
ad([ELEC 'Electrical Sensors/Voltage Sensor'],'VSout'); ad('nesl_utility/PS-Simulink Converter','P2S_vout');
[sin_ps,sin_e]=findps(name,'VSin','P2S_vin'); [sout_ps,sout_e]=findps(name,'VSout','P2S_vout');
ln(sin_ps,Lc('P2S_vin',1)); ln(sout_ps,Lc('P2S_vout',1));
if sw(3), sin_e=sin_e([2 1]); sout_e=sout_e([2 1]); end
ln(sin_e(1),Rc('RJ1',1)); ln(sin_e(2),Lc('GND1',1));
% LDO
ad([ELEC 'Electrical Sources/Controlled Voltage Source'],'LDO'); ad('nesl_utility/Simulink-PS Converter','S2P_v');
ad('ee_lib/Passive/Resistor','RS'); set_param([name '/RS'],'R',num2str(P.Rs_ldo));
ad('ee_lib/Passive/Capacitor','C5'); set_param([name '/C5'],'c',num2str(P.C5));
ad('ee_lib/Passive/Capacitor','C4'); set_param([name '/C4'],'c',num2str(P.C4));
ad([ELEC 'Electrical Sources/Controlled Current Source'],'ILOAD'); ad('nesl_utility/Simulink-PS Converter','S2P_il');
ad([ELEC 'Electrical Sources/Controlled Current Source'],'IIN'); ad('nesl_utility/Simulink-PS Converter','S2P_ii');
[a,ldo_e]=findps(name,'LDO','in'); ln(Rc('S2P_v',1),a); [a,il_e]=findps(name,'ILOAD','in'); ln(Rc('S2P_il',1),a); [a,ii_e]=findps(name,'IIN','in'); ln(Rc('S2P_ii',1),a);
ln(ldo_e(1),Lc('RS',1)); ln(ldo_e(2),Lc('GND1',1));   % +  /  -
% 3V3 node = RS.R
ln(Rc('RS',1),Lc('C5',1)); ln(Rc('C5',1),Lc('GND1',1));
ln(Rc('RS',1),Lc('C4',1)); ln(Rc('C4',1),Lc('GND1',1));
ln(il_e(2),Rc('RS',1)); ln(il_e(1),Lc('GND1',1));
ln(sout_e(1),Rc('RS',1)); ln(sout_e(2),Lc('GND1',1));
ln(ii_e(2),Rc('RJ1',1)); ln(ii_e(1),Lc('GND1',1));
% Simulink: tinh LDO
if isfield(o,'prof')
  ad('simulink/Sources/From Workspace','Iload'); set_param([name '/Iload'],'VariableName','sim3pwr_profin','Interpolate','on','OutputAfterFinalValue','Holding final value');
else
  ad('simulink/Sources/Constant','Iload'); set_param([name '/Iload'],'Value',num2str(o.Iconst_A));
end
ad('simulink/Sources/Constant','Vreg'); set_param([name '/Vreg'],'Value',num2str(o.Vreg));
ad('simulink/Sources/Constant','Rdo'); set_param([name '/Rdo'],'Value',num2str(o.Rdo));
ad('simulink/Math Operations/Product','MulR'); ad('simulink/Math Operations/Sum','SubD'); set_param([name '/SubD'],'Inputs','+-');
ad('simulink/Math Operations/MinMax','Mn'); set_param([name '/Mn'],'Function','min','Inputs','2');
ad('simulink/Continuous/Transfer Fcn','LP'); set_param([name '/LP'],'Numerator','1','Denominator',sprintf('[%g 1]',P.tau_ldo));
ad('simulink/Math Operations/Bias','Biasq'); set_param([name '/Biasq'],'Bias',num2str(P.Iq));
ad('simulink/Discontinuities/Saturation','SatV'); set_param([name '/SatV'],'UpperLimit','10','LowerLimit','0');
sg=@(a,b) add_line(name,a,b,'autorouting','on');
sg('Iload/1','MulR/1'); sg('Rdo/1','MulR/2'); sg('P2S_vin/1','SubD/1'); sg('MulR/1','SubD/2'); sg('Vreg/1','Mn/1'); sg('SubD/1','Mn/2');
sg('Mn/1','SatV/1'); sg('SatV/1','LP/1'); sg('LP/1','S2P_v/1'); sg('Iload/1','S2P_il/1'); sg('Iload/1','Biasq/1'); sg('Biasq/1','S2P_ii/1');
% cong suat + nhiet
ad('simulink/Math Operations/Sum','Dv'); set_param([name '/Dv'],'Inputs','+-'); sg('P2S_vin/1','Dv/1'); sg('P2S_vout/1','Dv/2');
ad('simulink/Math Operations/Product','P1'); sg('Dv/1','P1/1'); sg('Iload/1','P1/2');
ad('simulink/Math Operations/Gain','Pq'); set_param([name '/Pq'],'Gain',num2str(P.Iq)); sg('P2S_vin/1','Pq/1');
ad('simulink/Math Operations/Sum','Pt'); set_param([name '/Pt'],'Inputs','++'); sg('P1/1','Pt/1'); sg('Pq/1','Pt/2');
ad('simulink/Discontinuities/Saturation','SatP'); set_param([name '/SatP'],'LowerLimit','0','UpperLimit','100'); sg('Pt/1','SatP/1');
ad('nesl_utility/Simulink-PS Converter','S2P_q'); sg('SatP/1','S2P_q/1');
ad('fl_lib/Thermal/Thermal Sources/Controlled Heat Flow Rate Source','QH');
ad('fl_lib/Thermal/Thermal Elements/Thermal Mass','CJ'); set_param([name '/CJ'],'mass',num2str(P.Cth/900),'sp_heat','900','T_specify','on','T_priority','High','T',sprintf('%g',o.Tamb_C+273.15));
ad('ee_lib/Passive/Thermal/Thermal Resistor','RTH'); set_param([name '/RTH'],'R',num2str(o.thJA));
ad('fl_lib/Thermal/Thermal Sources/Temperature Source','TAMB'); set_param([name '/TAMB'],'temperature',sprintf('%g+273.15',o.Tamb_C));
[a,qh_e]=findps(name,'QH','in'); ln(Rc('S2P_q',1),a); ln(qh_e(2),Lc('TAMB',1)); ln(qh_e(1),Lc('CJ',1)); ln(Lc('CJ',1),Lc('RTH',1)); ln(Rc('RTH',1),Lc('TAMB',1)); ln(Rc('SC2',1),Lc('TAMB',1));
% log
for t={'Vbat','V33','Pldo','Iload'}, ad('simulink/Sinks/To Workspace',['W_' t{1}]); set_param([name '/W_' t{1}],'VariableName',['sim3pwr_' t{1}],'SaveFormat','Timeseries'); end
sg('P2S_vin/1','W_Vbat/1'); sg('P2S_vout/1','W_V33/1'); sg('SatP/1','W_Pldo/1'); sg('Iload/1','W_Iload/1');
if getf(o,'stopsim',false)
  ad('simulink/Logic and Bit Operations/Compare To Constant','CmpV'); set_param([name '/CmpV'],'relop','<','const','2.9');
  ad('simulink/Sources/Clock','CLK'); ad('simulink/Logic and Bit Operations/Compare To Constant','CmpT'); set_param([name '/CmpT'],'relop','>','const','5');
  ad('simulink/Logic and Bit Operations/Logical Operator','AND'); set_param([name '/AND'],'Operator','AND');
  ad('simulink/Sinks/Stop Simulation','STP'); sg('P2S_vout/1','CmpV/1'); sg('CLK/1','CmpT/1'); sg('CmpV/1','AND/1'); sg('CmpT/1','AND/2'); sg('AND/1','STP/1');
end
set_param(name,'StopTime',num2str(o.Tstop),'SolverType','Variable-step','Solver','ode23t','RelTol','1e-4','AbsTol','1e-7','MaxStep',num2str(getf(o,'MaxStep',inf)),'SimscapeLogType','all','SaveTime','off');
end
function v=getf(s,f,d), if isfield(s,f), v=s.(f); else, v=d; end, end
function h=getc(arr,k), h=arr(k); end

function tryln(name,a,b)
try, add_line(name,a,b);
catch e, error('ln FAIL %s(%d%s) -> %s(%d%s): %s', get_param(get_param(a,'Parent'),'Name'), get_param(a,'PortNumber'), get_param(a,'PortType'), get_param(get_param(b,'Parent'),'Name'), get_param(b,'PortNumber'), get_param(b,'PortType'), e.message); end
end

function [ps,el]=findps(name,blk,conv)
% tim cong PS (tin hieu) cua khoi 3 cong bang cach thu noi voi bo chuyen; conv='in' (Simulink-PS) hoac ten khoi P2S
ph=get_param([name '/' blk],'PortHandles'); all=[ph.LConn(:); ph.RConn(:)]; ps=[]; el=[];
if strcmp(conv,'in'), tmp=add_block('nesl_utility/Simulink-PS Converter',[name '/TMPC']); th=get_param(tmp,'PortHandles'); tp=th.RConn(1);
else, tp=get_param([name '/' conv],'PortHandles').LConn(1); tmp=''; end
for k=1:numel(all)
  ok=true; try, h=add_line(name,all(k),tp); delete_line(h); catch, ok=false; end
  if ok && isempty(ps), ps=all(k); else, el(end+1)=all(k); end %#ok<AGROW>
end
if ~isempty(tmp), delete_block(tmp); end
end
