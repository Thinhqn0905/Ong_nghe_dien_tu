#include <stdio.h>

#include "capture_format.h"

int main(int argc, char **argv)
{
    if (argc != 2) {
        return 1;
    }
    const uint32_t left[] = {0x800000a5, 0x7fffff5a, 0x000000ff, 0xffffff01, 0x12345678};
    const uint32_t right[] = {0x7fffff01, 0x800000ff, 0xffffff5a, 0x000000a5, 0xedcbaa78};
    uint32_t stereo[CAPTURE_PACKET_SAMPLES][2];
    for (size_t i = 0; i < CAPTURE_PACKET_SAMPLES; ++i) {
        stereo[i][0] = left[i % 5];
        stereo[i][1] = right[i % 5];
    }
    capture_packet_t packet = {.header = capture_backend_header};
#ifdef CONFIG_CAPTURE_BACKEND_ICS40730
    packet.header.settling_discarded_samples = capture_backend_warmup_packets * CAPTURE_PACKET_SAMPLES;
#endif
    uint32_t alternate[CAPTURE_PACKET_SAMPLES];
    capture_select_slot(packet.samples, stereo, packet.header.channel);
    capture_select_slot(alternate, stereo, packet.header.channel ^ 1u);
    FILE *output = fopen(argv[1], "wb");
    if (output == NULL) {
        return 1;
    }
    const int wrote = fwrite(&packet, sizeof(packet), 1, output) == 1 &&
                      fwrite(alternate, sizeof(alternate), 1, output) == 1;
    const int closed = fclose(output);
    return wrote && closed == 0 ? 0 : 1;
}
