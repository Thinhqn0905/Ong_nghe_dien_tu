function v = sim3sig_par(name, c, R)
switch name
    case 'hac', v = readf64(fullfile(R,['hac_' c.path '.f64']));
    case 'sos'
        if strcmp(c.path,'dig'), [b,a] = butter(2, 60/8000, 'high'); v = [b a; 1 0 0 1 0 0];
        else, [b,a] = butter(2, 20/8000, 'high'); [b1,a1] = butter(1, 1.18/8000, 'high'); v = [b a; b1 0 a1 0]; end
    case 'sens', v = c.sens;  case 'a_sig', v = c.a_sig; case 'a_amb', v = c.a_amb; case 'a_con', v = c.a_con;
    case 'el_std', v = c.el_std; case 'el_x', v = c.el_x; case 'st_on', v = double(c.st_on);
    case 'mode', v = c.mode; case 'dec', v = c.dec; case 'gdb', v = c.G; case 'warm', v = c.warm;
    case 'stop', v = (round(c.dur*16000)/256 - 1)*0.016;
end
end
