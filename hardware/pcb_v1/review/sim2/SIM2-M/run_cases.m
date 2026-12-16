function run_cases(outdir, mode)
% mode: 'tran' (luoi ca startup), 'conv' (kiem hoi tu), 'ac' (linearize), 'all'
if nargin<2, mode='all'; end
addpath(fileparts(mfilename('fullpath')));
if ~exist(outdir,'dir'), mkdir(outdir); end
mdl='afe_sim2m';
setv=@(n,v) assignin('base',n,v);
setv('Gop',10^(110/20)); setv('fop',31.6); setv('Ropv',100);  % fop: xem bao cao (kiem dinh bang AC)
setv('R1v',100e3); setv('C2v',22e-6); setv('Rrefv',2.5e3); setv('Vcc',5);
build_afe(mdl); load_system(mdl);
if any(strcmp(mode,{'tran100','tran10'}))
  if strcmp(mode,'tran100'), R1s=100e3; else, R1s=10e3; end; C2s=[22e-6 17.6e-6 26.4e-6 11e-6]; Rrs=[1e3 2.5e3 10e3]; Vs=[5 4.75 5.25];
  cases=[]; for v=Vs, for r=R1s, for c=C2s, for rr=Rrs
    % luoi day du cho 5 V; 4.75/5.25 chi cho Rref 1k va 10k
    if v~=5 && rr==2.5e3, continue; end
    cases=[cases; r c rr v]; end,end,end,end
  fid=fopen(fullfile(outdir,['results_' mode '.csv']),'w');
  fprintf(fid,'R1,C2,Rref,Vcc,maxstep,runtime_s,nsteps,amp_final,amp_tclip,amp_t50,amp_t5,adc_final,adc_t50,adc_t5,adc_t500mV\n');
  for k=1:size(cases,1)
    m=run_one(mdl,cases(k,:),1e-2,30,outdir,true); print_row(fid,m); 
    fprintf('case %d/%d R1=%g C2=%g Rref=%g V=%g  t=%.1fs steps=%d  clip=%.2f t50=%.2f t5=%.2f | adc t50=%.2f t5=%.2f\n',k,size(cases,1),cases(k,:),m.rt,m.n,m.amp_tclip,m.amp_t50,m.amp_t5,m.adc_t50,m.adc_t5);
  end
  fclose(fid);
