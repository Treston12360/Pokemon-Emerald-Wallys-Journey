/*
 * See-through (part of voxel_gl.c, which includes it twice: its tables, then its drawing).
 *
 * Brennan 2026-12-29 16:50, with a picture of another game where the tree in front of the player is faint and he
 * shows through it: "whenever walking some trees cover NPCs and your character because of 3D if you walk behind a
 * building or trees, anything that covers your character make it shaded through ... some NPCs are covered and you
 * cannot see them when they are behind trees or even tall grass so you cannot find them."
 *
 * How it works. The picture is drawn as always (A). When someone in it is covered, the part of the picture round
 * them is drawn once more into a target of its own (B) with what stands in front of them left out, and B is laid over
 * A at SEE_STRENGTH: where nothing was left out the two are the same picture, so only what covers people turns faint.
 *
 *  - Who is covered: the upper part of every person's card (SEE_FROM of the way up to the top - legs in grass or
 *    behind a counter are as the 2D game has them; the player's whole card out of doors) is asked of the graphics card each game frame, against the
 *    finished ground, trees and models and before any person is drawn: how many of its pixels show (an occlusion
 *    query), and how many it has. The answer comes a frame or two later and starts or ends a short fade.
 *  - What is left out: a tree or a building goes whole, as the tree in his picture - every one a line from the
 *    person's card to the camera runs through (SeeCover; voxel_tree.c and voxel_building.c note which vertices are
 *    whose). Anything else - a cliff, a bridge, long grass, a bush, a sign - only in a soft round window about the
 *    person (the world shader's seeCut): the ground of a whole mountain must not vanish.
 *  - With nobody covered nothing more is drawn: the picture is as before, pixel for pixel.
 *
 * Emerald 3DS (ctr_voxel.c, "GPU_LESS selects only the player's pixels hidden by terrain") draws a pale blue outline of
 * the player alone over what hides them; his picture is of the cover itself turning faint, with the person in full
 * colour, and he asks for the other people too - so this is ours, not a port.
 *
 * Not in battles, on Sky Pillar's top (space) or while the camera swoops. A trainer hidden as a tree or a rock is not
 * drawn as a person until they jump out, so they are never given away; nor is anyone the game keeps invisible.
 * "seethrough=0" in WallysJourney.cfg or WJPC_SEE_OFF=1: off. Test aids: WJPC_SEE_K=x (strength), WJPC_SEE_LOG=1.
 */

#ifndef VOXEL_SEE_TREES_DONE   /* (included twice: first the tables a map's mesh keeps, then the drawing) */
#define VOXEL_SEE_TREES_DONE

#define SEE_STRENGTH 0.55f       /* how much of what is behind shows through a tree or a building */
#define SEE_WINDOW 0.72f         /* and through the middle of a window */
#define SEE_PERSON 0.92f         /* and how much of the person */
#define SEE_FROM 0.30f           /* the part of an NPC's card asked about begins this far up it */
#define SEE_COVERED 0.68f        /* less of it in sight than this: covered */
#define SEE_CLEAR 0.82f          /* more than this: in sight again */
#define SEE_COVERED_YOU 0.80f    /* the same for the player's whole card, out of doors (a fence before the legs: no) */
#define SEE_CLEAR_YOU 0.90f
#define SEE_IN_SECONDS 0.16f
#define SEE_OUT_SECONDS 0.28f
#define SEE_WINDOWS 16           /* (the shader's seeP) */
#define SEE_RX 1.9f              /* the window: half its width, and how far past the card it reaches up and down */
#define SEE_RY 1.3f
#define SEE_FOOT 0.03f           /* it begins this far over the feet: the ground before them stays */
#define SEE_PEOPLE 128
#define SEE_FADED 96
#define SEE_RING 4               /* game frames of questions on the way at once */
#define SEE_TURNS 4              /* what stands before an NPC is looked for every so many game frames */

typedef struct
{
    int x, y;                    /* whose: a tree's west cell and trunk row, a building's cell (a map's: from its corner) */
    unsigned first, count;       /* its run of the mesh */
    unsigned at;                 /* the same vertices in `v` */
    float lo[3], hi[3];          /* the box round it, in the mesh's frame */
} SeeRun;

typedef struct
{
    SeeRun *t;
    unsigned n, cap;
    VoxelVertex *v;              /* a copy of their own vertices, for the lines of sight and the faint tree or building */
    unsigned vn, vcap;
} SeeRuns;

static void SeeRuns_Clear(SeeRuns *s)
{
    s->n = s->vn = 0;
}

static void SeeRuns_Free(SeeRuns *s)
{
    free(s->t);
    free(s->v);
    memset(s, 0, sizeof(*s));
}

static void SeeRuns_Add(SeeRuns *s, int x, int y, unsigned first, unsigned count)
{
    if (s->n == s->cap)
    {
        unsigned cap = s->cap ? s->cap * 2 : 256;
        SeeRun *t = realloc(s->t, cap * sizeof(SeeRun));

        if (t == NULL)
            return;
        s->t = t;
        s->cap = cap;
    }
    s->t[s->n++] = (SeeRun){ .x = x, .y = y, .first = first, .count = count };
}

/* The trees' vertices copied out of the whole mesh's (`mesh`, `count` of them). */
static void SeeRuns_Copy(SeeRuns *s, const VoxelVertex *mesh, unsigned count)
{
    unsigned total = 0;

    for (unsigned i = 0; i < s->n; i++)
        total += s->t[i].first + s->t[i].count <= count ? s->t[i].count : 0;
    if (total > s->vcap)
    {
        VoxelVertex *v = realloc(s->v, total * sizeof(VoxelVertex));

        if (v == NULL)
        {
            s->n = s->vn = 0;
            return;
        }
        s->v = v;
        s->vcap = total;
    }
    s->vn = 0;
    for (unsigned i = 0; i < s->n; i++)
    {
        SeeRun *t = &s->t[i];

        if (t->first + t->count > count)
        {
            t->count = 0;
            continue;
        }
        t->at = s->vn;
        memcpy(s->v + s->vn, mesh + t->first, t->count * sizeof(VoxelVertex));
        s->vn += t->count;
        {
            const VoxelVertex *v = mesh + t->first;

            for (int c = 0; c < 3; c++)
                t->lo[c] = 1e9f, t->hi[c] = -1e9f;
            for (unsigned k = 0; k < t->count; k++)
            {
                const float p[3] = { v[k].x, v[k].y, v[k].z };

                for (int c = 0; c < 3; c++)
                {
                    t->lo[c] = fminf(t->lo[c], p[c]);
                    t->hi[c] = fmaxf(t->hi[c], p[c]);
                }
            }
        }
    }
}

/* the spans the tree pass noted while it laid a chunk (voxel_tree.h), moved to where the chunk's vertices went */
static void SeeRuns_AddSpans(SeeRuns *s, unsigned chunkFirst, unsigned meshFirst, int x0, int y0)
{
    unsigned n;
    const VoxelTreeSpan *span = VoxelTree_Spans(&n);

    for (unsigned i = 0; i < n; i++)
        if (span[i].first >= chunkFirst)
            SeeRuns_Add(s, span[i].x - x0, span[i].y - y0, span[i].first - chunkFirst + meshFirst, span[i].count);
}

/* A model that goes whole: a building (three cells across or more, two deep, a person's height), not a bridge or a
 * road many cells long. Indoors only a big machine or a shelf, never a wall across the room. */
static bool SeeWholeModel(float w, float d, float top, bool indoor)
{
    if (indoor)
        return w >= 2.0f && w <= 6.0f && d >= 1.0f && d <= 5.0f && top >= 1.2f;
    return w >= 3.0f && w <= 18.0f && d >= 2.0f && d <= 17.0f && top >= 1.4f;
}

