#ifdef RENDERER_EASY_DRAW
#include "global.h"
#include "hicolor.h" // ENG-SPRITES
#include "platform/prism_bw.h" // Project Prism: Black/White battle sprites
extern char *getenv(const char *name); // Project Prism
#include "platform/null_guard.h"
#include <stdbool.h>
#include "platform/dma.h"

#define mosaicBGEffectX (REG_MOSAIC & 0xF)
#define mosaicBGEffectY ((REG_MOSAIC >> 4) & 0xF)
#define mosaicSpriteEffectX ((REG_MOSAIC >> 8) & 0xF)
#define mosaicSpriteEffectY ((REG_MOSAIC >> 12) & 0xF)
#define applyBGHorizontalMosaicEffect(x) (x - (x % (mosaicBGEffectX+1)))
#define applyBGVerticalMosaicEffect(y) (y - (y % (mosaicBGEffectY+1)))
#define applySpriteHorizontalMosaicEffect(x) (x - (x % (mosaicSpriteEffectX+1)))
#define applySpriteVerticalMosaicEffect(y) (y - (y % (mosaicSpriteEffectY+1)))

#define getAlphaBit(x) ((x >> 15) & 1)
#define getRedChannel(x) ((x >>  0) & 0x1F)
#define getGreenChannel(x) ((x >>  5) & 0x1F)
#define getBlueChannel(x) ((x >>  10) & 0x1F)
#define isbgEnabled(x) ((REG_DISPCNT >> 8) & 0xF) & (1 << x)

#define WINMASK_BG0    (1 << 0)
#define WINMASK_BG1    (1 << 1)
#define WINMASK_BG2    (1 << 2)
#define WINMASK_BG3    (1 << 3)
#define WINMASK_OBJ    (1 << 4)
#define WINMASK_CLR    (1 << 5)
#define WINMASK_WINOUT  (1 << 6)

extern void (*const gIntrTable[])(void);

struct scanlineData {
    uint16_t layers[4][DISPLAY_WIDTH];
    uint16_t spriteLayers[4][DISPLAY_WIDTH];
    uint8_t prismLayers[4][DISPLAY_WIDTH]; // Project Prism: a battler's sprite box left out of the picture (owner)
    uint8_t prismBg[4][DISPLAY_WIDTH];     // Project Prism: a battler's copy on this BG left out of the picture (owner)
    uint8_t prismBgNear[4][DISPLAY_WIDTH]; // Project Prism: round that copy, where its picture may show if this BG shows nothing
    uint16_t bgcnts[4];
    uint16_t winMask[DISPLAY_WIDTH];
    //priority bookkeeping
    char bgtoprio[4]; //background to priority
    char prioritySortedBgs[4][4];
    char prioritySortedBgsCount[4];
};

struct bgPriority {
    char priority;
    char subPriority;
};

static const uint16_t bgMapSizes[][2] =
{
    {32, 32},
    {64, 32},
    {32, 64},
    {64, 64},
};

// Project Prism: how far round a battler's 64x64 copy on a BG its Black-White picture may show (the same reach as its
// sprite's mask, PRISM_GROW in prism_bw.c)
#define PRISM_BG_GROW 56
static int sPrismBgBox = -1;

