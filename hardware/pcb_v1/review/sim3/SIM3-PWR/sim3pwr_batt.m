function B = sim3pwr_batt(P, Rscale, T_C, Iavg_A)
% Bang cho khoi Battery (Table-Based) 3 cell noi tiep + dung luong Q(I,T) den 0.8 V/cell.
% SOC=1-DoD. OCV(DoD)=CCV100(DoD)+0.1*Ri(DoD,21C). Ri(DoD,T)=Ri0*Rscale*mult(DoD)*f(T).
soc = [0 .02 .05 .1 .15 .2 .3 .4 .5 .6 .7 .8 .9 .95 1];
dod = 1 - soc; Tvec = [273.15 294.15 313.15];
tt = dod*24.5; ccv = interp1(P.ccv_t,P.ccv_v,min(tt,24.5));
mult = interp1(P.ri_dod,P.ri_mult,dod,'linear','extrap');
ri21 = P.Ri0_cell*Rscale*mult;
ocv = ccv + 0.1*ri21;                         % V/cell
Tc = Tvec-273.15; fT = interp1(P.ri_T,P.ri_Tf,Tc);
B.soc = soc; B.Tvec = Tvec;
B.V0_mat = P.ncell*repmat(ocv(:),1,3);
B.R0_mat = P.ncell*ri21(:)*fT(:)';
% dung luong (Ah) tai dong Iavg va nhiet T
Q21 = interp1(log(P.Q_I),P.Q_mAh,log(min(max(Iavg_A*1e3,25),500)));
w = min(max(log(Iavg_A*1e3/25)/log(10),0),1);  % noi suy log giua 25 mA va 250 mA
fcap = interp1(P.capT_C,(1-w)*P.capT_25 + w*P.capT_250,min(max(T_C,0),40));
B.AH = Q21*fcap/1000; B.Q21 = Q21; B.fcap = fcap;
B.Tmodel = T_C+273.15;
end
