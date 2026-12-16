/* Harness host: chay dsp_sos.c that (khoi 256 nhu firmware). fw_ref in.i32 out.i16 mode dec gain [clips.txt] */
#include "dsp_sos.h"
#include <stdio.h>
#include <stdlib.h>
int main(int c, char **v){
  FILE *f=fopen(v[1],"rb"); fseek(f,0,SEEK_END); long n=ftell(f)/4; fseek(f,0,SEEK_SET);
  uint32_t *in=malloc(n*4); fread(in,4,n,f); fclose(f);
  int16_t *out=malloc(n*2+512); dsp_pipeline_t p; dsp_pipeline_init(&p,(dsp_mode_t)atoi(v[3]),atoi(v[4])!=0,(int8_t)atoi(v[5]));
  uint32_t clips=0; size_t tot=0;
  for(long o=0;o+256<=n;o+=256) tot+=dsp_pipeline_process_i2s32_to_pcm16(&p,in+o,256,out+tot,&clips);
  f=fopen(v[2],"wb"); fwrite(out,2,tot,f); fclose(f);
  if(c>6){f=fopen(v[6],"w"); fprintf(f,"%u\n",clips); fclose(f);} return 0; }