static void RenderBGScanline(int bgNum, uint16_t control, uint16_t hoffs, uint16_t voffs, int lineNum, uint16_t *line,
                             uint8_t *prismLine, uint8_t *prismNear)
{
    // Project Prism: a battler's 64x64 copy a move drew at this BG's map (0,0) is left out and marked instead
    if (sPrismBgBox < 0)
        sPrismBgBox = getenv("WJPC_PRISM_BG_BOX") != NULL;
    uint8_t prismOwner = bgNum < 4 ? gPrismBgOwner[bgNum] : 0, prismPal = bgNum < 4 ? gPrismBgPal[bgNum] : 0;
    unsigned int charBaseBlock = (control >> 2) & 3;
    unsigned int screenBaseBlock = (control >> 8) & 0x1F;
    unsigned int bitsPerPixel = ((control >> 7) & 1) ? 8 : 4;
    unsigned int mapWidth = bgMapSizes[control >> 14][0];
    unsigned int mapHeight = bgMapSizes[control >> 14][1];
    unsigned int mapWidthInPixels = mapWidth * 8;
    unsigned int mapHeightInPixels = mapHeight * 8;

    uint8_t *bgtiles = (uint8_t *)BG_CHAR_ADDR(charBaseBlock);
    uint16_t *pal = (uint16_t *)PLTT;
     
    if (control & BGCNT_MOSAIC)
        lineNum = applyBGVerticalMosaicEffect(lineNum);

    hoffs &= 0x1FF;
    voffs &= 0x1FF;

    for (unsigned int x = 0; x < DISPLAY_WIDTH; x++)
    {
        uint16_t *bgmap = (uint16_t *)BG_SCREEN_ADDR(screenBaseBlock);
        // adjust for scroll
        unsigned int xx;
        if (control & BGCNT_MOSAIC)
            xx = (applyBGHorizontalMosaicEffect(x) + hoffs) & 0x1FF;
        else
            xx = (x + hoffs) & 0x1FF;
        
        unsigned int yy = (lineNum + voffs) & 0x1FF;
        // Project Prism (Brennan 2026-12-11 22:31, battles: "using moves whenever the pokemon moves forward cuts off
        // the sprites ... the moveset has a box around it"): a move that moves a Pokemon draws its copy on this BG,
        // and its Black-White picture showed only inside the copy's 64x64 box - cut off along the box's sides where
        // the picture is bigger (its sprite's mask reaches PRISM_GROW past the box, gPrismOamGrow). Round the box, as
        // far, where this BG shows nothing, the picture may show too. WJPC_PRISM_BG_BOX=1: the box only, as before.
        bool prismMargin = false;
        if (prismOwner != 0 && !sPrismBgBox)
        {
            int sx = (int)(xx % mapWidthInPixels), sy = (int)(yy % mapHeightInPixels);
            if (sx >= (int)mapWidthInPixels - PRISM_BG_GROW)
                sx -= (int)mapWidthInPixels;
            if (sy >= (int)mapHeightInPixels - PRISM_BG_GROW)
                sy -= (int)mapHeightInPixels;
            prismMargin = sx >= -PRISM_BG_GROW && sx < 64 + PRISM_BG_GROW && sy >= -PRISM_BG_GROW && sy < 64 + PRISM_BG_GROW;
        }
        if (prismMargin)
            prismNear[x] = prismOwner;
        if (prismOwner != 0 && xx < 64 && yy < 64)
        {
            uint16_t *m0 = (uint16_t *)BG_SCREEN_ADDR(screenBaseBlock);
            if (((m0[(yy / 8) * 32 + xx / 8] >> 12) & 0xF) == prismPal)
            {
                prismLine[x] = prismOwner;
                continue;
            }
        }
        
        //if x or y go above 255 pixels it goes to the next screen base which are 0x400 WORDs long
        if (xx > 255 && mapWidthInPixels > 256) {
            bgmap += 0x400;
        }
        
        if (yy > 255 && mapHeightInPixels > 256) {
            //the width check is for 512x512 mode support, it jumps by two screen bases instead
            bgmap += (mapWidthInPixels > 256) ? 0x800 : 0x400;
        }
        
        //maximum width for bgtile block is 256
        xx &= 0xFF;
        yy &= 0xFF;

        unsigned int mapX = xx / 8;
        unsigned int mapY = yy / 8;
        uint16_t entry = bgmap[mapY * 32 + mapX];

        unsigned int tileNum = entry & 0x3FF;
        unsigned int paletteNum = (entry >> 12) & 0xF;
        
        unsigned int tileX = xx % 8;
        unsigned int tileY = yy % 8;

        // Flip if necessary
        if (entry & (1 << 10))
            tileX = 7 - tileX;
        if (entry & (1 << 11))
            tileY = 7 - tileY;

        uint16_t tileLoc = tileNum * (bitsPerPixel * 8);
        uint16_t tileLocY = tileY * bitsPerPixel;
        uint16_t tileLocX = tileX;
        if (bitsPerPixel == 4)
            tileLocX /= 2;

        uint8_t pixel = bgtiles[tileLoc + tileLocY + tileLocX];

        if (bitsPerPixel == 4) {
            if (tileX & 1)
                pixel >>= 4;
            else
                pixel &= 0xF;

            if (pixel != 0)
                line[x] = pal[16 * paletteNum + pixel] | 0x8000;
        }
        else if (pixel != 0) {
            // POL-32 (Brennan 2026-11-15: PC mass select "turns the screen a solid color"): colour 0 of a
            // 256-colour background is see-through on the GBA, as in 16-colour ones (wide_view.c's renderer already
            // skips it). The PC boxes' multi-select draws the picked group on such a layer over the whole screen,
            // which hid the box, party and wallpaper behind a sheet of the backdrop colour.
            line[x] = pal[pixel] | 0x8000;
        }
    }
}

static inline uint32_t getBgX(int bgNumber)
{
    if (bgNumber == 2)
    {
        return REG_BG2X;
    }
    else if (bgNumber == 3)
    {
        return REG_BG3X;
    }
}

static inline uint32_t getBgY(int bgNumber)
{
    if (bgNumber == 2)
    {
        return REG_BG2Y;
    }
    else if (bgNumber == 3)
    {
        return REG_BG3Y;
    }
}

static inline uint16_t getBgPA(int bgNumber)
{
    if (bgNumber == 2)
    {
        return REG_BG2PA;
    }
    else if (bgNumber == 3)
    {
        return REG_BG3PA;
    }
}

static inline uint16_t getBgPB(int bgNumber)
{
    if (bgNumber == 2)
    {
        return REG_BG2PB;
    }
    else if (bgNumber == 3)
    {
        return REG_BG3PB;
    }
}

static inline uint16_t getBgPC(int bgNumber)
{
    if (bgNumber == 2)
    {
        return REG_BG2PC;
    }
    else if (bgNumber == 3)
    {
        return REG_BG3PC;
    }
}

static inline uint16_t getBgPD(int bgNumber)
{
    if (bgNumber == 2)
    {
        return REG_BG2PD;
    }
    else if (bgNumber == 3)
    {
        return REG_BG3PD;
    }
}

