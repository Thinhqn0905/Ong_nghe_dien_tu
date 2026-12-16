addpath(pwd); R1v=100e3;C2v=22e-6;Rrefv=2.5e3;Vcc=5;Gop=10^(110/20);fop=31.6;Ropv=100;
assignin('base','R1v',R1v);assignin('base','C2v',C2v);assignin('base','Rrefv',Rrefv);assignin('base','Vcc',Vcc);assignin('base','Gop',Gop);assignin('base','fop',fop);assignin('base','Ropv',Ropv);
build_afe('afe_sim2m');
set_param('afe_sim2m','StopTime','30');
tic; o=sim('afe_sim2m'); toc
t=o.tout; y=o.yout; disp(size(y)); for k=1:7, fprintf('col%d: t=0.5 %.4f  t=3 %.4f\n',k,interp1(t,y(:,k),0.5),y(end,k)); end
fprintf('nsteps=%d\n',numel(t)); for tt=[0.001 0.01 1 2 4 6 8 10 14 20 30], fprintf('t=%g: %s\n',tt,mat2str(interp1(t,y,tt),5)); end
