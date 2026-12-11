/*
 * Project Tandem S3: the game updates itself at start (Brennan 2026-11-28 12:28: "when you open the game it auto
 * updates yourself so the player never has to go redownload anything or move folders around ... needs to be easy
 * for the player"; 12:34: new versions come from GitHub Releases, through the server).
 *
 * At start (before the save is read and before the game runs) the game asks the server which files the newest game
 * has (UPD_HELLO / UPD_INFO / UPD_FILE, src/platform/tandem_net.c - a small protocol of its own that never changes,
 * so an old game can always ask a newer server). Files that differ from this folder's are fetched into update.tmp,
 * each checked by its hash; only when all came is anything replaced: each old file goes into "old-version" (the
 * running WallysJourney.exe is renamed to WallysJourney.old.exe - Windows lets a running program be renamed, not
 * overwritten), the new one takes its place, and the game starts itself again. Anything wrong (no server, a broken
 * download, a full disk): this version is played as it is. The player's own files are never touched (only files in
 * the server's list are, and never WallysJourney.cfg / .sav or the Save backups).
 * WallysJourney.files keeps each file's hash (by size and time), so a start doesn't read the whole game again.
 * Test aid: WJPC_NO_UPDATE=1 skips it.
 */
#include "tandem_update.h"
#include "tandem_net.h"

#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <time.h>

#include <SDL.h>

#ifdef _WIN32
#include <winsock2.h>
#include <ws2tcpip.h>
#include <direct.h>
typedef SOCKET USock;
#define USOCK_BAD INVALID_SOCKET
#define UClose closesocket
#define UMkdir(p) _mkdir(p)
#else
#include <arpa/inet.h>
#include <errno.h>
#include <fcntl.h>
#include <netdb.h>
#include <netinet/in.h>
#include <sys/select.h>
#include <sys/socket.h>
#include <unistd.h>
typedef int USock;
#define USOCK_BAD (-1)
#define UClose close
#define UMkdir(p) mkdir(p, 0755)
#endif

enum { MSG_SAVE_BEGIN = 14, MSG_SAVE_PART = 15, MSG_SAVE_END = 16,
       MSG_UPD_HELLO = 200, MSG_UPD_INFO = 201, MSG_UPD_FILE = 202, MSG_UPD_GET = 203 };
#define UPD_PROTOCOL 1
/* (games up to v0.12.14 took at most 4,096 files and refuse a longer list - they are still out there, so a game
   folder stays under that (tools/pc/make_package.sh checks it; the Black-White pictures go in packs). This game takes
   any number - Brennan/Treston: no limits.) */
#define MAX_FILES (1u << 20)
#define CONNECT_MS 3000
#define LIST_MS 8000
#define FILE_IDLE_MS 20000   /* (no word from the server for this long while a file comes: given up) */
#define CACHE_FILE "WallysJourney.files"
#define TMP_DIR "update.tmp"
#define OLD_DIR "old-version"

typedef struct { char path[200]; uint32_t size; uint64_t hash; bool get; } UFile;

static USock sSock = USOCK_BAD;
static uint8_t sIn[65536];
static unsigned sInLen;
static SDL_Window *sWindow;
static SDL_Renderer *sRenderer;

static void Log(const char *fmt, ...)
{
    char text[400];
    va_list ap;
    va_start(ap, fmt);
    vsnprintf(text, sizeof(text), fmt, ap);
    va_end(ap);
    fprintf(stderr, "[update] %s\n", text);
    TandemNet_Log("update: %s", text);
}

static uint32_t GetU32(const uint8_t *p) { return p[0] | (p[1] << 8) | (p[2] << 16) | ((uint32_t)p[3] << 24); }
static uint64_t GetU64(const uint8_t *p) { return GetU32(p) | ((uint64_t)GetU32(p + 4) << 32); }

