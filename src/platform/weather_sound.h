// Recorded rain and thunder (src/platform/weather_sound.c; Brennan 2026-11-28 14:17).
#ifndef GUARD_WEATHER_SOUND_H
#define GUARD_WEATHER_SOUND_H

int WeatherSound_HaveRain(void);      // sounds/rain.mp3 is there (loaded the first time)
int WeatherSound_HaveThunder(void);   // sounds/thunder1.mp3 is there
void WeatherSound_Thunder(int which); // 0 SE_THUNDER, 1 SE_THUNDER2
// add the weather to a finished frame (interleaved stereo): the rain fading towards rainTarget (0 none - 1 full;
// heavy: the downpour's loop if there is one), a thunder that is playing; gain: the Weather volume
void WeatherSound_Mix(float *out, int frames, int outRate, float rainTarget, int heavy, float gain);

#endif