static void RenderRotScaleBGScanline(int bgNum, uint16_t control, uint16_t x, uint16_t y, int lineNum, uint16_t *line)
{
    vBgCnt *bgcnt = (vBgCnt *)&control;
    unsigned int charBaseBlock = bgcnt->charBaseBlock;
    unsigned int screenBaseBlock = bgcnt->screenBaseBlock;
    unsigned int mapWidth = 1 << (4 + (bgcnt->screenSize)); // number of tiles

    uint8_t *bgtiles = (uint8_t *)(VRAM_ + charBaseBlock * 0x4000);
    uint8_t *bgmap = (uint8_t *)(VRAM_ + screenBaseBlock * 0x800);
    uint16_t *pal = (uint16_t *)PLTT;

    if (control & BGCNT_MOSAIC)
        lineNum = applyBGVerticalMosaicEffect(lineNum);
    

    s16 pa = getBgPA(bgNum);
    s16 pb = getBgPB(bgNum);
    s16 pc = getBgPC(bgNum);
    s16 pd = getBgPD(bgNum);

    int sizeX = 128;
    int sizeY = 128;

    switch (bgcnt->screenSize)
    {
    case 0:
        break;
    case 1:
        sizeX = sizeY = 256;
        break;
    case 2:
        sizeX = sizeY = 512;
        break;
    case 3:
        sizeX = sizeY = 1024;
        break;
    }

    int maskX = sizeX - 1;
    int maskY = sizeY - 1;

    int yshift = ((control >> 14) & 3) + 4;

    /*int dx = pa & 0x7FFF;
    if (pa & 0x8000)
        dx |= 0xFFFF8000;
    int dmx = pb & 0x7FFF;
    if (pb & 0x8000)
        dmx |= 0xFFFF8000;
    int dy = pc & 0x7FFF;
    if (pc & 0x8000)
        dy |= 0xFFFF8000;
    int dmy = pd & 0x7FFF;
    if (pd & 0x8000)
        dmy |= 0xFFFF8000;*/

    s32 currentX = getBgX(bgNum);
    s32 currentY = getBgY(bgNum);
    //sign extend 28 bit number
    currentX = ((currentX & (1 << 27)) ? currentX | 0xF0000000 : currentX);
    currentY = ((currentY & (1 << 27)) ? currentY | 0xF0000000 : currentY);

    currentX += lineNum * pb;
    currentY += lineNum * pd;

    int realX = currentX;
    int realY = currentY;

    if (bgcnt->areaOverflowMode)
    {
        for (int x = 0; x < DISPLAY_WIDTH; x++)
        {
            int xxx = (realX >> 8) & maskX;
            int yyy = (realY >> 8) & maskY;

            int tile = bgmap[(xxx >> 3) + ((yyy >> 3) << yshift)];

            int tileX = xxx & 7;
            int tileY = yyy & 7;

            uint8_t pixel = bgtiles[(tile << 6) + (tileY << 3) + tileX];

            if (pixel != 0) {
                line[x] = pal[pixel] | 0x8000;
            }

            realX += pa;
            realY += pc;
        }
    }
    else
    {
        for (int x = 0; x < DISPLAY_WIDTH; x++)
        {
            int xxx = (realX >> 8);
            int yyy = (realY >> 8);

            if (xxx < 0 || yyy < 0 || xxx >= sizeX || yyy >= sizeY)
            {
                //line[x] = 0x80000000;
            }
            else
            {
                int tile = bgmap[(xxx >> 3) + ((yyy >> 3) << yshift)];

                int tileX = xxx & 7;
                int tileY = yyy & 7;

                uint8_t pixel = bgtiles[(tile << 6) + (tileY << 3) + tileX];

                if (pixel != 0) {
                    line[x] = pal[pixel] | 0x8000;
                }
            }
            realX += pa;
            realY += pc;
        }
    }
    //the only way i could figure out how to get accurate mosaic on affine bgs 
    //luckily i dont think pokemon emerald uses mosaic on affine bgs
    if (control & BGCNT_MOSAIC && mosaicBGEffectX > 0)
    {
        for (int x = 0; x < DISPLAY_WIDTH; x++)
        {
            uint16_t color = line[applyBGHorizontalMosaicEffect(x)];
            line[x] = color;
            
        }
    }
}

const u8 spriteSizes[][2] =
{
    {8, 16},
    {8, 32},
    {16, 32},
    {32, 64},
};

static uint16_t alphaBlendColor(uint16_t targetA, uint16_t targetB)
{
    unsigned int eva = REG_BLDALPHA & 0x1F;
    unsigned int evb = (REG_BLDALPHA >> 8) & 0x1F;
    // shift right by 4 = division by 16
    unsigned int r = ((getRedChannel(targetA) * eva) + (getRedChannel(targetB) * evb)) >> 4;
    unsigned int g = ((getGreenChannel(targetA) * eva) + (getGreenChannel(targetB) * evb)) >> 4;
    unsigned int b = ((getBlueChannel(targetA) * eva) + (getBlueChannel(targetB) * evb)) >> 4;
    
    if (r > 31)
        r = 31;
    if (g > 31)
        g = 31;
    if (b > 31)
        b = 31;

     return r | (g << 5) | (b << 10) | (1 << 15);
}

static uint16_t alphaBrightnessIncrease(uint16_t targetA)
{
    unsigned int evy = (REG_BLDY & 0x1F);
    unsigned int r = getRedChannel(targetA) + (31 - getRedChannel(targetA)) * evy / 16;
    unsigned int g = getGreenChannel(targetA) + (31 - getGreenChannel(targetA)) * evy / 16;
    unsigned int b = getBlueChannel(targetA) + (31 - getBlueChannel(targetA)) * evy / 16;
    
    if (r > 31)
        r = 31;
    if (g > 31)
        g = 31;
    if (b > 31)
        b = 31;
    
     return r | (g << 5) | (b << 10) | (1 << 15);
}

static uint16_t alphaBrightnessDecrease(uint16_t targetA)
{
    unsigned int evy = (REG_BLDY & 0x1F);
    unsigned int r = getRedChannel(targetA) - getRedChannel(targetA) * evy / 16;
    unsigned int g = getGreenChannel(targetA) - getGreenChannel(targetA) * evy / 16;
    unsigned int b = getBlueChannel(targetA) - getBlueChannel(targetA) * evy / 16;
    
    if (r > 31)
        r = 31;
    if (g > 31)
        g = 31;
    if (b > 31)
        b = 31;
    
     return r | (g << 5) | (b << 10) | (1 << 15);
}

//outputs the blended pixel in colorOutput, the prxxx are the bg priority and subpriority, pixelpos is pixel offset in scanline
static bool alphaBlendSelectTargetB(struct scanlineData* scanline, uint16_t* colorOutput, char prnum, char prsub, int pixelpos, bool spriteBlendEnabled)
{   
    //iterate trough every possible bg to blend with, starting from specified priorities from arguments
    for (unsigned int blndprnum = prnum; blndprnum <= 3; blndprnum++)
    {
        //check if sprite is available to blend with, if sprite blending is enabled
        if (spriteBlendEnabled == true && getAlphaBit(scanline->spriteLayers[blndprnum][pixelpos]) == 1)
        {
            *colorOutput = scanline->spriteLayers[blndprnum][pixelpos];
            return true;
        }
            
        for (unsigned int blndprsub = prsub; blndprsub < scanline->prioritySortedBgsCount[blndprnum]; blndprsub++)
        {
            char currLayer = scanline->prioritySortedBgs[blndprnum][blndprsub];
            if (getAlphaBit( scanline->layers[currLayer][pixelpos] ) == 1 && REG_BLDCNT & ( 1 << (8 + currLayer)) && isbgEnabled(currLayer))
            {
                *colorOutput = scanline->layers[currLayer][pixelpos];
                return true;
            }
            //if we hit a non target layer we should bail
            if ( getAlphaBit( scanline->layers[currLayer][pixelpos] ) == 1 && isbgEnabled(currLayer) && prnum != blndprnum )
            {
                return false;
            }
        }
        prsub = 0; //start from zero in the next iteration
    }
    //no background got hit, check if backdrop is enabled and return it if enabled otherwise fail
    if (REG_BLDCNT & BLDCNT_TGT2_BD)
    {
        *colorOutput = *(uint16_t*)PLTT;
        return true;
    }
    else
    {
        return false;
    }
}

