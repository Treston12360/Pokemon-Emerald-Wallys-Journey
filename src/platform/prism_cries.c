// Project Prism P4 (Brennan 2026-11-29 18:3x: "Showdown's for all"): with Options "Pokemon Sprites: Black-White"
// every Pokemon's cry plays Pokemon Showdown's recording (PokeAPI/cries "latest", DS quality, prism/cries/<id>.ogg
// next to the game) in place of the game's own GBA sample. The game still plays the cry exactly as before - the
// same pitch, length, release, echo, reverse and chorus for each cry mode (sound.c PlayCryInternal), the same wait
// for it to end - only the sample under it is the new recording: sound.c asks Prism_CryWave for it and plays it
// through a copy of the cry's tone.
// The recordings are decoded once, the first time each is played, to 16-bit samples (sound_mixer.c plays those as
// they are; the game's own samples are 8-bit or compressed). The Now option, or no file: the game's own cry.
// Ogg Vorbis decoding: stb_vorbis (src/platform/stb_vorbis.h = nothings/stb stb_vorbis.c v1.25, commit 6b5799ba,
// public domain / MIT, unchanged). 63 of the files are MP3s under an .ogg name (newer games' cries, e.g. Pikachu's):
// those are decoded by dr_mp3, as the game's MP3 music.

// stb_vorbis first, before the game's headers (their macros), with the game's own malloc.h kept out of it
#define GUARD_ALLOC_H
#include <stdlib.h>
#include <stdio.h>
#include <string.h>
#include <stddef.h>
#define alloca __builtin_alloca
#define STB_VORBIS_NO_PUSHDATA_API
#define STB_VORBIS_NO_STDIO
#include "stb_vorbis.h"
#include "dr_mp3.h" // (compiled in mp3_music.c) - 63 of PokeAPI's "latest" files are MP3s with an .ogg name
#undef GUARD_ALLOC_H
#undef alloca
#undef L
#undef R
#undef C

#ifdef __ANDROID__
#include <SDL.h>
#else
#include <SDL2/SDL.h>
#endif
#include "global.h"
#include "gba/m4a_internal.h"
#include "constants/cries.h"
#include "wally_journey.h"
#include "platform/prism_bw.h"
#include "prism_cry_names.h"

#define PRISM_WAVE_S16 0x5316 // WaveData.type of a 16-bit sample (sound_mixer.c)

static struct WaveData *sCry[CRY_COUNT];
static u8 sCryFailed[CRY_COUNT];
static int sForce = -2; // WJPC_PRISM: -1 not set, 0 off, 1 on (as prism_bw.c)

static bool32 CriesOn(void)
{
    if (sForce == -2)
    {
        const char *e = getenv("WJPC_PRISM");
        sForce = e == NULL ? -1 : atoi(e) != 0;
    }
    if (sForce >= 0)
        return sForce;
    return WJ_ClassicGfx(WJGFX_POKEMON_SPRITES);
}

static const char *CryDir(void)
{
    static char sDir[400];
    if (sDir[0] == '\0')
    {
        const char *e = getenv("WJPC_PRISM_CRIES_DIR");
        if (e != NULL)
            snprintf(sDir, sizeof(sDir), "%s/", e);
        else
        {
            char *base = SDL_GetBasePath();
            snprintf(sDir, sizeof(sDir), "%sprism/cries/", base != NULL ? base : "");
            if (base != NULL)
                SDL_free(base);
        }
    }
    return sDir;
}

static struct WaveData *LoadCry(u32 file)
{
    char path[512];
    FILE *f;
    long len;
    unsigned char *ogg;
    short *pcm = NULL;
    int channels = 0, rate = 0, n;
    struct WaveData *w;
    s16 *dst;

