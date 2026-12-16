cd "$(dirname "$0")"
for m in ac10 ac100; do
  timeout 900 E:/Programer/bin/matlab -batch "run_cases('E:/PROJECTS/ongnghe/temp/runs/20261216T165550Z_HWV1_SIM2-M','$m')" > E:/PROJECTS/ongnghe/temp/runs/20261216T165550Z_HWV1_SIM2-M/log_$m.txt 2>&1
done
echo done > E:/PROJECTS/ongnghe/temp/runs/20261216T165550Z_HWV1_SIM2-M/ALLDONE2