//checks if window horizontal is in bounds and takes account WIN wraparound
static bool winCheckHorizontalBounds(u16 left, u16 right, u16 xpos)
{
    if (left > right)
        return (xpos >= left || xpos < right);
    else
        return (xpos >= left && xpos < right);
}

// Parts of this code heavily borrowed from NanoboyAdvance.
static void DrawSprites(struct scanlineData* scanline, uint16_t vcount, bool windowsEnabled)
{
    int i;
    unsigned int x;
    unsigned int y;
    void *objtiles = VRAM_ + 0x10000;
    unsigned int blendMode = (REG_BLDCNT >> 6) & 3;
    bool winShouldBlendPixel = true;

    int16_t matrix[2][2] = {};

    if (!(REG_DISPCNT & (1 << 6)))
    {
        puts("2-D OBJ Character mapping not supported.");
    }

    for (i = 127; i >= 0; i--)
    {
        struct OamData *oam = &((struct OamData *)OAM)[i];
        unsigned int width;
        unsigned int height;
        uint16_t *pixels;

        bool isAffine  = oam->affineMode & 1;
        bool doubleSizeOrDisabled = (oam->affineMode >> 1) & 1;
        bool isSemiTransparent = (oam->objMode == 1);
        bool isObjWin = (oam->objMode == 2);

        if (!(isAffine) && doubleSizeOrDisabled) // disable for non-affine
        {
            continue;
        }

        if (oam->shape == 0)
        {
            width = (1 << oam->size) * 8;
            height = (1 << oam->size) * 8;
        }
        else if (oam->shape == 1) // wide
        {
            width = spriteSizes[oam->size][1];
            height = spriteSizes[oam->size][0];
        }
        else if (oam->shape == 2) // tall
        {
            width = spriteSizes[oam->size][0];
            height = spriteSizes[oam->size][1];
        }
        else
        {
            continue; // prohibited, do not draw
        }

        int rect_width = width;
        int rect_height = height;

        int half_width = width / 2;
        int half_height = height / 2;

        pixels = scanline->spriteLayers[oam->priority];
        uint8_t prismB = gPrismOamBattler[i]; // Project Prism: this sprite is a battler drawn by prism_bw.c

        int32_t x = oam->x;
        int32_t y = oam->y;

        if (x >= DISPLAY_WIDTH)
            x -= 512;
        if (y >= DISPLAY_HEIGHT)
            y -= 256;

        if (isAffine)
        {
            //TODO: there is probably a better way to do this
            u8 matrixNum = oam->matrixNum * 4;

            struct OamData *oam1 = &((struct OamData *)OAM)[matrixNum];
            struct OamData *oam2 = &((struct OamData *)OAM)[matrixNum + 1];
            struct OamData *oam3 = &((struct OamData *)OAM)[matrixNum + 2];
            struct OamData *oam4 = &((struct OamData *)OAM)[matrixNum + 3];

            matrix[0][0] = oam1->affineParam;
            matrix[0][1] = oam2->affineParam;
            matrix[1][0] = oam3->affineParam;
            matrix[1][1] = oam4->affineParam;

            if (doubleSizeOrDisabled) // double size for affine
            {
                rect_width *= 2;
                rect_height *= 2;
                half_width *= 2;
                half_height *= 2;
            }
        }
        else
        {
            // Identity
            matrix[0][0] = 0x100;
            matrix[0][1] = 0;
            matrix[1][0] = 0;
            matrix[1][1] = 0x100;
        }

        if (prismB != 0 && !gPrismFrame.box[i].seen)
        {
            struct PrismBox *pb = &gPrismFrame.box[i];
            gPrismFrame.ownerBattler[i] = prismB - 1;
            pb->seen = TRUE;
            pb->onBg = 0;
            pb->x = (s16)x, pb->y = (s16)y, pb->w = (u8)width, pb->h = (u8)height;
            pb->affine = isAffine, pb->dbl = isAffine && doubleSizeOrDisabled;
            pb->flipX = !isAffine && ((oam->matrixNum >> 3) & 1);
            pb->flipY = !isAffine && ((oam->matrixNum >> 4) & 1);
            pb->semi = isSemiTransparent, pb->prio = oam->priority, pb->pal = oam->paletteNum;
            pb->m[0] = matrix[0][0], pb->m[1] = matrix[0][1], pb->m[2] = matrix[1][0], pb->m[3] = matrix[1][1];
        }

        x += half_width;
        y += half_height;

        // Project Prism (Brennan 2026-12-10, day-45 review: big Pokemon "shrunk and brought too forward"): a battle
        // Pokemon's Black-White picture may be bigger than the game's 64x64 box, so its mask reaches `prismGrow`
        // texture pixels past the box on every side (screen margin twice that, for a shrunk affine sprite)
        int prismGrow = prismB != 0 ? gPrismOamGrow[i] : 0, prismM = prismGrow * 2;

        // Does this sprite actually draw on this scanline?
        if (vcount >= (y - half_height - prismM) && vcount < (y + half_height + prismM))
        {
            int local_y = (oam->mosaic == 1) ? applySpriteVerticalMosaicEffect(vcount) - y : vcount - y;
            int number  = oam->tileNum;
            int palette = oam->paletteNum;
            bool flipX  = !isAffine && ((oam->matrixNum >> 3) & 1);
            bool flipY  = !isAffine && ((oam->matrixNum >> 4) & 1);
            bool is8BPP  = oam->bpp & 1;

            for (int local_x = -half_width - prismM; local_x <= half_width + prismM; local_x++)
            {
                uint8_t *tiledata = (uint8_t *)objtiles;
                uint16_t *palette = (uint16_t *)(PLTT + 0x200);
                int local_mosaicX;
                int tex_x;
                int tex_y;

                unsigned int global_x = local_x + x;

                if (global_x < 0 || global_x >= DISPLAY_WIDTH)
                    continue;

                if (oam->mosaic == 1)
                {
                    //mosaic effect has to be applied to global coordinates otherwise the mosaic will scroll
                    local_mosaicX = applySpriteHorizontalMosaicEffect(global_x) - x;
                    tex_x = ((matrix[0][0] * local_mosaicX + matrix[0][1] * local_y) >> 8) + (width / 2);
                    tex_y = ((matrix[1][0] * local_mosaicX + matrix[1][1] * local_y) >> 8) + (height / 2);
                }else{
                    tex_x = ((matrix[0][0] * local_x + matrix[0][1] * local_y) >> 8) + (width / 2);
                    tex_y = ((matrix[1][0] * local_x + matrix[1][1] * local_y) >> 8) + (height / 2);
                }

                /* Check if transformed coordinates are inside bounds. */

                if (tex_x >= (int)width + prismGrow || tex_y >= (int)height + prismGrow || tex_x < -prismGrow || tex_y < -prismGrow)
                    continue;

                if (prismB != 0)
                {
                    // Project Prism: not drawn; its box marks where the Black/White sprite may show
                    if (!isObjWin)
                        scanline->prismLayers[oam->priority][global_x] = (uint8_t)(i + 1);
                    continue;
                }

                if (flipX)
                    tex_x = width  - tex_x - 1;
                if (flipY)
                    tex_y = height - tex_y - 1;

                int tile_x = tex_x % 8;
                int tile_y = tex_y % 8;
                int block_x = tex_x / 8;
                int block_y = tex_y / 8;
                int block_offset = ((block_y * (REG_DISPCNT & 0x40 ? (width / 8) : 16)) + block_x);
                uint16_t pixel = 0;

                if (!is8BPP)
                {
                    pixel = tiledata[(block_offset + oam->tileNum) * 32 + (tile_y * 4) + (tile_x / 2)];
                    if (tile_x & 1)
                        pixel >>= 4;
                    else
                        pixel &= 0xF;
                    palette += oam->paletteNum * 16;
                }
                else
                {
                    pixel = tiledata[(block_offset * 2 + oam->tileNum) * 32 + (tile_y * 8) + tile_x];
                }

                if (pixel != 0)
                {
                    uint16_t color = palette[pixel];
                    // ENG-SPRITES: a full-colour sprite tile is drawn with its own colours
                    if (!is8BPP && gHiColorActive)
                    {
                        u16 hiColor;
                        if (HiColor_ObjPixel(block_offset + oam->tileNum, tile_x, tile_y, oam->paletteNum, pixel, &hiColor))
                            color = hiColor;
                    }
                    
                    //if sprite mode is 2 then write to the window mask instead
                    if (isObjWin)
                    {
                        if (scanline->winMask[global_x] & WINMASK_WINOUT)
                        scanline->winMask[global_x] = (REG_WINOUT >> 8) & 0x3F;
                        continue;
                    }
                    //this code runs if pixel is to be drawn
                    if (global_x < DISPLAY_WIDTH && global_x >= 0)
                    {
                        //check if its enabled in the window (if window is enabled)
                        winShouldBlendPixel = (windowsEnabled == false || scanline->winMask[global_x] & WINMASK_CLR);
                        
                        //has to be separated from the blend mode switch statement because of OBJ semi transparancy feature
                        if ((blendMode == 1 && REG_BLDCNT & BLDCNT_TGT1_OBJ && winShouldBlendPixel) || isSemiTransparent)
                        {
                            uint16_t targetA = color;
                            uint16_t targetB = 0;
                            if (alphaBlendSelectTargetB(scanline, &targetB, oam->priority, 0, global_x, false))
                            {
                                color = alphaBlendColor(targetA, targetB);
                            }
                        }
                        else if (REG_BLDCNT & BLDCNT_TGT1_OBJ && winShouldBlendPixel)
                        {
                            switch (blendMode)
                            {
                            case 2:
                                color = alphaBrightnessIncrease(color);
                                break;
                            case 3:
                                color = alphaBrightnessDecrease(color);
                                break;
                            }
                        }
                        
                        //write pixel to pixel framebuffer
                        pixels[global_x] = color | (1 << 15);
                        scanline->prismLayers[oam->priority][global_x] = 0; // (in front of a battler drawn before it)
                    }
                }
            }
        }
    }
}