/* the buildings the model pass noted while it laid a chunk (voxel_building.h), as SeeRuns_AddSpans */
static void SeeRuns_AddBuildings(SeeRuns *s, unsigned chunkFirst, unsigned meshFirst, int x0, int y0, bool indoor)
{
    unsigned n;
    const VoxelBuildingSpan *span = VoxelBuildings_Spans(&n);

    for (unsigned i = 0; i < n; i++)
        if (span[i].first >= chunkFirst && SeeWholeModel(span[i].w, span[i].d, span[i].top, indoor))
            SeeRuns_Add(s, span[i].x - x0, span[i].y - y0, span[i].first - chunkFirst + meshFirst, span[i].count);
}

/* the runs of `all` (of the whole model mesh `v`) in the mesh that holds only its faces of one kind (FacesOfKind) */
static void SeeRuns_OfKind(const SeeRuns *all, const VoxelVertex *v, unsigned count, int kind, SeeRuns *out)
{
    unsigned n = 0, r = 0, open = ~0u;

    SeeRuns_Clear(out);
    for (unsigned t = 0; t + 2 < count && all->n != 0; t += 3)
    {
        if (FaceKind(&v[t]) != kind)
            continue;
        while (r < all->n && t >= all->t[r].first + all->t[r].count)
            r++;
        if (r < all->n && t >= all->t[r].first)
        {
            if (open != r)
            {
                SeeRuns_Add(out, all->t[r].x, all->t[r].y, n, 0);
                open = r;
            }
            if (out->n != 0)
                out->t[out->n - 1].count += 3;
        }
        n += 3;
    }
}

#else // ---------------------------------------------------------------------

enum { SEE_TREE, SEE_MODEL };

typedef void (APIENTRY *PFN_wj_see_GenQueries)(GLsizei, GLuint *);
typedef void (APIENTRY *PFN_wj_see_BeginQuery)(GLenum, GLuint);
typedef void (APIENTRY *PFN_wj_see_EndQuery)(GLenum);
typedef void (APIENTRY *PFN_wj_see_GetQueryObjectuiv)(GLuint, GLenum, GLuint *);
typedef void (APIENTRY *PFN_wj_see_ColorMask)(GLboolean, GLboolean, GLboolean, GLboolean);
typedef void (APIENTRY *PFN_wj_see_BlendEquation)(GLenum);
static PFN_wj_see_GenQueries see_glGenQueries;
static PFN_wj_see_BeginQuery see_glBeginQuery;
static PFN_wj_see_EndQuery see_glEndQuery;
static PFN_wj_see_GetQueryObjectuiv see_glGetQueryObjectuiv;
static PFN_wj_see_ColorMask see_glColorMask;
static PFN_wj_see_BlendEquation see_glBlendEquation;
#define SEE_GL_SAMPLES_PASSED 0x8914
#define SEE_GL_QUERY_RESULT 0x8866
#define SEE_GL_QUERY_RESULT_AVAILABLE 0x8867

typedef struct
{
    uint32_t key;
    bool used, covered, whole;   /* whole: asked about all of its card (the player, out of doors) */
    float shown;                 /* the share of the card in sight, the last answer */
    float k;                     /* 0..1, the fade */
    uint32_t seen;               /* the game frame it was last among the people */
} SeePerson;

typedef struct
{
    int kind, x, y;              /* the tree or building, in the current map's cells */
    float k;
    uint32_t want;               /* the game frame it was last in someone's way */
} SeeFaded;

typedef struct
{
    GLuint q[SEE_PEOPLE][2];     /* what shows; all of it */
    uint32_t key[SEE_PEOPLE];
    unsigned n;
    bool made, pending;
} SeeAsk;

/* one person's card this draw */
typedef struct
{
    float ax, ay, az, bx, bz, h; /* bottom left, bottom right, height */
    float px, pz;                /* the middle of its foot */
    unsigned first;              /* its vertices in sSeeVerts */
    SeePerson *who;
} SeeCard;

static int sSeeState = -1;       /* 1: can be used, 0: this graphics driver can not */
static bool sSeeWanted = true;   /* the cfg's "seethrough" */
static SeePerson sSeePeople[SEE_PEOPLE];
static SeeFaded sSeeFaded[SEE_FADED];
static unsigned sSeeFadedCount;
static SeeAsk sSeeAsk[SEE_RING];
static unsigned sSeeAskNext;
static bool sSeeAskDue;          /* a new game frame's people: ask once about them */
static const VoxelVertex *sSeeVerts; /* the people's vertices this draw is made with */
static SeeCard sSeeCards[SEE_PEOPLE];
static unsigned sSeeCardCount;
static float sSeeRightX, sSeeRightZ; /* the cards' right, along the ground, unit length */
static Uint64 sSeeClock;
static SeeRuns sDisguiseSee;    /* the cuttable trees and trees a trainer hides as, this frame */
static GLuint sSeeFbo, sSeeTex, sSeeDepth;
static int sSeeTexW, sSeeTexH, sSeeX0, sSeeY0, sSeeX1, sSeeY1;
static GLuint sSeeMaskProg, sSeeLayProg, sSeeQuadVbo;
static GLint sSeeM_mvp, sSeeM_tex, sSeeM_window, sSeeM_foot, sSeeL_rect, sSeeL_size, sSeeL_tex;
static Mesh sSeeAskMesh, sSeeMaskMesh, sSeeWindowMesh;
static VoxelVertex *sSeeScratch;
static unsigned sSeeScratchCap;
static GLint sUniSeeN, sUniSeeP, sUniSeeT, sUniSeeR;
static float sSeeP[SEE_WINDOWS * 4];
static unsigned sSeeWindows;
static float sSeeWindowK[SEE_WINDOWS];

void Voxel3D_SetSeeThrough(bool on)
{
    sSeeWanted = on;
}

/* (test aid WJPC_SEE_LOG=1: to stderr) */
#define SeeSay(...) (fprintf(stderr, __VA_ARGS__), fputc('\n', stderr))
static bool SeeLog(void)
{
    static int sLog = -1;

    if (sLog < 0)
        sLog = getenv("WJPC_SEE_LOG") != NULL;
    return sLog != 0;
}

static float SeeStrength(void)
{
    static float sK = -1.0f;

    if (sK < 0.0f)
        sK = getenv("WJPC_SEE_K") ? (float)atof(getenv("WJPC_SEE_K")) : SEE_STRENGTH;
    return sK;
}

static float SeeWindowStrength(void)
{
    static float sK = -1.0f;

    if (sK < 0.0f)
        sK = getenv("WJPC_SEE_WINDOW") ? (float)atof(getenv("WJPC_SEE_WINDOW")) : SEE_WINDOW;
    return sK;
}

static float SeePersonStrength(void)
{
    static float sK = -1.0f;

    if (sK < 0.0f)
        sK = getenv("WJPC_SEE_PERSON") ? (float)atof(getenv("WJPC_SEE_PERSON")) : SEE_PERSON;
    return sK;
}

static VoxelVertex *SeeScratch(unsigned count)
{
    if (count > sSeeScratchCap)
    {
        VoxelVertex *v = realloc(sSeeScratch, count * sizeof(VoxelVertex));

        if (v == NULL)
            return NULL;
        sSeeScratch = v;
        sSeeScratchCap = count;
    }
    return sSeeScratch;
}

static GLuint SeeProgram(const char *vsrc, const char *fsrc)
{
    GLuint vs = Compile(GL_VERTEX_SHADER, vsrc), fs = Compile(GL_FRAGMENT_SHADER, fsrc), prog;
    GLint ok = 0;

    if (vs == 0 || fs == 0)
        return 0;
    prog = wj_glCreateProgram();
    wj_glAttachShader(prog, vs);
    wj_glAttachShader(prog, fs);
    wj_glBindAttribLocation(prog, 0, "pos");
    wj_glBindAttribLocation(prog, 1, "uv");
    wj_glBindAttribLocation(prog, 2, "shade");
    wj_glLinkProgram(prog);
    wj_glGetProgramiv(prog, GL_LINK_STATUS, &ok);
    return ok ? prog : 0;
}

