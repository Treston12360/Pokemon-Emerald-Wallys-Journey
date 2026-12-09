// Offline driver for the game's 2D Gamma lighting (src/platform/gamma2d.c), for testing only.
// usage (from the repo root): g2d in.raw w h room out.ppm   (in.raw: w*h little-endian BGR555)
// room as WideView_GammaRoom(): 0 outdoors, 1 Granite Cave, 2 Dewford gym, 3 any other cave.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include "platform/gamma2d.h"
int main(int argc, char **argv)
{
    if (argc < 6) return 1;
    int w = atoi(argv[2]), h = atoi(argv[3]), room = atoi(argv[4]);
    uint16_t *src = malloc(sizeof(uint16_t) * w * h);
    uint32_t *out = malloc(sizeof(uint32_t) * w * h);
    FILE *f = fopen(argv[1], "rb");
    if (!f || fread(src, 2, w * h, f) != (size_t)(w * h)) return 2;
    fclose(f);
    Gamma2D_Apply(out, src, w, h, 0, 0, 0, getenv("G2D_DATA") ? getenv("G2D_DATA") : "docs/gamma", room);
    f = fopen(argv[5], "wb");
    fprintf(f, "P6\n%d %d\n255\n", w, h);
    for (int i = 0; i < w * h; i++) { uint8_t p[3] = {out[i] >> 16, out[i] >> 8, out[i]}; fwrite(p, 1, 3, f); }
    fclose(f);
    return 0;
}
