function st = sim3pwr_fsm(mv, fw)
% Dich 1:1 battery_state.c. mv(1)=boot (battery_start), mv(2:end)=battery_update. NaN = BATTERY_INVALID_MV.
% status: 0 NORMAL 1 WARN 2 STOP 3 BYPASS
n=numel(mv); st=zeros(n,1,'uint8'); sr=0; tr=0;
m=mv(1);
if isnan(m) || m<fw.stop, s=2; elseif m<=fw.warn, s=1; else, s=0; end
st(1)=s;
for i=2:n
  m=mv(i);
  if s~=2
    if isnan(m), s=2;
    else
      if m<fw.stop, sr=sr+1; else, sr=0; end
      if sr>=fw.deb, s=2;
      else
        rec = (s==1);
        if rec, t = m>=fw.warn+fw.hyst; else, t = m<=fw.warn; end
        if t, tr=tr+1; else, tr=0; end
        if tr>=fw.deb, s=double(~rec); tr=0; end   % WARN->NORMAL(0) / NORMAL->WARN(1)
      end
    end
  end
  st(i)=s;
end
end