/* The functions and programs it needs; without them the picture is as before. */
static bool SeeInit(void)
{
    /* how faint, per pixel, into B's alpha: a faint tree's own leaves (its card's drawing), or the soft window
     * (uv: -1..1 across it; shade: how high over the feet) */
    static const char *maskVs =
        "#version 120\nattribute vec3 pos;\nattribute vec2 uv;\nattribute float shade;\nuniform mat4 mvp;\n"
        "varying vec2 vUv;\nvarying float vShade;\n"
        "void main() { vUv = uv; vShade = shade; gl_Position = mvp * vec4(pos, 1.0); }\n";
    static const char *maskFs =
        "#version 120\nuniform sampler2D tex;\nuniform float window, foot;\nvarying vec2 vUv;\nvarying float vShade;\n"
        "void main() {\n"
        "  if (window > 0.0) {\n"
        "    float r = length(vUv);\n"
        "    gl_FragColor = vec4(0.0, 0.0, 0.0, window * (1.0 - smoothstep(0.45, 0.98, r)) * smoothstep(foot, foot + 0.3, vShade));\n"
        "    return;\n"
        "  }\n"
        "  if (window > -0.5 && texture2D(tex, vec2(vUv.x, 1.0 - vUv.y)).a < 0.5) discard;\n" /* (-1: a plain shape) */
        "  gl_FragColor = vec4(0.0, 0.0, 0.0, vShade);\n"
        "}\n";
    static const char *layVs =
        "#version 120\nattribute vec3 pos;\nuniform vec4 rect;\nuniform vec2 size;\nvarying vec2 vUv;\n"
        "void main() { vUv = pos.xy * size; gl_Position = vec4(mix(rect.xy, rect.zw, pos.xy), 0.0, 1.0); }\n";
    static const char *layFs =
        "#version 120\nuniform sampler2D tex;\nvarying vec2 vUv;\nvoid main() { gl_FragColor = texture2D(tex, vUv); }\n";
    static const VoxelVertex quad[6] = {{0, 0, 0}, {1, 0, 0}, {1, 1, 0}, {0, 0, 0}, {1, 1, 0}, {0, 1, 0}};

    if (sSeeState >= 0)
        return sSeeState != 0;
    sSeeState = 0;
#define SEE_FN(name) \
    if ((see_gl##name = (PFN_wj_see_##name)SDL_GL_GetProcAddress("gl" #name)) == NULL) \
    { \
        Voxel3D_Log("[3D] see-through not available (gl" #name ")"); \
        return false; \
    }
    SEE_FN(GenQueries)
    SEE_FN(BeginQuery)
    SEE_FN(EndQuery)
    SEE_FN(GetQueryObjectuiv)
    SEE_FN(ColorMask)
    SEE_FN(BlendEquation)
#undef SEE_FN
    sSeeMaskProg = SeeProgram(maskVs, maskFs);
    sSeeLayProg = SeeProgram(layVs, layFs);
    if (sSeeMaskProg == 0 || sSeeLayProg == 0)
    {
        Voxel3D_Log("[3D] see-through not available (its shaders)");
        return false;
    }
    sSeeM_mvp = wj_glGetUniformLocation(sSeeMaskProg, "mvp");
    sSeeM_tex = wj_glGetUniformLocation(sSeeMaskProg, "tex");
    sSeeM_window = wj_glGetUniformLocation(sSeeMaskProg, "window");
    sSeeM_foot = wj_glGetUniformLocation(sSeeMaskProg, "foot");
    sSeeL_rect = wj_glGetUniformLocation(sSeeLayProg, "rect");
    sSeeL_size = wj_glGetUniformLocation(sSeeLayProg, "size");
    sSeeL_tex = wj_glGetUniformLocation(sSeeLayProg, "tex");
    sUniSeeN = wj_glGetUniformLocation(sProgram, "seeN");
    sUniSeeP = wj_glGetUniformLocation(sProgram, "seeP");
    sUniSeeT = wj_glGetUniformLocation(sProgram, "seeT");
    sUniSeeR = wj_glGetUniformLocation(sProgram, "seeR");
    wj_glGenBuffers(1, &sSeeQuadVbo);
    wj_glBindBuffer(GL_ARRAY_BUFFER, sSeeQuadVbo);
    wj_glBufferData(GL_ARRAY_BUFFER, sizeof(quad), quad, GL_STATIC_DRAW);
    sSeeState = 1;
    return true;
}

/* everything moved by (dx, dz) (a crossing into another map: the new map's cells) */
static void SeeShift(int dx, int dz)
{
    for (unsigned i = 0; i < sSeeFadedCount; i++)
    {
        sSeeFaded[i].x += dx;
        sSeeFaded[i].y += dz;
    }
}

static uint32_t sSeeFresh;       /* the game frame everything was last forgotten */

/* a warp, a battle: nobody covered, nothing faint */
static void SeeForget(void)
{
    sSeeFresh = sFrame;
    memset(sSeePeople, 0, sizeof(sSeePeople));
    sSeeFadedCount = 0;
    sSeeWindows = 0;
}

static SeePerson *SeePersonOf(uint32_t key)
{
    SeePerson *oldest = NULL;

    for (unsigned i = 0; i < SEE_PEOPLE; i++)
        if (sSeePeople[i].used && sSeePeople[i].key == key)
            return &sSeePeople[i];
    for (unsigned i = 0; i < SEE_PEOPLE; i++)
        if (!sSeePeople[i].used)
        {
            oldest = &sSeePeople[i];
            break;
        }
        else if (oldest == NULL || sSeePeople[i].seen < oldest->seen)
            oldest = &sSeePeople[i];
    *oldest = (SeePerson){ .key = key, .used = true, .shown = 1.0f };
    return oldest;
}

static bool SeeSettle(void)
{
    static int sOn = -1;

    if (sOn < 0)
        sOn = getenv("WJPC_SEE_SETTLE") != NULL;   /* (test aid: SeeBusy) */
    return sOn != 0;
}

/* The answers that have come back: how much of each person showed. */
static void SeeAnswers(void)
{
    for (unsigned r = 0; r < SEE_RING; r++)
    {
        SeeAsk *a = &sSeeAsk[(sSeeAskNext + r) % SEE_RING]; /* oldest first */
        GLuint ready = 0;

        if (!a->pending)
            continue;
        if (a->n != 0)
            see_glGetQueryObjectuiv(a->q[a->n - 1][1], SEE_GL_QUERY_RESULT_AVAILABLE, &ready);
        if (a->n != 0 && !ready && !SeeSettle())
            return;
        for (unsigned i = 0; i < a->n; i++)
        {
            GLuint shows = 0, all = 0;
            SeePerson *p = NULL;

            see_glGetQueryObjectuiv(a->q[i][0], SEE_GL_QUERY_RESULT, &shows);
            see_glGetQueryObjectuiv(a->q[i][1], SEE_GL_QUERY_RESULT, &all);
            for (unsigned k = 0; k < SEE_PEOPLE; k++)
                if (sSeePeople[k].used && sSeePeople[k].key == a->key[i])
                    p = &sSeePeople[k];
            if (p == NULL)
                continue;
            /* (hardly on the screen: nothing to say) */
            p->shown = all < 24 ? 1.0f : (float)shows / (float)all;
            if (SeeLog() && p->whole && (sFrame % 5) == 0)
                SeeSay("[see] frame %u the player shows %u of %u pixels (%.2f)", sFrame, shows, all, p->shown);
            if (p->covered ? p->shown > (p->whole ? SEE_CLEAR_YOU : SEE_CLEAR)
                           : p->shown < (p->whole ? SEE_COVERED_YOU : SEE_COVERED))
            {
                p->covered = !p->covered;
                if (SeeLog())
                    SeeSay("[see] frame %u person %08x %s (%u of %u pixels)", sFrame, p->key,
                                p->covered ? "covered" : "in sight", shows, all);
            }
        }
        a->pending = false;
    }
}

/* This draw's people, where their cards stand (`sSeeVerts`). */
static void SeeCardsNow(void)
{
    const VoxelPersonCard *people;
    unsigned n = VoxelEntities_People(&people);

    sSeeCardCount = 0;
    if (sSeeVerts == NULL)
        return;
    for (unsigned i = 0; i < n && sSeeCardCount < SEE_PEOPLE; i++)
    {
        const VoxelVertex *v = &sSeeVerts[people[i].first];
        SeeCard *c = &sSeeCards[sSeeCardCount];
        float rx, rz, len;

        if (people[i].first + 6 > sSpriteMesh.count)
            continue;
        rx = v[1].x - v[0].x;
        rz = v[1].z - v[0].z;
        len = sqrtf(rx * rx + rz * rz);
        c->h = v[2].y - v[1].y;
        if (len < 0.01f || c->h < 0.05f)
            continue;
        sSeeRightX = rx / len;
        sSeeRightZ = rz / len;
        c->ax = v[0].x;
        c->ay = v[0].y;
        c->az = v[0].z;
        c->bx = v[1].x;
        c->bz = v[1].z;
        c->px = (v[0].x + v[1].x) * 0.5f;
        c->pz = (v[0].z + v[1].z) * 0.5f;
        c->first = people[i].first;
        c->who = SeePersonOf(people[i].key);
        c->who->seen = sFrame;
        sSeeCardCount++;
    }
}

/* Asked with the ground, trees and models drawn and no person yet: how much of each person will show. */
static void SeeAskNow(bool indoor)
{
    SeeAsk *a = &sSeeAsk[sSeeAskNext];
    const VoxelPersonCard *people;
    unsigned n = VoxelEntities_People(&people), asked = 0;
    VoxelVertex *v;

    if (!sSeeAskDue)
        return;
    sSeeAskDue = false;
    if (a->pending || n == 0 || sSeeVerts == NULL || (v = SeeScratch(n * 6)) == NULL)
        return; /* (the graphics card is behind: asked next game frame) */
    if (!a->made)
    {
        see_glGenQueries(SEE_PEOPLE * 2, &a->q[0][0]);
        a->made = true;
    }
    for (unsigned i = 0; i < n && asked < SEE_PEOPLE; i++)
    {
        const VoxelVertex *c = &sSeeVerts[people[i].first];
        const bool whole = people[i].player && !indoor;
        const float from = whole ? 0.0f : SEE_FROM;

        if (people[i].first + 6 > sSpriteMesh.count)
            continue;
        SeePersonOf(people[i].key)->whole = whole;
        memcpy(&v[asked * 6], c, 6 * sizeof(VoxelVertex));
        /* the foot of the asked part, SEE_FROM of the way up: vertices 0, 1, 3 are the card's foot, 5, 2, 4 its top */
        for (int k = 0; k < 3; k++)
        {
            const VoxelVertex *lo = &c[k == 0 ? 0 : k == 1 ? 1 : 3], *hi = &c[k == 1 ? 2 : 5];
            VoxelVertex *d = &v[asked * 6 + (k == 0 ? 0 : k == 1 ? 1 : 3)];

            d->x = lo->x + (hi->x - lo->x) * from;
            d->y = lo->y + (hi->y - lo->y) * from;
            d->z = lo->z + (hi->z - lo->z) * from;
            d->v = lo->v + (hi->v - lo->v) * from;
        }
        a->key[asked++] = people[i].key;
    }
    a->n = asked;
    if (asked == 0)
        return;
    MeshSet(&sSeeAskMesh, v, asked * 6, GL_STREAM_DRAW);
    see_glColorMask(GL_FALSE, GL_FALSE, GL_FALSE, GL_FALSE);
    wj_glDepthMask(GL_FALSE);
    wj_glUniform1f(sUniMode, 0.0f);
    wj_glBindTexture(GL_TEXTURE_2D, sSpriteTex);
    wj_glUniform3f(sUniOrigin, 0, 0, 0);
    wj_glBindBuffer(GL_ARRAY_BUFFER, sSeeAskMesh.vbo);
    wj_glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, sizeof(VoxelVertex), (void *)offsetof(VoxelVertex, x));
    wj_glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, sizeof(VoxelVertex), (void *)offsetof(VoxelVertex, u));
    wj_glVertexAttribPointer(2, 1, GL_FLOAT, GL_FALSE, sizeof(VoxelVertex), (void *)offsetof(VoxelVertex, shade));
    for (int all = 0; all < 2; all++)
    {
        wj_glDepthFunc(all ? 0x0207 /* GL_ALWAYS */ : GL_LEQUAL);
        for (unsigned i = 0; i < asked; i++)
        {
            see_glBeginQuery(SEE_GL_SAMPLES_PASSED, a->q[i][all]);
            wj_glDrawArrays(GL_TRIANGLES, (GLint)(i * 6), 6);
            see_glEndQuery(SEE_GL_SAMPLES_PASSED);
        }
    }
    wj_glDepthFunc(GL_LEQUAL);
    wj_glDepthMask(GL_TRUE);
    see_glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE);
    a->pending = true;
    sSeeAskNext = (sSeeAskNext + 1) % SEE_RING;
}

