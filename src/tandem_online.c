/*
 * Project Tandem: online from the game's menus (Brennan 2026-11-28 12:28: "When you open the start menu there should be
 * a connect online button and when you click it it says host or join and if you click host you generate a code and
 * share that and others can click join and connect to you that way all ingame with menus ... no line editing ... it
 * needs to be intuitive and easy."). Online in the pause menu (src/start_menu.c) runs Tandem_EventScript_Online
 * (data/scripts/tandem.inc); the specials here talk to src/platform/tandem_net.c.
 * An online account is a name + a password (Brennan, same day) - your save is kept on the server too (S2), and on
 * another PC signing in brings it there (the game restarts to load it).
 */
#include "global.h"
#include "event_data.h"
#include "line_break.h"
#include "text.h"
#include "main.h"
#include "naming_screen.h"
#include "overworld.h"
#include "rtc.h"
#include "script.h"
#include "string_util.h"
#include "task.h"
#include "tandem_online.h"
#include "platform/tandem_net.h"
#include "platform/tandem_save.h"

#define CONNECT_WAIT (15 * 60)   /* frames: connecting to the server */
#define REPLY_WAIT (20 * 60)     /* frames: an answer from it */

extern void Platform_RestartGame(void);

/* ── the game's letters <-> plain text (names, codes, passwords, the server's answers) ── */

static void ToAscii(const u8 *src, char *dst, unsigned max)
{
    unsigned n = 0;

    for (; *src != EOS && n + 1 < max; src++)
    {
        u8 c = *src;
        char a = c >= CHAR_A && c <= CHAR_Z ? 'A' + (c - CHAR_A)
               : c >= CHAR_a && c <= CHAR_z ? 'a' + (c - CHAR_a)
               : c >= CHAR_0 && c <= CHAR_9 ? '0' + (c - CHAR_0)
               : c == CHAR_SPACE ? ' ' : c == CHAR_PERIOD ? '.' : c == CHAR_HYPHEN ? '-'
               : c == CHAR_EXCL_MARK ? '!' : c == CHAR_QUESTION_MARK ? '?' : c == CHAR_COMMA ? ','
               : c == CHAR_SLASH ? '/' : c == CHAR_COLON ? ':' : c == CHAR_AMPERSAND ? '&' : c == CHAR_PLUS ? '+'
               : c == CHAR_EQUALS ? '=' : c == CHAR_SEMICOLON ? ';' : c == CHAR_PERCENT ? '%'
               : c == CHAR_LEFT_PAREN ? '(' : c == CHAR_RIGHT_PAREN ? ')' : 0;
        if (a != 0)
            dst[n++] = a;
    }
    dst[n] = '\0';
}

static void FromAscii(const char *src, u8 *dst, unsigned max)
{
    unsigned n = 0;

    for (; *src != '\0' && n + 1 < max; src++)
    {
        char a = *src;
        u8 c = a >= 'A' && a <= 'Z' ? CHAR_A + (a - 'A')
             : a >= 'a' && a <= 'z' ? CHAR_a + (a - 'a')
             : a >= '0' && a <= '9' ? CHAR_0 + (a - '0')
             : a == ' ' ? CHAR_SPACE : a == '.' ? CHAR_PERIOD : a == '-' ? CHAR_HYPHEN : a == '!' ? CHAR_EXCL_MARK
             : a == '?' ? CHAR_QUESTION_MARK : a == ',' ? CHAR_COMMA : a == '/' ? CHAR_SLASH : a == ':' ? CHAR_COLON
             : a == '\'' ? CHAR_SGL_QUOTE_RIGHT : a == '(' ? CHAR_LEFT_PAREN : a == ')' ? CHAR_RIGHT_PAREN
             : a == '&' ? CHAR_AMPERSAND : a == '+' ? CHAR_PLUS : a == '=' ? CHAR_EQUALS : a == '%' ? CHAR_PERCENT
             : CHAR_SPACE;
        dst[n++] = c;
    }
    dst[n] = EOS;
}

/* gStringVar4: PREFIX + the server's words as a sentence, broken into lines to fit the message box (the scripts show
 * it with msgbox gStringVar4) */
static void Explain(const char *prefix, const char *why)
{
    char text[200];

    snprintf(text, sizeof(text), "%s%s.", prefix, why);
    if (prefix[0] == '\0' && text[0] >= 'a' && text[0] <= 'z')
        text[0] -= 32;
    FromAscii(text, gStringVar4, 200);
    BreakStringAutomatic(gStringVar4, 208, 2, FONT_NORMAL, SHOW_SCROLL_PROMPT);
}

/* ── specials ─────────────────────────────────────────────────────────── */

/* VAR_RESULT: TANDEM_ONLINE_* (src/platform/tandem_net.h); STR_VAR_1 the account's name, STR_VAR_2 the game's code,
 * STR_VAR_3 its host's name */
void Tandem_OnlineState(void)
{
    char code[16], host[32];

    gSpecialVar_Result = TandemNet_OnlineState();
    FromAscii(TandemNet_AccountName(), gStringVar1, 32);
    code[0] = host[0] = '\0';
    TandemNet_RoomInfo(code, sizeof(code), host, sizeof(host));
    FromAscii(code, gStringVar2, 16);
    FromAscii(host, gStringVar3, 32);
}

void Tandem_GoOnline(void)
{
    TandemNet_GoOnline();
}