/* the window: a title and a bar (the game hasn't started - nothing else is drawn yet) */
static void Show(const char *text, float done)
{
    char title[200];

    snprintf(title, sizeof(title), "Pokemon Wally's Journey - %s", text);
    if (sWindow != NULL)
        SDL_SetWindowTitle(sWindow, title);
    if (sRenderer != NULL)
    {
        int w, h;
        SDL_Rect frame, bar;

        SDL_GetRendererOutputSize(sRenderer, &w, &h);
        SDL_SetRenderDrawColor(sRenderer, 0, 0, 0, 255);
        SDL_RenderClear(sRenderer);
        frame.w = w / 2;
        frame.h = h / 24;
        frame.x = (w - frame.w) / 2;
        frame.y = (h - frame.h) / 2;
        SDL_SetRenderDrawColor(sRenderer, 200, 200, 200, 255);
        SDL_RenderDrawRect(sRenderer, &frame);
        bar = frame;
        bar.x += 3;
        bar.y += 3;
        bar.h -= 6;
        bar.w = (int)((frame.w - 6) * (done < 0 ? 0 : done > 1 ? 1 : done));
        SDL_SetRenderDrawColor(sRenderer, 72, 160, 96, 255);
        SDL_RenderFillRect(sRenderer, &bar);
        SDL_RenderPresent(sRenderer);
    }
    SDL_PumpEvents();
}

/* ── the connection ───────────────────────────────────────────────────── */

static bool Connect(const char *address)
{
    char host[128], portText[8];
    const char *colon = strrchr(address, ':');
    size_t n = colon != NULL ? (size_t)(colon - address) : strlen(address);
    unsigned port = colon != NULL && atoi(colon + 1) > 0 ? (unsigned)atoi(colon + 1) : TANDEM_DEFAULT_PORT;
    struct addrinfo hints, *res = NULL;
    fd_set wr;
    struct timeval tv = { CONNECT_MS / 1000, (CONNECT_MS % 1000) * 1000 };
    int err = 0;
    socklen_t el = sizeof(err);

    if (n >= sizeof(host))
        return false;
    memcpy(host, address, n);
    host[n] = '\0';
    snprintf(portText, sizeof(portText), "%u", port);
    memset(&hints, 0, sizeof(hints));
    hints.ai_family = AF_INET;
    hints.ai_socktype = SOCK_STREAM;
    if (getaddrinfo(host, portText, &hints, &res) != 0 || res == NULL)
        return false;
    sSock = socket(res->ai_family, res->ai_socktype, res->ai_protocol);
    if (sSock == USOCK_BAD)
    {
        freeaddrinfo(res);
        return false;
    }
#ifdef _WIN32
    {
        u_long on = 1;
        ioctlsocket(sSock, FIONBIO, &on);
    }
#else
    fcntl(sSock, F_SETFL, fcntl(sSock, F_GETFL, 0) | O_NONBLOCK);
#endif
    connect(sSock, res->ai_addr, (int)res->ai_addrlen);
    freeaddrinfo(res);
    FD_ZERO(&wr);
    FD_SET(sSock, &wr);
    if (select((int)sSock + 1, NULL, &wr, NULL, &tv) <= 0)
        return false;
    getsockopt(sSock, SOL_SOCKET, SO_ERROR, (char *)&err, &el);
    return err == 0;
}

static bool SendMsg(unsigned type, const void *data, unsigned len)
{
    uint8_t m[3 + 256];
    unsigned at = 0, total = 3 + len;
    uint32_t start = SDL_GetTicks();

    if (len > 256)
        return false;
    m[0] = (uint8_t)(len + 1);
    m[1] = (uint8_t)((len + 1) >> 8);
    m[2] = (uint8_t)type;
    memcpy(m + 3, data, len);
    while (at < total && SDL_GetTicks() - start < 5000)
    {
        int n = send(sSock, (const char *)m + at, (int)(total - at), 0);
        if (n > 0)
            at += (unsigned)n;
        else
            SDL_Delay(1);
    }
    return at == total;
}

/* the next whole message (type, payload) - FALSE if none came in `waitMs` */
static bool NextMsg(unsigned *type, uint8_t *payload, unsigned *len, unsigned waitMs)
{
    uint32_t start = SDL_GetTicks();

    for (;;)
    {
        if (sInLen >= 3)
        {
            unsigned n = sIn[0] | (sIn[1] << 8);
            if (n == 0 || n > 1024)
                return false;
            if (sInLen >= 2 + n)
            {
                *type = sIn[2];
                *len = n - 1;
                memcpy(payload, sIn + 3, n - 1);
                memmove(sIn, sIn + 2 + n, sInLen - 2 - n);
                sInLen -= 2 + n;
                return true;
            }
        }
        {
            fd_set rd;
            struct timeval tv = { 0, 20000 };
            int r;

            if (SDL_GetTicks() - start > waitMs)
                return false;
            FD_ZERO(&rd);
            FD_SET(sSock, &rd);
            if (select((int)sSock + 1, &rd, NULL, NULL, &tv) > 0)
            {
                r = recv(sSock, (char *)sIn + sInLen, (int)(sizeof(sIn) - sInLen), 0);
                if (r <= 0)
                    return false;
                sInLen += (unsigned)r;
                start = SDL_GetTicks();
            }
            SDL_PumpEvents();
        }
    }
}