/* does the line from `s` to the camera's eye (s + d) pass through one of these triangles (a tree's: its drawing)? */
static bool SeeLineHits(const VoxelVertex *v, unsigned count, float ox, float oy, float oz, const float s[3], const float d[3],
                        bool drawing)
{
    for (unsigned i = 0; i + 2 < count; i += 3)
    {
        const VoxelVertex *a = &v[i], *b = &v[i + 1], *c = &v[i + 2];
        float e1[3] = { b->x - a->x, b->y - a->y, b->z - a->z }, e2[3] = { c->x - a->x, c->y - a->y, c->z - a->z };
        float p[3] = { d[1] * e2[2] - d[2] * e2[1], d[2] * e2[0] - d[0] * e2[2], d[0] * e2[1] - d[1] * e2[0] };
        float det = e1[0] * p[0] + e1[1] * p[1] + e1[2] * p[2], inv, u, w, t;
        float o[3] = { s[0] - ox - a->x, s[1] - oy - a->y, s[2] - oz - a->z }, q[3];

        if (fabsf(det) < 1e-7f)
            continue;
        inv = 1.0f / det;
        u = (o[0] * p[0] + o[1] * p[1] + o[2] * p[2]) * inv;
        if (u < 0.0f || u > 1.0f)
            continue;
        q[0] = o[1] * e1[2] - o[2] * e1[1];
        q[1] = o[2] * e1[0] - o[0] * e1[2];
        q[2] = o[0] * e1[1] - o[1] * e1[0];
        w = (d[0] * q[0] + d[1] * q[1] + d[2] * q[2]) * inv;
        if (w < 0.0f || u + w > 1.0f)
            continue;
        t = (e2[0] * q[0] + e2[1] * q[1] + e2[2] * q[2]) * inv;
        if (t > 0.002f && t < 1.0f
         && (!drawing || VoxelTree_CardOpaque(a->u + (b->u - a->u) * u + (c->u - a->u) * w,
                                              a->v + (b->v - a->v) * u + (c->v - a->v) * w)))
            return true;
    }
    return false;
}