    snprintf(path, sizeof(path), "%s%u.ogg", CryDir(), (unsigned)file);
    f = fopen(path, "rb");
    if (f == NULL)
        return NULL;
    fseek(f, 0, SEEK_END);
    len = ftell(f);
    fseek(f, 0, SEEK_SET);
    ogg = len > 0 ? malloc(len) : NULL;
    if (ogg == NULL || fread(ogg, 1, len, f) != (size_t)len)
    {
        fclose(f);
        free(ogg);
        return NULL;
    }
    fclose(f);
    if (len >= 4 && memcmp(ogg, "OggS", 4) == 0)
        n = stb_vorbis_decode_memory(ogg, (int)len, &channels, &rate, &pcm);
    else
    {
        // an MP3 (ID3 tag or an MPEG frame first)
        drmp3_config cfg;
        drmp3_uint64 frames = 0;
        drmp3_int16 *mp3 = drmp3_open_memory_and_read_pcm_frames_s16(ogg, (size_t)len, &cfg, &frames, NULL);
        n = 0;
        if (mp3 != NULL && frames > 0 && cfg.channels > 0)
        {
            pcm = malloc((size_t)frames * cfg.channels * sizeof(short));
            if (pcm != NULL)
            {
                memcpy(pcm, mp3, (size_t)frames * cfg.channels * sizeof(short));
                n = (int)frames, channels = (int)cfg.channels, rate = (int)cfg.sampleRate;
            }
        }
        if (mp3 != NULL)
            drmp3_free(mp3, NULL);
    }
    free(ogg);
    if (n <= 0 || pcm == NULL || channels < 1 || rate <= 0)
    {
        free(pcm);
        return NULL;
    }
    // header + the samples (mono) + one silent sample at each end: the mixer reads the next sample to blend towards
    w = malloc(offsetof(struct WaveData, data) + (size_t)(n + 2) * sizeof(s16));
    if (w == NULL)
    {
        free(pcm);
        return NULL;
    }
    w->type = PRISM_WAVE_S16;
    w->status = 0;           // no loop
    w->freq = (u32)rate << 10; // the m4a's rate format: samples a second x 1024 (as the game's cry samples)
    w->loopStart = 0;
    w->size = n;
    dst = (s16 *)w->data + 1;
    ((s16 *)w->data)[0] = 0;
    for (int i = 0; i < n; i++)
    {
        int sum = 0;
        for (int c = 0; c < channels; c++)
            sum += pcm[i * channels + c];
        dst[i] = (s16)(sum / channels);
    }
    dst[n] = 0;
    free(pcm);
    return w;
}

// The new recording for cry `cry` (its CRY_ value), or NULL: the game's own. The sample starts at data + 2 bytes
// (one silent sample before it).
const struct WaveData *Prism_CryWave(u32 cry)
{
    static int sLog = -1;
    if (sLog < 0)
        sLog = getenv("WJPC_PRISM_LOG") != NULL;
    if (sLog)
    {
        FILE *lf = fopen("prism_cries.log", "a"); // test aid: which cries were asked for and what was found
        if (lf != NULL)
        {
            fprintf(lf, "cry %u on %d file %u loaded %d failed %d\n", (unsigned)cry, (int)CriesOn(),
                    cry < CRY_COUNT ? (unsigned)sPrismCryFiles[cry] : 0, cry < CRY_COUNT && sCry[cry] != NULL,
                    cry < CRY_COUNT && sCryFailed[cry]);
            fclose(lf);
        }
    }
    if (cry == CRY_NONE || cry >= CRY_COUNT || !CriesOn() || sPrismCryFiles[cry] == 0 || sCryFailed[cry])
        return NULL;
    if (sCry[cry] == NULL)
    {
        sCry[cry] = LoadCry(sPrismCryFiles[cry]);
        if (sLog)
        {
            FILE *lf = fopen("prism_cries.log", "a");
            if (lf != NULL)
            {
                fprintf(lf, "  load %s%u.ogg: %s", CryDir(), (unsigned)sPrismCryFiles[cry], sCry[cry] ? "ok" : "FAILED\n");
                if (sCry[cry])
                    fprintf(lf, " %u samples, rate %u\n", (unsigned)sCry[cry]->size, (unsigned)(sCry[cry]->freq >> 10));
                fclose(lf);
            }
        }
        if (sCry[cry] == NULL)
        {
            sCryFailed[cry] = TRUE;
            return NULL;
        }
    }
    return sCry[cry];
}