#define tTimer data[0]

/* connected (or not, after a while; B gives up) - VAR_RESULT: TANDEM_ONLINE_*; gStringVar4: why not */
static void Task_WaitOnline(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    int state = TandemNet_OnlineState();

    if ((state == TANDEM_ONLINE_CONNECTING || state == TANDEM_ONLINE_OFF) && ++tTimer < CONNECT_WAIT
     && !JOY_NEW(B_BUTTON))
        return;
    if (state == TANDEM_ONLINE_CONNECTING || state == TANDEM_ONLINE_OFF)
    {
        const char *why = TandemNet_StatusLine();
        if (strncmp(why, "Tandem: ", 8) == 0)
            why += 8;
        Explain("Couldn't connect to the server: ", why);
    }
    gSpecialVar_Result = state;
    ScriptContext_Enable();
    DestroyTask(taskId);
}

void Tandem_WaitOnline(void)
{
    CreateTask(Task_WaitOnline, 80);
}

/* the account's name (prefilled: the player's name) and its password - naming screens; the script waits */
void Tandem_EnterOnlineName(void)
{
    StringCopy(gStringVar1, gSaveBlock2Ptr->playerName);
    DoNamingScreen(NAMING_SCREEN_TANDEM_NAME, gStringVar1, gSaveBlock2Ptr->playerGender, 0, 0,
                   CB2_ReturnToFieldContinueScript);
}

void Tandem_EnterPassword(void)
{
    gStringVar2[0] = EOS;
    DoNamingScreen(NAMING_SCREEN_TANDEM_PASSWORD, gStringVar2, 0, 0, 0, CB2_ReturnToFieldContinueScript);
}

void Tandem_EnterGameCode(void)
{
    gStringVar2[0] = EOS;
    DoNamingScreen(NAMING_SCREEN_CODE, gStringVar2, 0, 0, 0, CB2_ReturnToFieldContinueScript);
}

/* VAR_0x8004: 1 a new account, 2 I have one; name STR_VAR_1, password STR_VAR_2. VAR_RESULT FALSE: one was empty */
void Tandem_SendAccount(void)
{
    char name[32], password[32];

    ToAscii(gStringVar1, name, sizeof(name));
    ToAscii(gStringVar2, password, sizeof(password));
    memset(gStringVar2, EOS, 16);   /* (the password isn't kept) */
    gSpecialVar_Result = name[0] != '\0' && password[0] != '\0';
    if (gSpecialVar_Result)
        TandemNet_Account(gSpecialVar_0x8004 == 1, name, password);
    memset(password, 0, sizeof(password));
}

/* VAR_0x8004: 1 host (a new code), 2 join (the code in STR_VAR_2), 0 leave. VAR_RESULT FALSE: no code typed */
void Tandem_SendGame(void)
{
    char code[16];

    ToAscii(gStringVar2, code, sizeof(code));
    gSpecialVar_Result = gSpecialVar_0x8004 != 2 || code[0] != '\0';
    if (gSpecialVar_Result)
        TandemNet_Room(gSpecialVar_0x8004, code);
}

/* the server's answer - VAR_RESULT TRUE yes; gStringVar4 why not */
static void Task_WaitReply(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    char text[100];
    int r = TandemNet_Reply(text, sizeof(text));

    if (r == 0 && ++tTimer < REPLY_WAIT)
        return;
    if (r == 0)
        snprintf(text, sizeof(text), "no answer from the server");
    gSpecialVar_Result = r == 1;
    if (r != 1)
        Explain("", text);
    ScriptContext_Enable();
    DestroyTask(taskId);
}

void Tandem_WaitReply(void)
{
    CreateTask(Task_WaitReply, 80);
}

/* signed in on this PC: does the server have a different save, to load after a restart? VAR_RESULT TRUE then. Waits
 * (a moment) for the server's save state, which comes right after signing in */
static void Task_WaitServerSave(u8 taskId)
{
    s16 *data = gTasks[taskId].data;
    TandemServerSave srv;

    TandemNet_GetServerSave(&srv);
    if (srv.kind != 2 && ++tTimer < 5 * 60)
        return;
    gSpecialVar_Result = srv.kind == 2 && TandemSave_ServerHasOther();
    ScriptContext_Enable();
    DestroyTask(taskId);
}

void Tandem_CheckServerSave(void)
{
    CreateTask(Task_WaitServerSave, 80);
}

void Tandem_RestartGame(void)
{
    Platform_RestartGame();
}

#undef tTimer

/* ── while playing ────────────────────────────────────────────────────── */

/* the host's clock came or went (T7): the day/night colours follow at once, not at the next minute's update
 * (OverworldBasic) - called every overworld frame from tandem_link.c */
void TandemOnline_ClockUpdate(void)
{
    static bool8 sHadClock;
    long long delta;
    int zone;
    bool8 has = TandemNet_HostClock(&delta, &zone);

    if (has != sHadClock)
    {
        sHadClock = has;
        RtcCalcLocalTime();
        gTimeUpdateCounter = 1;
    }
}

/* the game I was in ended (its host left, or the connection broke): told when the player is free (tandem_link.c) */
bool8 TandemOnline_TakeEndedNotice(void)
{
    char text[100];

    if (!TandemNet_TakeRoomEnded(text, sizeof(text)))
        return FALSE;
    Explain("The online game ended: ", text);
    return TRUE;
}
