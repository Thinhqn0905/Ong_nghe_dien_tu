function mdl = build_afe(mdl, opts)
% Dung model Simscape cho chuoi analog Cartridge_board PCB v1 (nguon: Cartridge_board.net).
% Tham so dung bien workspace: R1v C2v Rrefv Vcc Gop fop (xem run_cases.m).
if nargin<2, opts=struct(); end
if bitand(exist(mdl,'file'),4) && bdIsLoaded(mdl), close_system(mdl,0); end
load_system('ee_lib'); load_system('fl_lib'); load_system('nesl_utility'); load_system('simulink');
new_system(mdl); 
NL=newline;
LIB.res='ee_lib/Passive/Resistor'; LIB.cap='ee_lib/Passive/Capacitor';
LIB.pwl='ee_lib/Sources/Piecewise Linear Voltage Source';
LIB.op='ee_lib/Integrated Circuits/Band-Limited Op-Amp';
LIB.gnd='ee_lib/Connectors & References/Electrical Reference';
LIB.vs='ee_lib/Sensors & Transducers/Voltage Sensor';
LIB.cvs='fl_lib/Electrical/Electrical Sources/Controlled Voltage Source';
LIB.psl=['nesl_utility/PS-Simulink' NL 'Converter'];
LIB.slps=['nesl_utility/Simulink-PS' NL 'Converter'];
LIB.solv=['nesl_utility/Solver' NL 'Configuration'];
y=40; add=@(lib,name,val) add_block(lib,[mdl '/' name]);
add(LIB.solv,'Solver',[]); add(LIB.gnd,'GND',[]);
% passives: ten, gia tri
R={'R1','R1v';'R2','10e3';'R3','10e3';'R4','100';'R5','9e3';'R6','1e3';'Rmic','180';'Rin','60e3';'Rref','Rrefv'};
for i=1:size(R,1), h=add(LIB.res,R{i,1},[]); set_param(h,'R',R{i,2}); end
C={'C2','C2v';'C5','47e-6';'C15','100e-9';'C6','10e-9';'C7','2.2e-6';'C12','10e-6';'C13','100e-9'};
for i=1:size(C,1), h=add(LIB.cap,C{i,1},[]); set_param(h,'c',C{i,2}); end
% nguon bat (PWL): 1 ms len
pw=@(nm,v) set_param(add(LIB.pwl,nm,[]),'TIMElist','[0 1e-3 100]','VOLTlist',v);
pw('V5','[0 Vcc Vcc]'); pw('Vref','[0 Vcc/2 Vcc/2]'); pw('Vmicdc','[0 0.72 0.72]');
% nguon AC cho linearize: mic EMF noi tiep
add(LIB.cvs,'Vmicac',[]); add(LIB.slps,'S2P',[]); add('simulink/Sources/Clock','Clk',[]); add('simulink/User-Defined Functions/Fcn','Cin',[]); set_param([mdl '/Cin'],'Expr','0'); add_line(mdl,'Clk/1','Cin/1');
% op-amp
for nm={'U2A','U2B'}
  h=add(LIB.op,nm{1},[]); set_param(h,'A','Gop','Rin','1e12','Rout','Ropv','Vmin','0.025','Vmax','Vcc-0.025','V0','0.025','Vdotmax','7e6','f','fop');
end
% probes
P={'AMP_OUT','AMP_OUT'; 'VINL','VINL'; 'VREF','VREF'; 'AFE_IN','AFE_IN'; 'VBIAS','VBIAS'; 'VMID','VMID'; 'AA','AA'};
for i=1:size(P,1)
  add(LIB.vs,['VS_' P{i,1}],[]); add(LIB.psl,['PS_' P{i,1}],[]);
  add('simulink/Sinks/Out1',['O_' P{i,1}],[]); set_param([mdl '/O_' P{i,1}],'Port',num2str(i));
  add_line(mdl,['VS_' P{i,1} '/RConn1'],['PS_' P{i,1} '/LConn1']);  % V out (RConn1 = PS)
  add_line(mdl,['PS_' P{i,1} '/1'],['O_' P{i,1} '/1']);
end
% nets (chuoi: tat ca cong noi vao cung net)
N.GND   ={'GND/LConn1','Solver/RConn1','V5/RConn1','Vref/RConn1','Vmicdc/RConn1','R3/RConn1','C5/RConn1','C15/RConn1','C6/RConn1','C12/RConn1','C13/RConn1'};
N.VCC   ={'V5/LConn1','R2/LConn1'};
N.VREFS ={'Vref/LConn1','Rref/LConn1'};
N.VREF  ={'Rref/RConn1','Rin/RConn1','C12/LConn1','C13/LConn1'};
N.VMID  ={'R2/RConn1','R3/LConn1','C5/LConn1','C15/LConn1','U2B/LConn1'};
N.VBIAS ={'U2B/LConn2','U2B/RConn1','R1/LConn1','R6/RConn1'};
add_line(mdl,'Cin/1','S2P/1'); for q={'LConn1','RConn1','RConn2'}, try, add_line(mdl,'S2P/RConn1',['Vmicac/' q{1}]); cvs_sig=q{1}; break, catch, end, end
assert(exist('cvs_sig','var'),'CVS PS port not found'); fprintf('CVS PS input port = %s\n',cvs_sig);
rest=setdiff({'LConn1','RConn1','RConn2'},{cvs_sig});
N.MICDC ={'Vmicdc/LConn1',['Vmicac/' rest{1}]};
N.MICAC ={['Vmicac/' rest{2}],'Rmic/LConn1'};
N.MIC_P ={'Rmic/RConn1','C2/LConn1'};
N.AFE_IN={'C2/RConn1','R1/RConn1','U2A/LConn1'};
N.FB    ={'U2A/LConn2','R5/RConn1','R6/LConn1'};
N.AMP_OUT={'U2A/RConn1','R5/LConn1','R4/LConn1'};
N.AA    ={'R4/RConn1','C6/LConn1','C7/LConn1'};
N.VINL  ={'C7/RConn1','Rin/LConn1'};
% sensor +(RConn1) vao net, -(RConn2) GND
for i=1:size(P,1), N.(P{i,1})=[N.(P{i,1}),{['VS_' P{i,1} '/LConn1']}]; N.GND=[N.GND,{['VS_' P{i,1} '/RConn2']}]; end
% nguon AC: Cin -> S2P -> Vmicac input
fn=fieldnames(N);
for i=1:numel(fn), L=N.(fn{i}); for k=2:numel(L), add_line(mdl,L{1},L{k},'autorouting','on'); end, end
set_param(mdl,'SolverType','Variable-step','Solver','ode23t','RelTol','1e-6','AbsTol','1e-9','MaxStep','1e-2','StopTime','30', ...
  'SaveOutput','on','OutputSaveName','yout','SaveFormat','Array','SaveTime','on','ReturnWorkspaceOutputs','on');
save_system(mdl, fullfile(pwd,[mdl '.slx']));
end