/* does the line from the person's middle to the eye come within a tile of the box? */
static bool SeeNearBox(const float lo[3], const float hi[3], float ox, float oy, float oz, const SeeCard *c)
{
    const float s[3] = { c->px - ox, c->ay + c->h * 0.5f - oy, c->pz - oz };
    const float e[3] = { sTestCamEye[0] - ox, sTestCamEye[1] - oy, sTestCamEye[2] - oz };
    float t0 = 0.0f, t1 = 1.0f;

    for (int k = 0; k < 3; k++)
    {
        float d = e[k] - s[k], a = lo[k] - 1.0f - s[k], b = hi[k] + 1.0f - s[k];

        if (fabsf(d) < 1e-6f)
        {
            if (a > 0.0f || b < 0.0f)
                return false;
            continue;
        }
        a /= d;
        b /= d;
        t0 = fmaxf(t0, fminf(a, b));
        t1 = fminf(t1, fmaxf(a, b));
    }
    return t0 <= t1;
}

static SeeFaded *SeeFadedAt(int kind, int x, int y)
{
    for (unsigned i = 0; i < sSeeFadedCount; i++)
        if (sSeeFaded[i].x == x && sSeeFaded[i].y == y && sSeeFaded[i].kind == kind)
            return &sSeeFaded[i];
    return NULL;
}

static bool SeeIsFaded(int kind, int x, int y, float *k)
{
    const SeeFaded *f = SeeFadedAt(kind, x, y);

    if (f == NULL)
        return false;
    *k = f->k;
    return true;
}

/* which cell a big model drawn from its own mesh is known by */
static void SeeStaticCell(const InstanceMesh *m, const VoxelStaticDraw *d, int *x, int *y)
{
    *x = (int)floorf(d->x + 0.5f) + m->originX;
    *y = (int)floorf(d->z + 0.5f) + m->originY;
}

static bool SeeStaticFaded(const InstanceMesh *m, const VoxelStaticDraw *d, float *k)
{
    int x, y;

    SeeStaticCell(m, d, &x, &y);
    return SeeIsFaded(SEE_MODEL, x, y, k);
}

#define SEE_SAMPLES 12
/* which of a person's 12 points (three across, four up, on the part of them that is asked about) these triangles hide
 * from the camera */
static unsigned SeeHidden(const SeeCard *c, const VoxelVertex *v, unsigned count, float ox, float oy, float oz, bool drawing,
                          unsigned got)
{
    /* (a person's drawing fills about two thirds of the card's height; an NPC's legs are not asked about - SEE_FROM) */
    static const float across[3] = { 0.34f, 0.5f, 0.66f }, upYou[4] = { 0.10f, 0.26f, 0.42f, 0.58f }, upNpc[4] = { 0.34f, 0.44f, 0.54f, 0.64f };
    const float *up = c->who->whole ? upYou : upNpc;

    for (int k = 0; k < SEE_SAMPLES; k++)
    {
        float u = across[k % 3], w = up[k / 3];
        float p[3] = { c->ax + (c->bx - c->ax) * u, c->ay + c->h * w, c->az + (c->bz - c->az) * u };
        float d[3] = { sTestCamEye[0] - p[0], sTestCamEye[1] - p[1], sTestCamEye[2] - p[2] };

        if (!(got & (1u << k)) && SeeLineHits(v, count, ox, oy, oz, p, d, drawing))
            got |= 1u << k;
        /* (a building: two points are enough to know) */
        if (!drawing && (got & (got - 1)) != 0)
            break;
    }
    return got;
}

/* a tree or building hides these of a person's points: it is to be faint */
static void SeeWant(const SeeCard *c, int kind, int x, int y, unsigned mask)
{
    SeeFaded *f = SeeFadedAt(kind, x, y);
    int hits = 0;

    for (unsigned m = mask; m != 0; m &= m - 1)
        hits++;
    if (SeeLog() && hits != 0 && (sFrame % 5) == 0)
        SeeSay("[see] person %08x at %.2f,%.2f,%.2f: %s %d,%d hides %03x (%d)", c->who->key, c->px, c->ay, c->pz,
               kind == SEE_TREE ? "tree" : "building", x, y, mask, hits);
    /* (a leaf's tip over an arm is no cover; once faint, it stays so until it is out of the way) */
    if (hits < (f != NULL ? 1 : 2))
        return;
    if (f == NULL)
    {
        if (sSeeFadedCount == SEE_FADED)
            return;
        f = &sSeeFaded[sSeeFadedCount++];
        *f = (SeeFaded){ kind, x, y, 0.0f, 0 };
    }
    f->want = sFrame;
}

/* The trees or buildings of `s` (drawn at ox, oz) between this person and the camera. */
static void SeeCover(const SeeRuns *s, int kind, int ox, int oz, const SeeCard *c)
{
    struct { int x, y; unsigned mask; } got[48];
    unsigned n = 0;

    for (unsigned i = 0; i < s->n; i++)
    {
        const SeeRun *t = &s->t[i];
        const int x = t->x + ox, y = t->y + oz;
        unsigned g;

        if (t->count == 0 || !SeeNearBox(t->lo, t->hi, (float)ox, 0.0f, (float)oz, c))
            continue;
        for (g = 0; g < n && (got[g].x != x || got[g].y != y); g++)
            ;
        if (g == n)
        {
            if (n == sizeof(got) / sizeof(got[0]))
                continue;
            got[n].x = x;
            got[n].y = y;
            got[n++].mask = 0;
        }
        got[g].mask = SeeHidden(c, s->v + t->at, t->count, (float)ox, 0.0f, (float)oz, kind == SEE_TREE, got[g].mask);
    }
    for (unsigned g = 0; g < n; g++)
        SeeWant(c, kind, got[g].x, got[g].y, got[g].mask);
}

static bool SeeStaticVertices(const VoxelStaticDraw *d, const VoxelVertex **v, unsigned *count)
{
    float ox, oy, su, sv;

    return VoxelBuildings_StaticModel(d->pageModel, v, count, &ox, &oy, &su, &sv);
}

/* The same for the big models drawn from their own mesh. */
static void SeeCoverStatics(const InstanceMesh *m, bool indoor, const SeeCard *c)
{
    for (unsigned i = 0; i < m->staticCount; i++)
    {
        const VoxelStaticDraw *d = &m->statics[i];
        const float lo[3] = { 0.0f, 0.0f, 0.0f }, hi[3] = { d->w, d->top, d->d };
        const float ox = d->x + (float)m->originX, oy = d->y, oz = d->z + (float)m->originY;
        const VoxelVertex *v;
        unsigned count;
        int x, y;

        if (!SeeWholeModel(d->w, d->d, d->top, indoor) || !SeeNearBox(lo, hi, ox, oy, oz, c)
         || !SeeStaticVertices(d, &v, &count))
            continue;
        SeeStaticCell(m, d, &x, &y);
        SeeWant(c, SEE_MODEL, x, y, SeeHidden(c, v, count, ox, oy, oz, false, 0));
    }
}

/* Every faint tree's and building's vertices, a run at a time. */
typedef void (*SeeVisit)(int kind, const VoxelVertex *v, unsigned count, float ox, float oy, float oz, float k, void *ctx);
static void SeeEachRun(const SeeRuns *s, int kind, int ox, int oz, SeeVisit visit, void *ctx)
{
    float k;

    for (unsigned i = 0; i < s->n; i++)
        if (s->t[i].count != 0 && SeeIsFaded(kind, s->t[i].x + ox, s->t[i].y + oz, &k))
            visit(kind, s->v + s->t[i].at, s->t[i].count, (float)ox, 0.0f, (float)oz, k, ctx);
}