/* ── this folder's files ──────────────────────────────────────────────── */

typedef struct { char path[200]; uint32_t size; long long mtime; uint64_t hash; } CacheLine;
static CacheLine *sCache;
static unsigned sCacheCount;

static void ReadCache(void)
{
    FILE *f = fopen(CACHE_FILE, "r");
    char line[400];

    unsigned cap = 0;

    sCacheCount = 0;
    if (f == NULL)
        return;
    while (fgets(line, sizeof(line), f) != NULL && sCacheCount < MAX_FILES)
    {
        CacheLine *c;
        if (sCacheCount == cap)
        {
            CacheLine *grown = realloc(sCache, sizeof(CacheLine) * (cap = cap ? cap * 2 : 1024));
            if (grown == NULL)
                break;
            sCache = grown;
        }
        c = &sCache[sCacheCount];
        unsigned long long h;
        unsigned long size;
        long long mt;
        int used = 0;

        if (sscanf(line, "%llx %lu %lld %n", &h, &size, &mt, &used) >= 3 && used > 0)
        {
            line[strcspn(line, "\r\n")] = '\0';
            snprintf(c->path, sizeof(c->path), "%s", line + used);
            c->size = (uint32_t)size;
            c->mtime = mt;
            c->hash = h;
            sCacheCount++;
        }
    }
    fclose(f);
}

static void WriteCache(const UFile *files, unsigned count)
{
    FILE *f = fopen(CACHE_FILE, "w");

    if (f == NULL)
        return;
    for (unsigned i = 0; i < count; i++)
    {
        struct stat st;
        if (stat(files[i].path, &st) == 0 && (uint32_t)st.st_size == files[i].size)
            fprintf(f, "%016llx %lu %lld %s\n", (unsigned long long)files[i].hash, (unsigned long)files[i].size,
                    (long long)st.st_mtime, files[i].path);
    }
    fclose(f);
}

/* this folder's copy of a file is that one (size, then the hash - from the cache when the file's time matches) */
static bool HaveFile(const UFile *u)
{
    struct stat st;
    FILE *f;
    uint8_t buf[65536];
    size_t n;
    uint64_t h = 0xcbf29ce484222325ull;

    if (stat(u->path, &st) != 0 || (uint32_t)st.st_size != u->size)
        return false;
    for (unsigned i = 0; i < sCacheCount; i++)
        if (strcmp(sCache[i].path, u->path) == 0 && sCache[i].size == u->size && sCache[i].mtime == (long long)st.st_mtime)
            return sCache[i].hash == u->hash;
    if ((f = fopen(u->path, "rb")) == NULL)
        return false;
    while ((n = fread(buf, 1, sizeof(buf), f)) > 0)
        for (size_t i = 0; i < n; i++)
        {
            h ^= buf[i];
            h *= 0x100000001b3ull;
        }
    fclose(f);
    return h == u->hash;
}

/* a path from the server is safe to write: inside this folder, and not the player's own files */
static bool SafePath(const char *p)
{
    static const char *const kMine[] = { "WallysJourney.cfg", "WallysJourney.sav", CACHE_FILE };

    if (p[0] == '\0' || p[0] == '/' || p[0] == '\\' || strchr(p, ':') != NULL || strstr(p, "..") != NULL)
        return false;
    for (unsigned i = 0; i < sizeof(kMine) / sizeof(kMine[0]); i++)
        if (SDL_strcasecmp(p, kMine[i]) == 0)
            return false;
    if (SDL_strncasecmp(p, "Save backups", 12) == 0 || SDL_strncasecmp(p, TMP_DIR, strlen(TMP_DIR)) == 0
        || SDL_strncasecmp(p, OLD_DIR, strlen(OLD_DIR)) == 0)
        return false;
    return strstr(p, ".sav") == NULL || strstr(p, "/") != NULL;   /* (no save files next to the game) */
}

