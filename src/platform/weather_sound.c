// Brennan 2026-11-28 14:17: "the rain audio sounds like static, lets try and find a different audio for this that
// sounds more realistic and doesnt get sped up when speeding up. and dont speed up lightning sound as well, maybe try
// and find a better lightning audio." 14:19: "add a weather volume in the settings".
//
// Recorded weather sounds, played instead of the GBA's (its rain is the Game Boy noise channel - static):
//     sounds/rain.mp3        a loop: rain (SE_RAIN, and SE_DOWNPOUR / SE_THUNDERSTORM louder)
//     sounds/rain_heavy.mp3  optional: a loop for the downpour and the thunderstorm
//     sounds/thunder1.mp3    thunder (SE_THUNDER); sounds/thunder2.mp3 the other one (SE_THUNDER2, else thunder1)
// next to the game (pc_data/sounds in the repo, copied by tools/pc/make_package.sh). A sound with no file keeps the
// GBA's. They are mixed in real time with the finished frame (as the MP3 music is, mp3_glue.c), never sped up by fast
// forward; the GBA's weather songs still run underneath, silent, so the game's checks ("is the rain playing?") hold.
// Loudness: each file is levelled when loaded (rain to an even loudness, thunder to a set peak), so any recording
// fits; then the Weather volume setting.
//
// No game headers here (as mp3_music.c): dr_mp3 is compiled in mp3_music.c; this only uses it.
#include "dr_mp3.h"
#include "weather_sound.h"

#include <math.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// Brennan 2026-11-28 15:13 (the first try, rain RMS 0.10 / thunder peak 0.70, was far too loud: "when start up of
// rain happens it doesnt bust your eardrums"): an MP3 song plays at volume 0.15 (mp3_music.c, "about the level of
// the game's music") - roughly RMS 0.03 for a typical track (estimated, not measured in the game); the rain now sits
// under that and the thunder stays short of a shock. The Weather volume setting turns both down further.
#define RAIN_RMS 0.018f     // the rain's loudness after levelling (the GBA mix's scale), at full rain
#define THUNDER_PEAK 0.35f  // the thunder's loudest point
#define FADE_IN_SECONDS 4.0f   // the rain coming in: slowly, never a burst
#define FADE_OUT_SECONDS 2.0f  // the rain going
#define LOOP_BLEND 0.5f     // seconds blended at a loop's join (no click)

typedef struct
{
    int tried, ok;
    float *pcm;                 // interleaved stereo
    unsigned long long frames;  // in the file's rate
    unsigned rate;
    unsigned long long loopStart;
    double pos;                 // play position, file frames
} Clip;

static Clip sRain, sRainHeavy, sThunder[2];
static float sRainLevel;        // what's heard now (fades towards the target)
static int sThunderPlaying = -1;

static int Load(Clip *c, const char *path, int loop, float level)
{
    drmp3_config cfg;
    drmp3_uint64 n = 0;
    float *raw;

    if (c->tried)
        return c->ok;
    c->tried = 1;
    raw = drmp3_open_file_and_read_pcm_frames_f32(path, &cfg, &n, NULL);
    if (raw == NULL || n < 2000 || cfg.channels < 1 || cfg.channels > 2)
    {
        if (raw != NULL)
            drmp3_free(raw, NULL);
        return 0;
    }
    c->pcm = malloc(sizeof(float) * 2 * n);
    if (c->pcm == NULL)
    {
        drmp3_free(raw, NULL);
        return 0;
    }
    for (drmp3_uint64 i = 0; i < n; i++)
    {
        c->pcm[2 * i] = raw[i * cfg.channels];
        c->pcm[2 * i + 1] = raw[i * cfg.channels + (cfg.channels - 1)];
    }
    drmp3_free(raw, NULL);
    c->frames = n;
    c->rate = cfg.sampleRate;
    // levelled: the rain by its average loudness, thunder by its loudest point
    {
        double sum = 0;
        float peak = 0, k;
        for (unsigned long long i = 0; i < 2 * n; i++)
        {
            float a = fabsf(c->pcm[i]);
            sum += (double)c->pcm[i] * c->pcm[i];
            if (a > peak)
                peak = a;
        }
        k = loop ? (sum > 0 ? level / (float)sqrt(sum / (2.0 * n)) : 1.0f) : (peak > 0 ? level / peak : 1.0f);
        if (peak * k > 0.95f)
            k = 0.95f / peak;
        for (unsigned long long i = 0; i < 2 * n; i++)
            c->pcm[i] *= k;
    }
    // a loop: its end blended into its start, and played from just after that start again
    if (loop)
    {
        unsigned long long b = (unsigned long long)(LOOP_BLEND * c->rate);
        if (b * 3 > n)
            b = n / 3;
        for (unsigned long long i = 0; i < b; i++)
        {
            float t = (float)i / (float)b;   // 0 at the blend's start, 1 at the file's end
            for (int ch = 0; ch < 2; ch++)
            {
                float *end = &c->pcm[2 * (n - b + i) + ch];
                *end = *end * (1.0f - t) + c->pcm[2 * i + ch] * t;
            }
        }
        c->loopStart = b;
    }
    c->ok = 1;
    fprintf(stderr, "[weather] %s: %.1f s\n", path, (double)n / c->rate);
    return 1;
}

