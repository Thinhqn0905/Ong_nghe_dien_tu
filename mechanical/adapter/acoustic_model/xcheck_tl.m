function xcheck_tl(in_json, out_csv)
% Đối chiếu độc lập: ống Zwikker-Kosten + ABCD + nhánh song song, viết lại trong MATLAB.
S = jsondecode(fileread(in_json));
air = S.air; f = S.tones(:)';
fid = fopen(out_csv, 'w'); fprintf(fid, 'id,arm,f,re,im\n');
for ci = 1:numel(S.cases)
    c = S.cases(ci); if iscell(S.cases), c = S.cases{ci}; end
    arms = fieldnames(c.net.arms);
    for k = 1:numel(f)
        w = 2*pi*f(k);
        YJ = 0; Ha = zeros(1, numel(arms));
        for a = 1:numel(arms)
            arm = c.net.arms.(arms{a});
            M = chainM(arm.segs, w, air);
            YL = 1i*w*arm.term_V/(air.rho*air.c^2);
            YJ = YJ + (M(2,1) + M(2,2)*YL)/(M(1,1) + M(1,2)*YL);
            Ha(a) = 1/(M(1,1) + M(1,2)*YL);
        end
        U = chainM(c.net.up, w, air);
        pJ = 1/(U(1,1) + U(1,2)*YJ);
        if c.Vcp == 0
            gin = 1;
        else
            Yup = (U(2,1) + U(2,2)*YJ)/(U(1,1) + U(1,2)*YJ);
            gin = 1/(1i*w*c.Vcp/(air.rho*air.c^2) + Yup);
        end
        for a = 1:numel(arms)
            h = gin*pJ*Ha(a);
            fprintf(fid, '%d,%s,%g,%.17g,%.17g\n', c.id, arms{a}, f(k), real(h), imag(h));
        end
    end
end
fclose(fid);
end

function M = chainM(segs, w, air)
M = eye(2);
if isstruct(segs), segs = num2cell(segs); end
for i = 1:numel(segs)
    s = segs{i};
    switch s.kind
        case 'tube'
            if s.P > 0, a = 2*s.A/s.P; else, a = sqrt(s.A/pi); end
            kv = sqrt(-1i*w*air.rho/air.eta)*a; kt = sqrt(-1i*w*air.rho*air.Pr/air.eta)*a;
            Fv = 2*besselj(1,kv)/(kv*besselj(0,kv)); Ft = 2*besselj(1,kt)/(kt*besselj(0,kt));
            Z = 1i*w*air.rho/(1 - Fv)/s.A; Y = 1i*w*s.A/(air.rho*air.c^2)*(1 + (air.gamma - 1)*Ft);
            G = sqrt(Z*Y); Zc = sqrt(Z/Y);
            T = [cosh(G*s.L), Zc*sinh(G*s.L); sinh(G*s.L)/Zc, cosh(G*s.L)];
        case 'mass'
            T = [1, 1i*w*air.rho*s.dl/s.A; 0, 1];
        case 'cavity'
            T = [1, 0; 1i*w*s.V/(air.rho*air.c^2), 1];
        case 'leak'
            a = s.d/2; A = pi*a^2; L = 1e-3;
            kv = sqrt(-1i*w*air.rho/air.eta)*a; kt = sqrt(-1i*w*air.rho*air.Pr/air.eta)*a;
            Fv = 2*besselj(1,kv)/(kv*besselj(0,kv)); Ft = 2*besselj(1,kt)/(kt*besselj(0,kt));
            Z = 1i*w*air.rho/(1 - Fv)/A; Y = 1i*w*A/(air.rho*air.c^2)*(1 + (air.gamma - 1)*Ft);
            G = sqrt(Z*Y); Zc = sqrt(Z/Y);
            T = [1, 0; cosh(G*L)/(Zc*sinh(G*L)), 1];
    end
    M = M*T;
end
end