// Where each pixel of the last DrawFrame came from (3D view, battle transitions): 0 backdrop,
// 1-4 BG0-3, 5 a sprite, 6 a priority-0 sprite; and the brightness effect on it (+EVY lighter, -EVY darker, 0 none).
u8 gPcPixelSource[DISPLAY_WIDTH * DISPLAY_HEIGHT];
s8 gPcPixelFade[DISPLAY_WIDTH * DISPLAY_HEIGHT];
static u8 *sSourceRow;
static s8 *sFadeRow;

static void DrawScanline(uint16_t *pixels, uint16_t vcount)
{
    unsigned int mode = REG_DISPCNT & 3;
    unsigned char numOfBgs = (mode == 0 ? 4 : 3);
    int bgnum, prnum;
    struct scanlineData scanline;
    unsigned int blendMode = (REG_BLDCNT >> 6) & 3;
    unsigned int xpos;

    if (vcount < DISPLAY_HEIGHT)
    {
        // Project Prism: this line's colour effect, for the Black-White pictures (a transition fades line by line)
        gPrismFrame.lineBldcnt[vcount] = REG_BLDCNT;
        gPrismFrame.lineBldy[vcount] = REG_BLDY;
        gPrismFrame.lineSet = TRUE;
    }

    //initialize all priority bookkeeping data
    memset(scanline.layers, 0, sizeof(scanline.layers));
    memset(scanline.winMask, 0, sizeof(scanline.winMask));
    memset(scanline.spriteLayers, 0, sizeof(scanline.spriteLayers));
    memset(scanline.prismLayers, 0, sizeof(scanline.prismLayers));
    memset(scanline.prismBg, 0, sizeof(scanline.prismBg));
    memset(scanline.prismBgNear, 0, sizeof(scanline.prismBgNear));
    memset(scanline.prioritySortedBgsCount, 0, sizeof(scanline.prioritySortedBgsCount));
    uint8_t *prismRow = vcount < DISPLAY_HEIGHT ? gPrismFrame.mask[vcount] : NULL; // Project Prism
    if (prismRow != NULL)
        memset(prismRow, 0, DISPLAY_WIDTH);

    for (bgnum = 0; bgnum < numOfBgs; bgnum++)
    {
        uint16_t bgcnt = *(uint16_t*)(REG_ADDR_BG0CNT + bgnum * 2);
        uint16_t priority;
        scanline.bgcnts[bgnum] = bgcnt;
        scanline.bgtoprio[bgnum] = priority = (bgcnt & 3);
        
        char priorityCount = scanline.prioritySortedBgsCount[priority];
        scanline.prioritySortedBgs[priority][priorityCount] = bgnum;
        scanline.prioritySortedBgsCount[priority]++;
    }
    
    switch (mode)
    {
    case 0:
        // All backgrounds are text mode
        for (bgnum = 3; bgnum >= 0; bgnum--)
        {
            if (isbgEnabled(bgnum))
            {
                uint16_t bghoffs = *(uint16_t *)(REG_ADDR_BG0HOFS + bgnum * 4);
                uint16_t bgvoffs = *(uint16_t *)(REG_ADDR_BG0VOFS + bgnum * 4);
                
                RenderBGScanline(bgnum, scanline.bgcnts[bgnum], bghoffs, bgvoffs, vcount, scanline.layers[bgnum],
                                 scanline.prismBg[bgnum], scanline.prismBgNear[bgnum]);
            }
        }
        
        break;
    case 1:
        // BG2 is affine
        bgnum = 2;
        if (isbgEnabled(bgnum))
        {
            RenderRotScaleBGScanline(bgnum, scanline.bgcnts[bgnum], REG_BG2X, REG_BG2Y, vcount, scanline.layers[bgnum]);
        }
        // BG0 and BG1 are text mode
        for (bgnum = 1; bgnum >= 0; bgnum--)
        {
            if (isbgEnabled(bgnum))
            {
                uint16_t bghoffs = *(uint16_t *)(REG_ADDR_BG0HOFS + bgnum * 4);
                uint16_t bgvoffs = *(uint16_t *)(REG_ADDR_BG0VOFS + bgnum * 4);
                
                RenderBGScanline(bgnum, scanline.bgcnts[bgnum], bghoffs, bgvoffs, vcount, scanline.layers[bgnum],
                                 scanline.prismBg[bgnum], scanline.prismBgNear[bgnum]);
            }
        }
        break;
    default:
        DBGPRINTF("Video mode %u is unsupported.\n", mode);
        break;
    }
    
    bool windowsEnabled = false;
    uint16_t WIN0bottom, WIN0top, WIN0right, WIN0left;
    uint16_t WIN1bottom, WIN1top, WIN1right, WIN1left;
    bool WIN0enable, WIN1enable;
    WIN0enable = false;
    WIN1enable = false;

    //figure out if WIN0 masks on this scanline
    if (REG_DISPCNT & DISPCNT_WIN0_ON)
    {
        //acquire the window coordinates
        WIN0bottom = (REG_WIN0V & 0xFF); //y2;
        WIN0top = (REG_WIN0V & 0xFF00) >> 8; //y1;
        WIN0right = (REG_WIN0H & 0xFF); //x2
        WIN0left = (REG_WIN0H & 0xFF00) >> 8; //x1
        
        //figure out WIN Y wraparound and check bounds accordingly
        if (WIN0top > WIN0bottom) {
            if (vcount >= WIN0top || vcount < WIN0bottom)
                WIN0enable = true;
        } else {
            if (vcount >= WIN0top && vcount < WIN0bottom)
                WIN0enable = true;
        }
        
        windowsEnabled = true;
    }
    //figure out if WIN1 masks on this scanline
    if (REG_DISPCNT & DISPCNT_WIN1_ON)
    {
        WIN1bottom = (REG_WIN1V & 0xFF); //y2;
        WIN1top = (REG_WIN1V & 0xFF00) >> 8; //y1;
        WIN1right = (REG_WIN1H & 0xFF); //x2
        WIN1left = (REG_WIN1H & 0xFF00) >> 8; //x1
        
        if (WIN1top > WIN1bottom) {
            if (vcount >= WIN1top || vcount < WIN1bottom)
                WIN1enable = true;
        } else {
            if (vcount >= WIN1top && vcount < WIN1bottom)
                WIN1enable = true;
        }
        
        windowsEnabled = true;
    }
    //enable windows if OBJwin is enabled
    if (REG_DISPCNT & DISPCNT_OBJWIN_ON && REG_DISPCNT & DISPCNT_OBJ_ON)
    {
        windowsEnabled = true;
    }
    
    //draw to pixel mask
    if (windowsEnabled)
    {
        for (xpos = 0; xpos < DISPLAY_WIDTH; xpos++)
        {
            //win0 checks
            if (WIN0enable && winCheckHorizontalBounds(WIN0left, WIN0right, xpos))
                scanline.winMask[xpos] = REG_WININ & 0x3F;
            //win1 checks
            else if (WIN1enable && winCheckHorizontalBounds(WIN1left, WIN1right, xpos))
                scanline.winMask[xpos] = (REG_WININ >> 8) & 0x3F;
            else
                scanline.winMask[xpos] = (REG_WINOUT & 0x3F) | WINMASK_WINOUT;
        }
    }

    if (REG_DISPCNT & DISPCNT_OBJ_ON)
        DrawSprites(&scanline, vcount, windowsEnabled);

    //iterate trough every priority in order
    for (prnum = 3; prnum >= 0; prnum--)
    {
        for (int prsub = scanline.prioritySortedBgsCount[prnum] - 1; prsub >= 0; prsub--)
        {
            char bgnum = scanline.prioritySortedBgs[prnum][prsub];
            //if background is enabled then draw it
            if (isbgEnabled(bgnum))
            {
                uint16_t *src = scanline.layers[bgnum];
                const uint8_t *prismBgRow = scanline.prismBg[bgnum];
                const uint8_t *prismBgNearRow = scanline.prismBgNear[bgnum];
                //copy all pixels to framebuffer 
                for (xpos = 0; xpos < DISPLAY_WIDTH; xpos++)
                {
                    uint16_t color = src[xpos];
                    bool winEffectEnable = true;
                    
                    // Project Prism: a battler's copy on this BG: the front-most thing here so far, drawn by prism_bw.c
                    if (prismBgRow[xpos] != 0 && prismRow != NULL && !(windowsEnabled && !(scanline.winMask[xpos] & (1 << bgnum))))
                    {
                        uint8_t o = prismBgRow[xpos];
                        prismRow[xpos] = o;
                        gPrismFrame.any = TRUE;
                        if (windowsEnabled && !(scanline.winMask[xpos] & WINMASK_CLR))
                            gPrismFrame.fxOff[o - 1]++;
                        else
                            gPrismFrame.fxOn[o - 1]++;
                        if (!gPrismFrame.box[o - 1].seen)
                        {
                            struct PrismBox *pb = &gPrismFrame.box[o - 1];
                            int hofs = *(uint16_t *)(REG_ADDR_BG0HOFS + bgnum * 4) & 0x1FF;
                            int vofs = *(uint16_t *)(REG_ADDR_BG0VOFS + bgnum * 4) & 0x1FF;
                            int tx = (-hofs) & 0x1FF, ty = (-vofs) & 0x1FF;
                            pb->seen = TRUE;
                            pb->onBg = bgnum;
                            pb->x = (s16)(tx >= 256 ? tx - 512 : tx), pb->y = (s16)(ty >= 256 ? ty - 512 : ty);
                            pb->w = pb->h = 64;
                            pb->affine = pb->dbl = pb->flipX = pb->flipY = 0;
                            pb->semi = (((REG_BLDCNT >> 6) & 3) == 1 && (REG_BLDCNT & (1 << bgnum))) ? 1 : 0;
                            pb->prio = prnum, pb->pal = gPrismBgPal[bgnum];
                            pb->m[0] = pb->m[3] = 0x100, pb->m[1] = pb->m[2] = 0;
                        }
                        continue;
                    }
                    // (round the copy: where this BG shows nothing here - see-through, or hidden by a window - the
                    // picture may show, in front of what is behind; the game's own copy was no bigger than its box)
                    if (prismBgNearRow[xpos] != 0 && prismRow != NULL
                     && (!getAlphaBit(color) || (windowsEnabled && !(scanline.winMask[xpos] & (1 << bgnum)))))
                    {
                        prismRow[xpos] = prismBgNearRow[xpos];
                        gPrismFrame.any = TRUE;
                        gPrismFrame.fxOn[prismBgNearRow[xpos] - 1]++;
                        continue;
                    }
                    if (!getAlphaBit(color))
                        continue; //do nothing if alpha bit is not set
                    
                    if (windowsEnabled)
                    {
                        winEffectEnable = ((scanline.winMask[xpos] & WINMASK_CLR) >> 5);
                        //if bg is disabled inside the window then do not draw the pixel
                        if ( !(scanline.winMask[xpos] & 1 << bgnum) )
                            continue;
                    }
                    
                    sSourceRow[xpos] = 1 + bgnum;
                    sFadeRow[xpos] = 0;
                    //blending code
                    if (blendMode != 0 && REG_BLDCNT & (1 << bgnum) && winEffectEnable)
                    {
                        if (blendMode == 2 || blendMode == 3)
                        {
                            int evy = REG_BLDY & 0x1F;
                            if (evy > 16)
                                evy = 16;
                            sFadeRow[xpos] = (s8)(blendMode == 2 ? evy : -evy);
                        }
                        uint16_t targetA = color;
                        uint16_t targetB = 0;
                        char isSpriteBlendingEnabled;
                        
                        switch (blendMode)
                        {
                        case 1:
                            isSpriteBlendingEnabled = REG_BLDCNT & BLDCNT_TGT2_OBJ ? 1 : 0;
                            //find targetB and blend it
                            if (alphaBlendSelectTargetB(&scanline, &targetB, prnum, prsub+1, xpos, isSpriteBlendingEnabled))
                            {
                                color = alphaBlendColor(targetA, targetB);
                            }
                            break;
                        case 2:
                            color = alphaBrightnessIncrease(targetA);
                            break;
                        case 3:
                            color = alphaBrightnessDecrease(targetA);
                            break;
                        }
                    }
                    //write the pixel to scanline buffer output
                    pixels[xpos] = color;
                    if (prismRow != NULL)
                        prismRow[xpos] = 0;
                }
            }
        }
        //draw sprites on current priority
        uint16_t *src = scanline.spriteLayers[prnum];
        uint8_t *prismSrc = scanline.prismLayers[prnum];
        for (xpos = 0; xpos < DISPLAY_WIDTH; xpos++)
        {
            if (getAlphaBit(src[xpos]))
            {
                //check if sprite pixel draws inside window
                if (windowsEnabled && !(scanline.winMask[xpos] & WINMASK_OBJ))
                        continue;
                //draw the pixel
                pixels[xpos] = src[xpos];
                sSourceRow[xpos] = prnum == 0 ? 6 : 5; // 6: a sprite over everything (a transition's)
                sFadeRow[xpos] = 0;
                if (prismRow != NULL)
                    prismRow[xpos] = 0;
            }
            // Project Prism: a battler's box in front of what is here (a sprite behind it stays in the picture)
            if (prismSrc[xpos] != 0 && prismRow != NULL && !(windowsEnabled && !(scanline.winMask[xpos] & WINMASK_OBJ)))
            {
                prismRow[xpos] = prismSrc[xpos];
                gPrismFrame.any = TRUE;
                if (windowsEnabled && !(scanline.winMask[xpos] & WINMASK_CLR))
                    gPrismFrame.fxOff[prismSrc[xpos] - 1]++; // (a window keeps fades/blends off here: the starter's circle)
                else
                    gPrismFrame.fxOn[prismSrc[xpos] - 1]++;
            }
        }
    }
}