// (the optional files are loaded here too, once, so no file is ever read in the middle of the sound)
int WeatherSound_HaveRain(void)
{
    int ok = Load(&sRain, "sounds/rain.mp3", 1, RAIN_RMS);
    if (ok)
        Load(&sRainHeavy, "sounds/rain_heavy.mp3", 1, RAIN_RMS);
    return ok;
}

int WeatherSound_HaveThunder(void)
{
    int ok = Load(&sThunder[0], "sounds/thunder1.mp3", 0, THUNDER_PEAK);
    if (ok)
        Load(&sThunder[1], "sounds/thunder2.mp3", 0, THUNDER_PEAK);
    return ok;
}

void WeatherSound_Thunder(int which)
{
    Clip *c;

    if (!WeatherSound_HaveThunder())
        return;
    if (which == 1 && Load(&sThunder[1], "sounds/thunder2.mp3", 0, THUNDER_PEAK))
        c = &sThunder[1];
    else
        c = &sThunder[0], which = 0;
    c->pos = 0;
    sThunderPlaying = which;
}

static void AddClip(Clip *c, float *out, int frames, int outRate, float gain, int loop, int *done)
{
    double step = (double)c->rate / outRate;

    for (int i = 0; i < frames; i++)
    {
        unsigned long long p = (unsigned long long)c->pos;
        float f = (float)(c->pos - (double)p);
        unsigned long long q = p + 1;

        if (p >= c->frames)
        {
            if (!loop)
            {
                *done = 1;
                return;
            }
            c->pos = (double)c->loopStart + (c->pos - (double)c->frames);
            p = (unsigned long long)c->pos;
            q = p + 1;
            f = (float)(c->pos - (double)p);
        }
        if (q >= c->frames)
            q = loop ? c->loopStart : p;
        out[2 * i] += gain * (c->pcm[2 * p] * (1 - f) + c->pcm[2 * q] * f);
        out[2 * i + 1] += gain * (c->pcm[2 * p + 1] * (1 - f) + c->pcm[2 * q + 1] * f);
        c->pos += step;
    }
}

void WeatherSound_Mix(float *out, int frames, int outRate, float rainTarget, int heavy, float gain)
{
    float fadeIn = (float)frames / (FADE_IN_SECONDS * outRate), fadeOut = (float)frames / (FADE_OUT_SECONDS * outRate);
    Clip *rain = &sRain;

    if (heavy && Load(&sRainHeavy, "sounds/rain_heavy.mp3", 1, RAIN_RMS))
        rain = &sRainHeavy;
    if (sRainLevel < rainTarget)
        sRainLevel = sRainLevel + fadeIn > rainTarget ? rainTarget : sRainLevel + fadeIn;
    else if (sRainLevel > rainTarget)
        sRainLevel = sRainLevel - fadeOut < rainTarget ? rainTarget : sRainLevel - fadeOut;
    if (sRainLevel > 0.0f && WeatherSound_HaveRain() && rain->ok)
    {
        int done = 0;
        AddClip(rain, out, frames, outRate, gain * sRainLevel, 1, &done);
    }
    if (sThunderPlaying >= 0)
    {
        int done = 0;
        AddClip(&sThunder[sThunderPlaying], out, frames, outRate, gain, 0, &done);
        if (done)
            sThunderPlaying = -1;
    }
}
