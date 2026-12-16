function E = sim3pwr_fsm_equiv(P, cdir, nseq, nsf)
% So sanh 1:1: C (host gcc) vs MATLAB fsm vs Stateflow chart. cdir chua drv.exe.
rng(7); vals=[3900 3999 4000 4001 4050 4099 4100 4101 4149 4150 4151 4300 NaN];
mk=@(n) gen(n,vals);
E.nseq=nseq; seqs=cell(nseq,1); for i=1:nseq, seqs{i}=mk(60+randi(200)); end
% random walk quanh nguong
for i=1:min(40,nseq), n=400; w=4300+cumsum(randn(n,1)*25); w=max(w,3800); w(rand(n,1)<0.002)=NaN; seqs{i}=round(w); end
txt=''; for i=1:nseq, s=seqs{i}; s(isnan(s))=-1; txt=[txt '-2 ' sprintf('%d ',s) newline]; end %#ok<AGROW>
fn=fullfile(tempdir,'sim3pwr_seq.txt'); fid=fopen(fn,'w'); fwrite(fid,txt); fclose(fid);
[~,out]=system(sprintf('"%s" < "%s"',fullfile(cdir,'drv.exe'),fn)); lines=splitlines(strtrim(out));
k=0; ok=true; nstep=0; nmis=0; cstat=cell(nseq,1);
for i=1:nseq
  k=k+1; assert(strcmp(strtrim(lines{k}),'R')); n=numel(seqs{i}); c=zeros(n,1);
  for j=1:n, k=k+1; c(j)=str2double(lines{k}); end
  cstat{i}=c; m=double(sim3pwr_fsm(seqs{i},P.fw)); nstep=nstep+n; nmis=nmis+sum(m~=c);
end
E.steps_C_vs_matlab=nstep; E.mismatch_C_vs_matlab=nmis;
% Stateflow: nsf chuoi
E.sf_steps=0; E.sf_mismatch=0; 
for i=1:nsf
  sf=sim3pwr_chart(seqs{i},P.fw,'sim3pwr_fsm_sf'); c=cstat{i}; E.sf_steps=E.sf_steps+numel(c); E.sf_mismatch=E.sf_mismatch+sum(sf(:)~=c(:));
end
E.cover = histcounts(vertcat(cstat{:}),-.5:1:3.5);  % so buoc o NORMAL/WARN/STOP/BYPASS
end
function s=gen(n,vals)
 s=zeros(n,1); cur=vals(randi(numel(vals))); for i=1:n, if rand<0.35, cur=vals(randi(numel(vals))); end, s(i)=cur; end
end
