rd=strtrim(fileread('E:/PROJECTS/ongnghe/temp/work_sim3pwr/rundir.txt')); C=load(fullfile(rd,'runC.mat')); A=load(fullfile(rd,'runA.mat')); B=load(fullfile(rd,'runB.mat')); B2=load(fullfile(rd,'runB2.mat'));
pc=@(x,p) prctile(x(~isnan(x)),p); mm={'ble_stream','ble_adv','usb_cap'};
for k=1:3
  m=C.MC.(mm{k}).M; c=C.MC.(mm{k}).c; ts=[m.t_stop_h]; tw=[m.t_warn_h]; tb=[m.t_bo_h]; mg=[m.margin_h]; cap=[m.mAh_used]./([m.AH]*1000); T=[c.T]; 
  r_=corrcoef(ts(:),T(:)); cc=r_(1,2); tdr=[m.t_dropout_pk_h]; vs=[m.Vdc_stop];
  fprintf('%s: t_stop med %.2f p5 %.2f p25 %.2f p75 %.2f p95 %.2f | warn n=%d med %.2f p5 %.2f | warn->stop med %.2f h | bo med %.2f p5 %.2f min %.2f | margin min %.2f p5 %.2f | dropPk med %.2f p5 %.2f | cap%%used med %.1f p5 %.1f p95 %.1f | Vdc@stop med %.3f p5 %.3f p95 %.3f | corr(t_stop,T)=%.2f | nSTOPnan=%d\n', mm{k},median(ts),pc(ts,5),pc(ts,25),pc(ts,75),pc(ts,95),sum(~isnan(tw)),median(tw,'omitnan'),pc(tw,5),median(ts-tw,'omitnan'),median(tb),pc(tb,5),min(tb),min(mg),pc(mg,5),median(tdr),pc(tdr,5),100*median(cap),100*pc(cap,5),100*pc(cap,95),median(vs),pc(vs,5),pc(vs,95),cc,sum(isnan(ts)));
  % tach 0-15,15-30,30-40 C
  for r=[0 15;15 30;30 40], i=T>=r(1)&T<r(2); fprintf('   T %d-%d C: n=%d t_stop med %.2f p5 %.2f\n',r(1),r(2),sum(i),median(ts(i)),pc(ts(i),5)); end
end
tm=struct(); fn=fieldnames(A.tm); for i=1:numel(fn), fprintf('wallA %s %.1f\n',fn{i},A.tm.(fn{i})); end
fn=fieldnames(C.tm); for i=1:numel(fn), fprintf('wallC %s %.1f\n',fn{i},C.tm.(fn{i})); end
