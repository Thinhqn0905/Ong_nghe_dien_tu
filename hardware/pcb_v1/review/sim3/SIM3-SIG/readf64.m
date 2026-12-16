function x = readf64(f)
fid = fopen(f,'rb'); x = fread(fid,Inf,'float64'); fclose(fid);
end
