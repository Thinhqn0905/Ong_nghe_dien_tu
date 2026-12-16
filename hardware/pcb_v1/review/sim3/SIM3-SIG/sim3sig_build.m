function sim3sig_build(outdir)
% Dung 2 mo hinh Simulink: sim3sig_fwtest (chi DSP firmware, kiem bit-exact) va sim3sig_chain (toan chuoi).
if ~isfolder(outdir), mkdir(outdir); end
for nm = {'sim3sig_chain','sim3sig_fwtest'}, if bdIsLoaded(nm{1}), bdclose(nm{1}); end, end
rmpath(outdir); delete(fullfile(outdir,'sim3sig_*.slx'));
build_fwtest(fullfile(outdir,'sim3sig_fwtest.slx'));
build_chain(fullfile(outdir,'sim3sig_chain.slx'));
addpath(outdir);
end

function setfn(blk, name, script)
rt = sfroot; ch = rt.find('-isa','Stateflow.EMChart','Path',[blk]); ch.Script = script; %#ok<NASGU>
end

function mf(m, name, script, pos)
b = [m '/' name]; add_block('simulink/User-Defined Functions/MATLAB Function', b, 'Position', pos);
rt = sfroot; ch = rt.find('-isa','Stateflow.EMChart','Path', b); ch.Script = script;
end

function build_fwtest(p)
[~, m] = fileparts(p); new_system(m); open_system(m, 'loadonly');
add_block('dspsrcs4/Signal From Workspace',[m '/W'],'X','fw_words','Ts','1/16000','nsamps','256','OutputAfterFinalValue','Setting to zero');
add_block('simulink/Signal Attributes/Data Type Conversion',[m '/cv'],'OutDataTypeStr','int32');
for c = {'mode','dec','gdb','warm'}
    add_block('simulink/Sources/Constant',[m '/' c{1}],'Value',['fw_' c{1}]);
end
mf(m,'FW',sprintf('function [pcm,n,clips] = f(w,mode,dec,gdb,warm)\n[pcm,n,clips] = sim3sig_fw_step(w,mode,dec,gdb,warm);\n'),[300 50 400 150]);
add_line(m,'W/1','cv/1'); add_line(m,'cv/1','FW/1');
add_line(m,'mode/1','FW/2'); add_line(m,'dec/1','FW/3'); add_line(m,'gdb/1','FW/4'); add_line(m,'warm/1','FW/5');
for o = {'pcm','n','clips'}
    add_block('simulink/Sinks/To Workspace',[m '/o_' o{1}],'VariableName',['fw_o_' o{1}],'SaveFormat','Array','Save2DSignal','3-D array (concatenate along third dimension)','MaxDataPoints','inf');
end
add_line(m,'FW/1','o_pcm/1'); add_line(m,'FW/2','o_n/1'); add_line(m,'FW/3','o_clips/1');
set_param(m,'Solver','FixedStepDiscrete','FixedStep','0.016','StopTime','fw_stop');
save_system(m, p); close_system(m);
end

function build_chain(p)
[~, m] = fileparts(p); new_system(m); open_system(m, 'loadonly');
src = {'xh','xa','xc','xe1','xe2','xst'};
for i = 1:numel(src)
    add_block('dspsrcs4/Signal From Workspace',[m '/S_' src{i}],'X',['sim3sig_src(''' src{i} ''',sg_c,sg_RUN)'],'Ts','1/16000','nsamps','256','OutputAfterFinalValue','Setting to zero','Position',[20 40*i 90 40*i+25]);
end
cn = {'hac','sos','sens','a_sig','a_amb','a_con','el_std','el_x','st_on','mode','dec','gdb','warm'};
for i = 1:numel(cn)
    add_block('simulink/Sources/Constant',[m '/C_' cn{i}],'Value',['sim3sig_par(''' cn{i} ''',sg_c,sg_RUN)'],'Position',[20 300+30*i 90 320+30*i]);
end
mf(m,'Front',sprintf(['function [vs,vn,vel,vst] = f(xh,xa,xc,xe1,xe2,xst,hac,sos,sens,a_sig,a_amb,a_con,el_std,el_x,st_on)\n' ...
   '[vs,vn,vel,vst] = sim3sig_front(xh,xa,xc,xe1,xe2,xst,hac,sos,sens,a_sig,a_amb,a_con,el_std,el_x,st_on);\n']),[250 40 400 300]);
order = [src, cn([1:9])];
for i = 1:numel(order)
    if i <= 6, nm = ['S_' order{i}]; else, nm = ['C_' order{i}]; end
    add_line(m,[nm '/1'],sprintf('Front/%d',i));
end
add_block('simulink/Math Operations/Add',[m '/sumN'],'Inputs','++','Position',[450 80 480 120]);
add_block('simulink/Math Operations/Add',[m '/sumT'],'Inputs','++++','Position',[450 160 480 220]);
add_line(m,'Front/2','sumN/1'); add_line(m,'Front/3','sumN/2');
add_line(m,'Front/1','sumT/1'); add_line(m,'Front/2','sumT/2'); add_line(m,'Front/3','sumT/3'); add_line(m,'Front/4','sumT/4');
tags = {'S','N','T'}; ins = {'Front/1','sumN/1','sumT/1'};
for i = 1:3
    mf(m,['DSP_' tags{i}],sprintf('function [pcm,n,clips] = f(v,mode,dec,gdb,warm)\n[pcm,n,clips] = sim3sig_adc_dsp(v,mode,dec,gdb,warm);\n'),[550 40+120*i 650 120+120*i]);
    add_line(m,ins{i},sprintf('DSP_%s/1',tags{i}));
    add_line(m,'C_mode/1',sprintf('DSP_%s/2',tags{i})); add_line(m,'C_dec/1',sprintf('DSP_%s/3',tags{i}));
    add_line(m,'C_gdb/1',sprintf('DSP_%s/4',tags{i})); add_line(m,'C_warm/1',sprintf('DSP_%s/5',tags{i}));
    for o = {'pcm','n','clips'}
        add_block('simulink/Sinks/To Workspace',[m '/o' tags{i} '_' o{1}],'VariableName',['sg_o' tags{i} '_' o{1}],'SaveFormat','Array','Save2DSignal','3-D array (concatenate along third dimension)','MaxDataPoints','inf');
    end
    add_line(m,sprintf('DSP_%s/1',tags{i}),sprintf('o%s_pcm/1',tags{i}));
    add_line(m,sprintf('DSP_%s/2',tags{i}),sprintf('o%s_n/1',tags{i}));
    add_line(m,sprintf('DSP_%s/3',tags{i}),sprintf('o%s_clips/1',tags{i}));
end
set_param(m,'Solver','FixedStepDiscrete','FixedStep','0.016','StopTime','sim3sig_par(''stop'',sg_c,sg_RUN)');
save_system(m, p); close_system(m);
end