end
if any(strcmp(mode,{'conv'}))
  fid=fopen(fullfile(outdir,'results_conv.csv'),'w');
  fprintf(fid,'R1,C2,Rref,Vcc,maxstep,runtime_s,nsteps,amp_final,amp_tclip,amp_t50,amp_t5,adc_final,adc_t50,adc_t5,adc_t500mV\n');
  for cs=[100e3 22e-6 2.5e3 5; 100e3 11e-6 10e3 4.75; 10e3 22e-6 1e3 5; 10e3 26.4e-6 10e3 5.25]'
    for ms=[1e-2 2.5e-3]
      m=run_one(mdl,cs',ms,30,outdir,false); print_row(fid,m);
      fprintf('conv %s ms=%g clip=%.3f t50=%.3f t5=%.3f adc t5=%.3f\n',mat2str(cs'),ms,m.amp_tclip,m.amp_t50,m.amp_t5,m.adc_t5);
    end
  end
  fclose(fid);
end
if any(strcmp(mode,{'ac100','ac10'})), run_ac(mdl,outdir,mode); end
end

function m=run_one(mdl,c,ms,tstop,outdir,savesig)
assignin('base','R1v',c(1)); assignin('base','C2v',c(2)); assignin('base','Rrefv',c(3)); assignin('base','Vcc',c(4));
set_param(mdl,'MaxStep',num2str(ms),'StopTime',num2str(tstop));
t0=tic; o=sim(mdl); m.rt=toc(t0); m.c=c; m.ms=ms;
t=o.tout; y=o.yout; m.n=numel(t);
tg=(0:1e-3:tstop)'; yg=interp1(t,y,tg,'linear');
amp=yg(:,1); adc=yg(:,2)-yg(:,3); vcc=c(4);
m.amp_final=amp(end); m.adc_final=adc(end);
rail=amp>vcc-0.1 | amp<0.1;  % ray co tai: 0.049 V (Rout 100 ohm x 0.25 mA)
m.amp_tclip=lastt(tg,rail);
m.amp_t50=lastt(tg,abs(amp-amp(end))>50e-3); m.amp_t5=lastt(tg,abs(amp-amp(end))>5e-3);
m.adc_t50=lastt(tg,abs(adc-adc(end))>50e-3); m.adc_t5=lastt(tg,abs(adc-adc(end))>5e-3);
m.adc_t500mV=lastt(tg,abs(adc-adc(end))>500e-3);
if savesig
  tn=sprintf('tran_R1_%g_C2_%g_Rref_%g_V_%g.mat',c); sig=struct('tg',tg(1:10:end),'y',yg(1:10:end,:),'cols',{{'AMP_OUT','VINL','VREF','AFE_IN','VBIAS','VMID','AA'}}); save(fullfile(outdir,tn),'-struct','sig');
end
end
function tt=lastt(t,mask), i=find(mask,1,'last'); if isempty(i), tt=0; elseif i==numel(t), tt=NaN; else, tt=t(i+1); end, end
function print_row(fid,m)
fprintf(fid,'%g,%g,%g,%g,%g,%.1f,%d,%.6f,%.3f,%.3f,%.3f,%.6f,%.3f,%.3f,%.3f\n',m.c,m.ms,m.rt,m.n,m.amp_final,m.amp_tclip,m.amp_t50,m.amp_t5,m.adc_final,m.adc_t50,m.adc_t5,m.adc_t500mV);
end

function run_ac(mdl,outdir,mode)
% AC bang tran: tong cac tone nho (EMF mic, noi tiep Zout 180 ohm) bat dau sau khi he on dinh; fit binh phuong toi thieu.
% Khong co Simulink Control Design (linearize/linio) tren may nay.
R1=100e3; if strcmp(mode,'ac10'), R1=10e3; end
t0=30; if R1<50e3, t0=10; end
fid=fopen(fullfile(outdir,['results_' mode '.csv']),'w'); fprintf(fid,'R1,f_Hz,A_V,gain_VINLminusVREF_dB,gain_AMP_OUT_dB,gain_AFE_IN_dB\n');
assignin('base','R1v',R1); assignin('base','C2v',22e-6); assignin('base','Rrefv',2.5e3); assignin('base','Vcc',5);
sets={ [0.1 0.2 0.5 1 2 5 10 20 50 100], 1e-3, 25, 1e-3;   % f, A moi tone, cua so fit (s), MaxStep
       [1000], 5e-3, 0.2, 2e-4;
       [10000], 5e-3, 0.02, 2e-5};
for k=1:size(sets,1)
  f=sets{k,1}; A=sets{k,2}; tw=sets{k,3}; ms=sets{k,4};
  ex='0'; for fi=f, ex=sprintf('%s+sin(2*pi*%g*(u-%g))',ex,fi,t0); end
  set_param([mdl '/Cin'],'Expr',sprintf('(u>%g)*%g*(%s)',t0,A,ex));
  set_param(mdl,'MaxStep',num2str(ms),'StopTime',num2str(t0+tw));
  t_=tic; o=sim(mdl); rt=toc(t_); t=o.tout; y=o.yout; w=t>=t0+ (tw>1)*0; if tw>1, w=t>=t0+0.5; else, w=t>=t0+0.05*tw; end
  tt=t(w); B=[ones(size(tt)) tt-t0]; for fi=f, B=[B sin(2*pi*fi*(tt-t0)) cos(2*pi*fi*(tt-t0))]; end
  sig={y(w,1)-y(w,3), y(w,3), y(w,4)}; sig={y(w,2)-y(w,3), y(w,1), y(w,4)};  % ADC=VINL-VREF (cot 2,3), AMP_OUT (1), AFE_IN (4)
  amp=zeros(3,numel(f));
  for s=1:3, c=B\sig{s}; for j=1:numel(f), amp(s,j)=hypot(c(2+2*j-1),c(2+2*j))/A; end, end
  for j=1:numel(f), fprintf(fid,'%g,%g,%g,%.4f,%.4f,%.4f\n',R1,f(j),A,20*log10(amp(1,j)),20*log10(amp(2,j)),20*log10(amp(3,j))); fprintf('AC R1=%g f=%g Hz: ADC %.3f dB AMP %.3f dB AFE_IN %.3f dB (run %.0fs, %d pts)\n',R1,f(j),20*log10(amp(1,j)),20*log10(amp(2,j)),20*log10(amp(3,j)),rt,numel(t)); end
end
fclose(fid);
end