uint16_t *memsetu16(uint16_t *dst, uint16_t fill, size_t count)
{
    for (int i = 0; i < count; i++)
    {
        *dst++ = fill;
    }
}

// DLX-3: set when this frame's picture changed from line to line (HBlank/VCount interrupts or HBlank
// DMA): such a frame cannot be redrawn from the end-of-frame registers, so it gets no in-between frames.
bool gPcFrameHadLineEffects;
// Each line's BG1 scroll as the line was drawn (the battle transitions swirl, slice and ripple the field by
// moving its layers line by line; the 3D world is moved the same way - Emerald 3DS's TransitionBandAt).
s16 gPcLineScrollX[DISPLAY_HEIGHT], gPcLineScrollY[DISPLAY_HEIGHT];

// The display registers that shape the picture (DISPCNT and BG0CNT..BLDY, not VCOUNT/DISPSTAT).
static u8 sLine0Regs[0x56];
static void SnapRegs(u8 *out)
{
    memcpy(out, (const u8 *)&REG_DISPCNT, 4);
    memcpy(out + 4, (const u8 *)&REG_DISPCNT + 8, 0x56 - 8);
}

static bool LineEffectsOn(void)
{
    // a register changed since line 0 (an HBlank or VCount handler at work), or an HBlank DMA is set up
    u8 now[0x56];
    SnapRegs(now);
    if (memcmp(now, sLine0Regs, 0x56 - 4) != 0)
        return true;
    for (int n = 0; n < 4; n++)
    {
        u32 cnt = (&REG_DMA0CNT)[n * 3];
        if (((cnt >> 16) & DMA_ENABLE) && (((cnt >> 16) & DMA_START_MASK) >> 12) == DMA_HBLANK)
            return true;
    }
    return false;
}