static void RemoveDir(const char *d)
{
#ifdef _WIN32
    _rmdir(d);
#else
    rmdir(d);
#endif
}

/* the folders a path needs, under `base` */
static void MakeDirs(const char *base, const char *path)
{
    char d[400];

    snprintf(d, sizeof(d), "%s/%s", base, path);
    for (char *s = d + strlen(base) + 1; *s; s++)
        if (*s == '/')
        {
            *s = '\0';
            UMkdir(d);
            *s = '/';
        }
}

/* ── fetching ─────────────────────────────────────────────────────────── */

static bool Fetch(const UFile *u, unsigned long long *doneBytes, unsigned long long totalBytes)
{
    char tmp[400];
    uint8_t m[1100];
    unsigned type, len;
    FILE *f;
    uint64_t h = 0xcbf29ce484222325ull;
    uint32_t got = 0, expect = 0;
    bool began = false;
    uint32_t lastShow = 0;

    snprintf(tmp, sizeof(tmp), TMP_DIR "/%s", u->path);
    MakeDirs(TMP_DIR, u->path);
    if ((f = fopen(tmp, "wb")) == NULL || !SendMsg(MSG_UPD_GET, u->path, (unsigned)strlen(u->path)))
    {
        if (f != NULL)
            fclose(f);
        return false;
    }
    for (;;)
    {
        if (!NextMsg(&type, m, &len, FILE_IDLE_MS))
            break;
        if (type == MSG_SAVE_BEGIN && len >= 12)
        {
            began = true;
            expect = GetU32(m + 8);
        }
        else if (type == MSG_SAVE_PART && began && len >= 4 && GetU32(m) == got)
        {
            unsigned n = len - 4;
            if (fwrite(m + 4, 1, n, f) != n)
                break;
            for (unsigned i = 0; i < n; i++)
            {
                h ^= m[4 + i];
                h *= 0x100000001b3ull;
            }
            got += n;
            *doneBytes += n;
            if (SDL_GetTicks() - lastShow > 100)
            {
                char text[200];
                lastShow = SDL_GetTicks();
                snprintf(text, sizeof(text), "updating the game: %llu of %llu MB", *doneBytes >> 20, totalBytes >> 20);
                Show(text, totalBytes ? (float)*doneBytes / (float)totalBytes : 1.0f);
            }
        }
        else if (type == MSG_SAVE_END)
        {
            bool ok = began && got == expect && got == u->size && h == u->hash && len >= 8 && GetU64(m) == h;
            ok = fclose(f) == 0 && ok;
            if (!ok)
                Log("%s came broken", u->path);
            return ok;
        }
    }
    fclose(f);
    Log("%s: the server stopped sending", u->path);
    return false;
}

/* replace this folder's file by update.tmp's - the old one kept in old-version (the running exe renamed) */
static bool Replace(const UFile *u, const char *exeName)
{
    char tmp[400], old[400];

    snprintf(tmp, sizeof(tmp), TMP_DIR "/%s", u->path);
    snprintf(old, sizeof(old), OLD_DIR "/%s", u->path);
    UMkdir(OLD_DIR);
    MakeDirs(OLD_DIR, u->path);
    MakeDirs(".", u->path);
    remove(old);
    if (exeName != NULL && SDL_strcasecmp(u->path, exeName) == 0)
    {
        /* (running: renamed, not moved away - removed at the next start) */
        remove("WallysJourney.old.exe");
        if (rename(u->path, "WallysJourney.old.exe") != 0)
            return false;
    }
    else
    {
        struct stat st;
        if (stat(u->path, &st) == 0 && rename(u->path, old) != 0)
            return false;
    }
    return rename(tmp, u->path) == 0;
}

/* ── at start ─────────────────────────────────────────────────────────── */