static void SeeEachFaint(SeeVisit visit, void *ctx)
{
    if (sSeeFadedCount == 0)
        return;
    for (int i = 0; i < MAX_INSTANCES; i++)
    {
        const InstanceMesh *m = &sInstanceMeshes[i];

        if (!m->used || !m->shown)
            continue;
        SeeEachRun(&m->see, SEE_TREE, m->originX, m->originY, visit, ctx);
        SeeEachRun(&m->seeModels, SEE_MODEL, m->originX, m->originY, visit, ctx);
        for (unsigned j = 0; j < m->staticCount; j++)
        {
            const VoxelStaticDraw *d = &m->statics[j];
            const VoxelVertex *v;
            unsigned count;
            float k;

            if (SeeStaticFaded(m, d, &k) && SeeStaticVertices(d, &v, &count))
                visit(SEE_MODEL, v, count, d->x + (float)m->originX, d->y, d->z + (float)m->originY, k, ctx);
        }
    }
    SeeEachRun(&sBeltSee, SEE_TREE, sBeltShiftX, sBeltShiftZ, visit, ctx);
    SeeEachRun(&sDisguiseSee, SEE_TREE, 0, 0, visit, ctx);
}

/* The fades moved on by the time since the last draw, and this draw's windows. */
static void SeeAdvance(bool indoor)
{
    static uint32_t sCoverFrame;
    Uint64 now = SDL_GetPerformanceCounter();
    float dt = sSeeClock != 0 ? (float)((now - sSeeClock) / (double)SDL_GetPerformanceFrequency()) : 0.0f;
    unsigned keep = 0;

    sSeeClock = now;
    if (dt > 0.1f)
        dt = 0.1f;
    /* (the trees and buildings in the way: once a game frame) */
    if (sCoverFrame != sFrame)
    {
        unsigned covered = 0;

        sCoverFrame = sFrame;
        for (unsigned i = 0; i < sSeeCardCount; i++)
        {
            /* (the player every game frame, the others in turn: a crowd costs no more) */
            if (!sSeeCards[i].who->covered || (!sSeeCards[i].who->whole && (sSeeCards[i].who->key + sFrame) % SEE_TURNS != 0))
                continue;
            covered++;
            for (int m = 0; m < MAX_INSTANCES; m++)
            {
                const InstanceMesh *map = &sInstanceMeshes[m];

                if (!map->used || !map->shown)
                    continue;
                SeeCover(&map->see, SEE_TREE, map->originX, map->originY, &sSeeCards[i]);
                SeeCover(&map->seeModels, SEE_MODEL, map->originX, map->originY, &sSeeCards[i]);
                SeeCoverStatics(map, indoor, &sSeeCards[i]);
            }
            SeeCover(&sBeltSee, SEE_TREE, sBeltShiftX, sBeltShiftZ, &sSeeCards[i]);
            SeeCover(&sDisguiseSee, SEE_TREE, 0, 0, &sSeeCards[i]);
        }
        if (SeeLog())
        {
            if (covered != 0)
                SeeSay("[see] frame %u: what covers %u people found in %.3f ms", sFrame, covered,
                       (SDL_GetPerformanceCounter() - now) * 1000.0 / SDL_GetPerformanceFrequency());
            if (atoi(getenv("WJPC_SEE_LOG")) > 1 && (sFrame % 5) == 0)
                for (unsigned i = 0; i < sSeeCardCount; i++)
                    SeeSay("[see] frame %u person %08x at %.2f,%.2f,%.2f, card %.2f high, shows %.2f", sFrame, sSeeCards[i].who->key,
                           sSeeCards[i].px, sSeeCards[i].ay, sSeeCards[i].pz, sSeeCards[i].h, sSeeCards[i].who->shown);
        }
    }
    for (unsigned i = 0; i < sSeeFadedCount; i++)
    {
        SeeFaded f = sSeeFaded[i];

        const bool want = sFrame - f.want < SEE_TURNS;

        if (want)
            f.k = fminf(1.0f, f.k + dt / SEE_IN_SECONDS);
        else
            f.k -= dt / SEE_OUT_SECONDS;
        if (f.k > 0.0f || want)
            sSeeFaded[keep++] = f;
    }
    sSeeFadedCount = keep;
    sSeeWindows = 0;
    for (unsigned i = 0; i < SEE_PEOPLE; i++)
    {
        SeePerson *p = &sSeePeople[i];

        if (!p->used)
            continue;
        if (p->seen != sFrame)
        {
            /* (gone from the picture: forgotten at once, there is no card left to fade round) */
            p->used = false;
            continue;
        }
        p->k = p->covered ? fminf(1.0f, p->k + dt / SEE_IN_SECONDS) : fmaxf(0.0f, p->k - dt / SEE_OUT_SECONDS);
    }
    for (unsigned i = 0; i < sSeeCardCount && sSeeWindows < SEE_WINDOWS; i++)
    {
        const SeeCard *c = &sSeeCards[i];
        float *p = &sSeeP[sSeeWindows * 4];

        if (c->who->k <= 0.0f)
            continue;
        p[0] = c->px;
        p[1] = c->ay;
        p[2] = c->pz;
        p[3] = c->h;
        sSeeWindowK[sSeeWindows++] = c->who->k;
    }
}

/* (test aid WJPC_SEE_SETTLE=1, with WJPC_WINSHOT_SETTLE: a picture waits until the answers are in and no fade is under
 * way. With WJPC_QA_FAST the frames in which maps are laid are not drawn, so nobody has been asked about when the first one
 * is: five frames drawn in a row at the least, and SeeAnswers waits for the answers) */
static bool SeeBusy(void)
{
    static uint32_t sLast;
    static unsigned sRow;

    if (!SeeSettle())
        return false;
    sRow = sFrame - sLast <= 1 ? sRow + 1 : 1;
    sLast = sFrame;
    if (sRow < 5)
        return true;
    if (sFrame - sSeeFresh < 12)
        return true;
    /* (someone found covered in this very frame: neither their window nor what covers them is there yet) */
    {
        static uint32_t sAt;
        static unsigned sCovered;
        unsigned covered = 0;

        for (unsigned i = 0; i < sSeeCardCount; i++)
            covered += sSeeCards[i].who->covered ? sSeeCards[i].who->key | 1u : 0u;
        if (covered != sCovered)
            sCovered = covered, sAt = sFrame;
        if (covered != 0 && sFrame - sAt <= SEE_TURNS + 1)
            return true;
    }
    for (unsigned i = 0; i < sSeeCardCount; i++)
        if (sSeeCards[i].who->covered ? sSeeCards[i].who->k < 1.0f : sSeeCards[i].who->k > 0.0f)
            return true;
    for (unsigned i = 0; i < sSeeFadedCount; i++)
        if (sSeeFaded[i].k < 1.0f)
            return true;
    return false;
}

/* a smooth start and end to a fade */
static float SeeEase(float k)
{
    return k * k * (3.0f - 2.0f * k);
}

static void SeeGrow(const float *mvp, float x, float y, float z, int w, int h, float box[4])
{
    float cx = mvp[0] * x + mvp[4] * y + mvp[8] * z + mvp[12], cy = mvp[1] * x + mvp[5] * y + mvp[9] * z + mvp[13];
    float cw = mvp[3] * x + mvp[7] * y + mvp[11] * z + mvp[15];

    if (cw < 0.1f)
        return;
    cx = (cx / cw * 0.5f + 0.5f) * (float)w;
    cy = (cy / cw * 0.5f + 0.5f) * (float)h;
    box[0] = fminf(box[0], cx);
    box[1] = fminf(box[1], cy);
    box[2] = fmaxf(box[2], cx);
    box[3] = fmaxf(box[3], cy);
}

/* the window's four corners about a person: left/right and bottom/top (k 0-3), and where on the window they are */
static void SeeWindowCorner(const float *p, int k, VoxelVertex *v)
{
    float half = p[3] * 0.5f, ry = half + SEE_RY, sx = (k & 1) ? 1.0f : -1.0f, y = (k & 2) ? half + ry : SEE_FOOT;

    v->x = p[0] + sSeeRightX * SEE_RX * sx;
    v->z = p[2] + sSeeRightZ * SEE_RX * sx;
    v->y = p[1] + y;
    v->u = sx;
    v->v = (y - half) / ry;
    v->shade = y;
}