// DLX-3: the frame again from the registers as they are now, with no interrupts or DMA (an in-between
// picture: the caller moves sprites and BG offsets first).
void DrawFramePlain(uint16_t *pixels)
{
    u16 vcount = REG_VCOUNT;
    HiColor_PrepareFrame();
    Prism_BeginPicture();
    for (int i = 0; i < DISPLAY_HEIGHT; i++)
    {
        REG_VCOUNT = i;
        unsigned int blendMode = (REG_BLDCNT >> 6) & 3;
        uint16_t backdropColor = *(uint16_t *)PLTT;
        if (REG_BLDCNT & BLDCNT_TGT1_BD)
        {
            if (blendMode == 2)
                backdropColor = alphaBrightnessIncrease(backdropColor);
            else if (blendMode == 3)
                backdropColor = alphaBrightnessDecrease(backdropColor);
        }
        memsetu16(&pixels[i * DISPLAY_WIDTH], backdropColor, DISPLAY_WIDTH);
        sSourceRow = &gPcPixelSource[i * DISPLAY_WIDTH];
        sFadeRow = &gPcPixelFade[i * DISPLAY_WIDTH];
        DrawScanline(&pixels[i * DISPLAY_WIDTH], i);
    }
    REG_VCOUNT = vcount;
}

