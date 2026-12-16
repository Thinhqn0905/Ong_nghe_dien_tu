/* Driver host: gop battery_start/battery_update cua firmware (battery_state.c) de so 1:1.
 * stdin: so nguyen mV; -1 = BATTERY_INVALID_MV; -2 = bat dau chuoi moi (gia tri tiep theo la boot). In status moi buoc. */
#include "battery_state.h"
#include <stdio.h>
int main(void){
  battery_limits_t L={.stop_mv=4000,.warn_mv=4100,.hysteresis_mv=50,.debounce_reads=3,.vbat_bypass=false};
  long v; int first=1; battery_state_t s={0};
  while(scanf("%ld",&v)==1){
    if(v==-2){first=1;printf("R\n");continue;}
    uint32_t mv = v<0?BATTERY_INVALID_MV:(uint32_t)v;
    if(first){s=battery_start(&L,mv);first=0;} else battery_update(&s,&L,mv);
    printf("%d\n",(int)s.status);
  }
  return 0;}