typedef struct
{
    const float *mvp;
    int w, h;
    float box[4];
} SeeGrowing;

static void SeeGrowVisit(int kind, const VoxelVertex *v, unsigned count, float ox, float oy, float oz, float k, void *ctx)
{
    SeeGrowing *g = ctx;

    (void)kind;
    (void)k;
    for (unsigned i = 0; i < count; i++)
        SeeGrow(g->mvp, v[i].x + ox, v[i].y + oy, v[i].z + oz, g->w, g->h, g->box);
}

/*
 * After the picture itself is drawn: is anyone covered? Then B's target is bound, sized to the part of the view that
 * needs it, and the world is drawn again (DrawWorld, `seeing`). `mvp`: the frame's camera.
 */
static bool SeeBegin(const float *mvp, int w, int h, const float clear[3])
{
    SeeGrowing g = { mvp, w, h, { 1e9f, 1e9f, -1e9f, -1e9f } };
    float *box = g.box;
    int rw, rh;

    if (sSeeWindows == 0 && sSeeFadedCount == 0)
        return false;
    for (unsigned i = 0; i < sSeeWindows; i++)
        for (int k = 0; k < 4; k++)
        {
            VoxelVertex v;

            SeeWindowCorner(&sSeeP[i * 4], k, &v);
            SeeGrow(mvp, v.x, v.y, v.z, w, h, box);
        }
    SeeEachFaint(SeeGrowVisit, &g);
    sSeeX0 = box[0] < 2.0f ? 0 : (int)box[0] - 2;
    sSeeY0 = box[1] < 2.0f ? 0 : (int)box[1] - 2;
    sSeeX1 = box[2] > (float)w - 3.0f ? w : (int)box[2] + 3;
    sSeeY1 = box[3] > (float)h - 3.0f ? h : (int)box[3] + 3;
    rw = sSeeX1 - sSeeX0;
    rh = sSeeY1 - sSeeY0;
    if (rw <= 0 || rh <= 0)
        return false;
    if (sSeeFbo == 0 || rw > sSeeTexW || rh > sSeeTexH || sSeeTexW > w + 256 || sSeeTexH > h + 256)
    {
        /* (grown in steps, never past the view: a person walking changes the size every frame) */
        int tw = (rw + 255) & ~255, th = (rh + 255) & ~255;

        if (sSeeTexW <= w + 256 && tw < sSeeTexW)
            tw = sSeeTexW;
        if (sSeeTexH <= h + 256 && th < sSeeTexH)
            th = sSeeTexH;
        if (sSeeFbo == 0)
            wj_glGenFramebuffers(1, &sSeeFbo);
        if (sSeeDepth == 0)
            wj_glGenRenderbuffers(1, &sSeeDepth);
        wj_glActiveTexture(GL_TEXTURE0);
        MakeTarget(&sSeeTex, tw, th, GL_RGBA, 0x140B, 0);
        wj_glBindRenderbuffer(GL_RENDERBUFFER, sSeeDepth);
        wj_glRenderbufferStorage(GL_RENDERBUFFER, GL_DEPTH_COMPONENT24, tw, th);
        wj_glBindFramebuffer(GL_FRAMEBUFFER, sSeeFbo);
        wj_glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, sSeeTex, 0);
        wj_glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_RENDERBUFFER, sSeeDepth);
        sSeeTexW = tw;
        sSeeTexH = th;
        if (wj_glCheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE)
        {
            Voxel3D_Log("[3D] see-through target incomplete (%dx%d): off", tw, th);
            sSeeState = 0;
            return false;
        }
    }
    wj_glBindFramebuffer(GL_FRAMEBUFFER, sSeeFbo);
    wj_glViewport(-sSeeX0, -sSeeY0, w, h);
    wj_glDepthMask(GL_TRUE);
    wj_glClearColor(clear[0], clear[1], clear[2], 1.0f);
    wj_glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT);
    wj_glUniform4fv(sUniSeeP, SEE_WINDOWS, sSeeP);
    wj_glUniform2f(sUniSeeT, -sSeeRightZ, sSeeRightX); /* towards the camera, along the ground */
    wj_glUniform3f(sUniSeeR, SEE_RX, SEE_RY, SEE_FOOT);
    wj_glUniform1f(sUniSeeN, (float)sSeeWindows);
    return true;
}

/* nothing of a box of the world (tiles) is in the part of the view B shows */
static bool SeeOutside(const float *mvp, int w, int h, float x0, float z0, float x1, float z1)
{
    float box[4] = { 1e9f, 1e9f, -1e9f, -1e9f };

    for (int k = 0; k < 8; k++)
    {
        float x = (k & 1) ? x1 : x0, y = (k & 2) ? 26.0f : -26.0f, z = (k & 4) ? z1 : z0;
        float cw = mvp[3] * x + mvp[7] * y + mvp[11] * z + mvp[15];

        if (cw < 0.1f)
            return false; /* (reaches behind the camera: drawn) */
        SeeGrow(mvp, x, y, z, w, h, box);
    }
    return box[2] < (float)sSeeX0 || box[0] > (float)sSeeX1 || box[3] < (float)sSeeY0 || box[1] > (float)sSeeY1;
}

/* B's trees and buildings: a faint one left out, the others whole (only what covers someone goes, and it goes whole),
 * all else of the mesh - long grass, bushes, signs, ground - with the windows cut. */
static void SeeDrawRuns(const Mesh *mesh, const SeeRuns *s, int kind, GLuint tex, int ox, int oz)
{
    unsigned pos = 0;
    bool whole = false;

    if (mesh->count == 0 || tex == 0)
        return;
    wj_glBindTexture(GL_TEXTURE_2D, tex);
    wj_glUniform3f(sUniOrigin, (float)ox, 0.0f, (float)oz);
    wj_glBindBuffer(GL_ARRAY_BUFFER, mesh->vbo);
    wj_glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, sizeof(VoxelVertex), (void *)offsetof(VoxelVertex, x));
    wj_glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, sizeof(VoxelVertex), (void *)offsetof(VoxelVertex, u));
    wj_glVertexAttribPointer(2, 1, GL_FLOAT, GL_FALSE, sizeof(VoxelVertex), (void *)offsetof(VoxelVertex, shade));
    for (int pass = 0; pass < 2; pass++)
    {
        for (unsigned i = 0; i < s->n; i++)
        {
            const SeeRun *t = &s->t[i];
            float k;
            bool faded, beside = kind == SEE_MODEL; /* (a map's buildings are few: all of them drawn apart) */

            if (t->count == 0 || t->first < pos)
                continue;
            faded = SeeIsFaded(kind, t->x + ox, t->y + oz, &k);
            for (unsigned win = 0; win < sSeeWindows && !faded && !beside; win++)
                beside = t->hi[0] + (float)ox > sSeeP[win * 4] - SEE_RX - 6.0f && t->lo[0] + (float)ox < sSeeP[win * 4] + SEE_RX + 6.0f
                      && t->hi[2] + (float)oz > sSeeP[win * 4 + 2] - 1.5f && t->lo[2] + (float)oz < sSeeP[win * 4 + 2] + 14.0f;
            if (!faded && !beside)
                continue;
            if (pass == 0)
            {
                if (t->first > pos)
                    wj_glDrawArrays(GL_TRIANGLES, (GLint)pos, (GLsizei)(t->first - pos));
                pos = t->first + t->count;
                whole |= !faded;
            }
            else if (!faded)
                wj_glDrawArrays(GL_TRIANGLES, (GLint)t->first, (GLsizei)t->count);
        }
        if (pass == 0)
        {
            if (pos < mesh->count)
                wj_glDrawArrays(GL_TRIANGLES, (GLint)pos, (GLsizei)(mesh->count - pos));
            if (!whole)
                break;
            pos = 0;
            wj_glUniform1f(sUniSeeN, 0.0f);
        }
    }
    if (whole)
        wj_glUniform1f(sUniSeeN, (float)sSeeWindows);
}