void DrawFrame(uint16_t *pixels)
{
    int i;
    int j;
    SnapRegs(sLine0Regs);
    HiColor_PrepareFrame(); // ENG-SPRITES
    Prism_BeginPicture(); // Project Prism
    gPcFrameHadLineEffects = LineEffectsOn();
    for (i = 0; i < DISPLAY_HEIGHT; i++)
    {
        REG_VCOUNT = i;
        if(((REG_DISPSTAT >> 8) & 0xFF) == REG_VCOUNT)
        {
            REG_DISPSTAT |= INTR_FLAG_VCOUNT;
#ifdef __ANDROID__
            if (REG_IE & INTR_FLAG_VCOUNT)
#else
            if (REG_DISPSTAT & DISPSTAT_VCOUNT_INTR)
#endif
                    PcGuard_Call0(gIntrTable[0]);
        }

        // Render the backdrop color before the each individual scanline.
        // backdrop color brightness effects
        unsigned int blendMode = (REG_BLDCNT >> 6) & 3;
        uint16_t backdropColor = *(uint16_t *)PLTT;
        if (REG_BLDCNT & BLDCNT_TGT1_BD)
        {
            switch (blendMode)
            {
            case 2:
                backdropColor = alphaBrightnessIncrease(backdropColor);
                break;
            case 3:
                backdropColor = alphaBrightnessDecrease(backdropColor);
                break;
            }
        }

        memsetu16(&pixels[i * DISPLAY_WIDTH], backdropColor, DISPLAY_WIDTH);
        sSourceRow = &gPcPixelSource[i * DISPLAY_WIDTH];
        sFadeRow = &gPcPixelFade[i * DISPLAY_WIDTH];
        memset(sSourceRow, 0, DISPLAY_WIDTH);
        memset(sFadeRow, 0, DISPLAY_WIDTH);
        gPcLineScrollX[i] = (s16)REG_BG1HOFS;
        gPcLineScrollY[i] = (s16)REG_BG1VOFS;
        DrawScanline(&pixels[i * DISPLAY_WIDTH], i);
        if (!gPcFrameHadLineEffects && LineEffectsOn())
            gPcFrameHadLineEffects = true;
        
        REG_DISPSTAT |= INTR_FLAG_HBLANK;

        RunDMAs(DMA_HBLANK);
        
        if (REG_DISPSTAT & DISPSTAT_HBLANK_INTR)
            PcGuard_Call0(gIntrTable[3]);

        REG_DISPSTAT &= ~INTR_FLAG_HBLANK;
        REG_DISPSTAT &= ~INTR_FLAG_VCOUNT;
    }
}
#endif
