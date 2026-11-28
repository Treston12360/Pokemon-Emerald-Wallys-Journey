/*
 * Project Tandem S3: the game updates itself at start from the server (src/platform/tandem_update.c says how).
 */
#ifndef GUARD_TANDEM_UPDATE_H
#define GUARD_TANDEM_UPDATE_H

#include <stdbool.h>

struct SDL_Window;
struct SDL_Renderer;

/* before the game starts: TRUE if it put a new version in - the caller starts the game again */
bool TandemUpdate_Check(struct SDL_Window *window, struct SDL_Renderer *renderer);

#endif