bool TandemUpdate_Check(struct SDL_Window *window, struct SDL_Renderer *renderer)
{
    const char *address = TandemNet_ServerAddress();
    uint8_t hello[2] = { UPD_PROTOCOL & 0xFF, UPD_PROTOCOL >> 8 };
    uint8_t m[1100];
    unsigned type, len, count = 0, want = 0, got = 0;
    UFile *files = NULL;
    char build[48] = "";
    unsigned long long total = 0, done = 0;
    bool updated = false, ok = true;
    const char *exeName = "WallysJourney.exe";
#ifdef _WIN32
    WSADATA wsa;
    char exePath[MAX_PATH];

    if (GetModuleFileNameA(NULL, exePath, sizeof(exePath)) > 0)
    {
        const char *b = strrchr(exePath, '\\');
        static char name[MAX_PATH];
        snprintf(name, sizeof(name), "%s", b != NULL ? b + 1 : exePath);
        exeName = name;
    }
#endif

    remove("WallysJourney.old.exe");   /* (left by the last update) */
    if (address == NULL || address[0] == '\0' || getenv("WJPC_NO_UPDATE") != NULL)
        return false;
    sWindow = window;
    sRenderer = renderer;
#ifdef _WIN32
    if (WSAStartup(MAKEWORD(2, 2), &wsa) != 0)
        return false;
#endif
    Show("checking for a new version...", 0.0f);
    if (!Connect(address) || !SendMsg(MSG_UPD_HELLO, hello, sizeof(hello)))
    {
        Log("no answer from the server at %s - playing this version", address);
        goto end;
    }
    /* the list */
    while (NextMsg(&type, m, &len, LIST_MS))
    {
        if (type == MSG_UPD_INFO && len >= 1 + 40 + 4)
        {
            if (!m[0])
                break;
            memcpy(build, m + 1, 40);
            build[40] = '\0';
            want = GetU32(m + 41);
            if (want == 0 || want > MAX_FILES || (files = calloc(want, sizeof(UFile))) == NULL)
                break;
        }
        else if (type == MSG_UPD_FILE && files != NULL && len > 16 && len - 16 < sizeof(files[0].path))
        {
            uint32_t i = GetU32(m);
            if (i < want)
            {
                files[i].size = GetU32(m + 4);
                files[i].hash = GetU64(m + 8);
                memcpy(files[i].path, m + 16, len - 16);
                files[i].path[len - 16] = '\0';
                count++;
            }
            if (count == want)
                break;
        }
    }
    if (files == NULL || count != want)
    {
        if (files != NULL)
            Log("the server's list of files didn't all come - playing this version");
        goto end;
    }
    /* what differs */
    ReadCache();
    for (unsigned i = 0; i < want; i++)
    {
        if (!SafePath(files[i].path))
        {
            Log("skipped %s (not a game file)", files[i].path);
            continue;
        }
        files[i].get = !HaveFile(&files[i]);
        if (files[i].get)
        {
            got++;
            total += files[i].size;
        }
    }
    if (got == 0)
    {
        WriteCache(files, want);
        Log("this is the newest version (build %s)", build);
        goto end;
    }
    Log("a new version (build %s): %u files, %llu KB", build, got, total >> 10);
    UMkdir(TMP_DIR);
    for (unsigned i = 0; i < want && ok; i++)
        if (files[i].get)
            ok = Fetch(&files[i], &done, total);
    if (!ok)
    {
        Log("the new version didn't all come - playing this version (it's tried again next start)");
        goto end;
    }
    /* all here: in it goes */
    Show("updating the game: putting the new version in...", 1.0f);
    for (unsigned i = 0; i < want; i++)
        if (files[i].get && !Replace(&files[i], exeName))
        {
            Log("couldn't replace %s - the rest goes in at the next start", files[i].path);
            ok = false;
        }
    WriteCache(files, want);
    updated = true;
    /* (update.tmp's folders, now empty, away - deepest first) */
    for (int pass = 0; pass < 6; pass++)
        for (unsigned i = 0; i < want; i++)
            if (files[i].get)
            {
                char d[400], *slash;
                snprintf(d, sizeof(d), TMP_DIR "/%s", files[i].path);
                for (int k = 0; k <= pass && (slash = strrchr(d, '/')) != NULL; k++)
                    *slash = '\0';
                RemoveDir(d);
            }
    Log(ok ? "updated to build %s - starting again" : "partly updated to build %s - starting again", build);
end:
    if (sSock != USOCK_BAD)
        UClose(sSock);
    sSock = USOCK_BAD;
    free(files);
    free(sCache);
    sCache = NULL;
#ifdef _WIN32
    WSACleanup();
#endif
    return updated;
}