typedef struct
{
    int kind;                    /* the kind wanted */
    unsigned count, need;        /* laid; counted (v NULL) */
    VoxelVertex *v;
} SeeFill;

static void SeeFillVisit(int kind, const VoxelVertex *v, unsigned count, float ox, float oy, float oz, float k, void *ctx)
{
    SeeFill *f = ctx;
    const float faint = SeeStrength() * SeeEase(k);

    if (kind != f->kind)
        return;
    if (f->v == NULL)
    {
        f->need += count;
        return;
    }
    for (unsigned i = 0; i < count && f->count < f->need; i++)
    {
        VoxelVertex *d = &f->v[f->count++];

        *d = v[i];
        d->x += ox;
        d->y += oy;
        d->z += oz;
        d->shade = faint;
    }
}

/* B is drawn: how faint each pixel is to be goes into its alpha, and B over the picture in `fbo`. */
static void SeeEnd(GLuint fbo, const float *mvp, int w, int h)
{
    unsigned count = 0;
    VoxelVertex *v;

    wj_glUniform1f(sUniSeeN, 0.0f);
    wj_glDisable(GL_DEPTH_TEST);
    wj_glDepthMask(GL_FALSE);
    see_glColorMask(GL_FALSE, GL_FALSE, GL_FALSE, GL_TRUE);
    wj_glClearColor(0, 0, 0, 0);
    wj_glClear(GL_COLOR_BUFFER_BIT);
    wj_glEnable(GL_BLEND);
    see_glBlendEquation(0x8008 /* GL_MAX */);
    wj_glBlendFunc(GL_ONE, GL_ONE);
    wj_glUseProgram(sSeeMaskProg);
    wj_glUniformMatrix4fv(sSeeM_mvp, 1, GL_FALSE, mvp);
    wj_glUniform1i(sSeeM_tex, 0);
    wj_glUniform1f(sSeeM_foot, SEE_FOOT);
    wj_glActiveTexture(GL_TEXTURE0);
    wj_glEnableVertexAttribArray(0);
    wj_glEnableVertexAttribArray(1);
    wj_glEnableVertexAttribArray(2);
#define SEE_ATTRIBS \
    wj_glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, sizeof(VoxelVertex), (void *)offsetof(VoxelVertex, x)); \
    wj_glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, sizeof(VoxelVertex), (void *)offsetof(VoxelVertex, u)); \
    wj_glVertexAttribPointer(2, 1, GL_FLOAT, GL_FALSE, sizeof(VoxelVertex), (void *)offsetof(VoxelVertex, shade))
    /* the faint trees' own drawings, the faint buildings' shapes */
    for (int kind = SEE_TREE; kind <= SEE_MODEL; kind++)
    {
        SeeFill f = { kind, 0, 0, NULL };

        SeeEachFaint(SeeFillVisit, &f);
        if (f.need == 0 || (f.v = SeeScratch(f.need)) == NULL)
            continue;
        SeeEachFaint(SeeFillVisit, &f);
        MeshSet(&sSeeMaskMesh, f.v, f.count, GL_STREAM_DRAW);
        wj_glUniform1f(sSeeM_window, kind == SEE_TREE ? 0.0f : -1.0f);
        wj_glBindTexture(GL_TEXTURE_2D, sTreeTex);
        SEE_ATTRIBS;
        wj_glDrawArrays(GL_TRIANGLES, 0, (GLsizei)f.count);
    }
    /* the windows */
    if (sSeeWindows != 0)
    {
        VoxelVertex win[SEE_WINDOWS * 6];

        for (unsigned i = 0; i < sSeeWindows; i++)
        {
            static const int corner[6] = { 0, 1, 3, 0, 3, 2 };

            for (int k = 0; k < 6; k++)
                SeeWindowCorner(&sSeeP[i * 4], corner[k], &win[i * 6 + k]);
        }
        MeshSet(&sSeeWindowMesh, win, sSeeWindows * 6, GL_STREAM_DRAW);
        SEE_ATTRIBS;
        for (unsigned i = 0; i < sSeeWindows; i++)
        {
            wj_glUniform1f(sSeeM_window, fmaxf(SeeWindowStrength() * SeeEase(sSeeWindowK[i]), 0.0001f));
            wj_glDrawArrays(GL_TRIANGLES, (GLint)(i * 6), 6);
        }
    }
    /* the people themselves, plainer than what is round them */
    if (sSeeWindows != 0 && (v = SeeScratch(sSeeCardCount * 6)) != NULL)
    {
        count = 0;
        for (unsigned i = 0; i < sSeeCardCount; i++)
        {
            if (sSeeCards[i].who->k <= 0.0f)
                continue;
            for (int k = 0; k < 6; k++)
            {
                v[count] = sSeeVerts[sSeeCards[i].first + (unsigned)k];
                v[count++].shade = SeePersonStrength() * SeeEase(sSeeCards[i].who->k);
            }
        }
        MeshSet(&sSeeMaskMesh, v, count, GL_STREAM_DRAW);
        wj_glUniform1f(sSeeM_window, 0.0f);
        wj_glBindTexture(GL_TEXTURE_2D, sSpriteTex);
        SEE_ATTRIBS;
        wj_glDrawArrays(GL_TRIANGLES, 0, (GLsizei)count);
    }
    see_glBlendEquation(0x8006 /* GL_FUNC_ADD */);
    see_glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE);

    wj_glBindFramebuffer(GL_FRAMEBUFFER, fbo);
    wj_glViewport(0, 0, w, h);
    wj_glUseProgram(sSeeLayProg);
    wj_glBindTexture(GL_TEXTURE_2D, sSeeTex);
    wj_glUniform1i(sSeeL_tex, 0);
    wj_glUniform4f(sSeeL_rect, (float)sSeeX0 / w * 2.0f - 1.0f, (float)sSeeY0 / h * 2.0f - 1.0f,
                   (float)sSeeX1 / w * 2.0f - 1.0f, (float)sSeeY1 / h * 2.0f - 1.0f);
    wj_glUniform2f(sSeeL_size, (float)(sSeeX1 - sSeeX0) / sSeeTexW, (float)(sSeeY1 - sSeeY0) / sSeeTexH);
    wj_glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE);
    wj_glBindBuffer(GL_ARRAY_BUFFER, sSeeQuadVbo);
    SEE_ATTRIBS;
    wj_glDrawArrays(GL_TRIANGLES, 0, 6);
#undef SEE_ATTRIBS
    /* as the world's drawing left it */
    wj_glDisable(GL_BLEND);
    wj_glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA);
    wj_glEnable(GL_DEPTH_TEST);
    wj_glDepthFunc(GL_LEQUAL);
    wj_glDepthMask(GL_TRUE);
    wj_glUseProgram(sProgram);
    if (SeeLog() && (sFrame % 5) == 0)
    {
        static uint32_t sLast;

        if (sLast != sFrame)
        {
            sLast = sFrame;
            SeeSay("[see] frame %u: %u people, %u windows, %u faint, part of the view %d,%d-%d,%d of %dx%d",
                        sFrame, sSeeCardCount, sSeeWindows, sSeeFadedCount, sSeeX0, sSeeY0, sSeeX1, sSeeY1, w, h);
            for (unsigned i = 0; i < sSeeCardCount; i++)
                if (sSeeCards[i].who->covered || sSeeCards[i].who->shown < 0.95f)
                    SeeSay("[see]   person %08x at %.2f,%.2f,%.2f shows %.2f %s fade %.2f", sSeeCards[i].who->key,
                                sSeeCards[i].px, sSeeCards[i].ay, sSeeCards[i].pz, sSeeCards[i].who->shown,
                                sSeeCards[i].who->covered ? "covered" : "", sSeeCards[i].who->k);
        }
    }
}

#endif
