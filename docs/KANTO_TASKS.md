# Project ARIA — Kanto task list

Owner's handoff list for the Kanto expansion. To hand work to any AI, say:
**"Continue Project ARIA"** (repo `Treston12360/Pokemon-Emerald-Wallys-Journey`, file `docs/KANTO_TASKS.md`).

> **Build gotcha (2026-11-14):** after changing map scripts/text, run `make release`, then `touch data/*.s` before
> `make -f Makefile.pc`. The PC build doesn't see changes in files that `data/*.s` include, so it can say
> "Nothing to be done" and keep the old text. Check the binary's time before testing. Same for graphics: after
> changing a PNG, delete its build/assets/... file and touch the .c file that includes it.

## Rules for every session (people and AIs)

1. Read first, in order: `docs/KANTO_PROJECT_ARIA.md` (story + design, every owner decision),
   `docs/kanto_mockups/README.md` (mockups, test harness, Crossroads references),
   `docs/PROJECT_PC_PORT.md` (build/test), `docs/WALLY_JOURNEY_OWNER_REQUIREMENTS.md` (owner rules).
2. Work on branch **`kanto-port`**. More than one person/AI works on this: `git fetch` and rebase before every
   push, and push small commits often.
3. Pick the **first unchecked task** below (or the one marked WIP). Mark it `WIP (who, date)` and push before
   starting, so nobody else starts the same task.
4. When a task is done and tested: change `[ ]` to `[x]`, add the date and commit hash, and push **in the
   same push** as the work. If you only got partway, leave it unchecked and write exactly where you stopped.
5. Owner rules: the game is the Windows .exe — no GBA ROM is made or tested any more (AGENTS.md); old GBA saves
   must still import; show the owner pictures and ask before new wording or visual
   changes; no new hand-drawn art (recolours OK); the level curve must be checked with the simulator.
6. **No story spoilers in chat** (AGENTS.md): one of the owners does not want the story spoiled. Report work
   without plot details; put story questions in `docs/KANTO_STORY_QUESTIONS.md`, not in the chat.
   New decisions from the owner go into `docs/KANTO_PROJECT_ARIA.md` right away.
7. Credit: the Kanto-in-Emerald port follows Pokémon Crossroads (github.com/eonlynx/pokecrossroads,
   Beta 1.4, permission from eonlynx). Read their code for each step; don't copy files wholesale — we are
   on pokeemerald-expansion 1.17.2, they are on a newer snapshot.
8. **New maps/layouts are APPENDED, never inserted** (learned 2026-11-30): a save keeps the layout *number*
   and the 3D data (`pc_data/voxel/buildings.bin`) is keyed by it, so inserting into `layouts.json` shifts every
   later layout. Append to the end of `layouts.json` and to the end of the map group. (Ch. 11's vault was
   inserted after the Hall of Fame in v0.12.8; `LoadSaveblockMapHeader` in `src/overworld.c` now falls back to
   the map's own layout when a save's number isn't one scripts really swap in.)

## Phase 1 — Get Kanto into the Emerald build (port from Crossroads)

- [x] **K1. Compile Kanto maps.** Done 2026-11-13 (Claude session 019khs4X). mapjson filters and the `.if IS_FRLG`
      in `event_scripts.s` removed (as Crossroads); FRLG tilesets (`src/data/tilesets/*.h`) and FRLG object-event
      graphics (`src/data/object_events/*.h`, palettes in `event_object_movement.c`) always built; FRLG flags given
      real ids at `KANTO_FLAGS_START` (0x1000) kept in the new PC-only save block `SaveBlockPC` (no size limit,
      stored after the 128 KB GBA image in the .sav — old GBA saves load with Kanto clear); Celadon Game Corner
      coin checks written without spaces for the PC assembler. Data build and Windows/Linux build link.
- [x] **K2. Tilesets load.** Done 2026-11-13 (Claude session 014PwRDj). 2D needed nothing: the engine already
      takes the split from `mapLayout->isFrlg` (`fieldmap.c`), and the zoomed-out view asks the same functions.
      The 3D view had Emerald's split (512 metatiles / 512 tiles / 6 palettes) and 16-bit attributes fixed in:
      now `Voxel_IsFrlg` / `Voxel_PrimaryMetatiles` / `Voxel_PrimaryTiles` / `Voxel_PrimaryPals` (`voxel_world.c`,
      a tile set is noted as Kanto's when a map using it is placed) are used by `voxel_world.c`, `voxel_atlas.c`
      (`AtlasSource.split*`) and the door picture in `voxel_entities.c`; Kanto's 32-bit attributes are handed on
      in Emerald's 16-bit form.
- [x] **K3. Warp into Pallet Town works.** Done 2026-11-13 (sessions 019khs4X + 014PwRDj). Checked by test script
      (`warp G N X Y`, pictures looked at), 2D: Pallet, Viridian, Pewter, Cerulean, Lavender, Vermilion, Celadon,
      Fuchsia, Cinnabar, Saffron, Indigo Plateau, Routes 1 and 22, Viridian Forest, Mt. Moon 1F, Rock Tunnel 1F
      (dark, needs Flash, as FRLG), Seafoam 1F, Pokémon Tower 1F, Silph Co. 1F, the player's house, Viridian
      Pokémon Center — all load with the right tiles and people, no crash. 3D: Pallet, Viridian, Vermilion,
      Celadon, Route 1, Mt. Moon, Seafoam, Pokémon Tower, Silph Co., the Pokémon Center draw with the right
      tiles, **flat** (no building, tree or height data for Kanto yet: that is K7).
      Seen on the way: FRLG's own story scripts still fire (Bill talks on arriving in Cerulean) — S0.
      **Build note:** after `make release` regenerates the map data, the PC build does not notice
      (`Makefile.pc` has `.SECONDARY`): delete `build/pc-linux32/data/*.o`, `build/pc-win32/data/*.o` and the
      exe, run `make -f Makefile.pc WIN=0 linux-data -j8` on its own first (run under `-j16` from the Windows
      build it races), then the Windows build. Symptom of stale data: crash in `Overworld_GetMapHeaderByGroupAndId`.
- [x] **K4. Flags, vars and save space.** Done 2026-11-13 (Claude session 014PwRDj; flags were K1's). Kanto has its
      own numbers and its own room in the PC save block (`struct SaveBlockPC`, `include/global.h`; grows at the end):
      - **Flags** `KANTO_FLAGS_START` 0x1000 (768) -> `kantoFlags` (K1).
      - **Vars**: FireRed's vars sat on Emerald's numbers (both from 0x4020). The 211 FireRed-only ones are now
        `KANTO_VAR(0x40NN)` = 0x5000 + NN (`include/constants/vars_frlg.h`) -> `kantoVars[256]`
        (`GetVarPointer`); names Emerald also has stay Emerald's var. The script macros that tell a var from a
        number (`setvar` warning, `copyvar`, `compare`, `asm/macros/event.inc`) know the Kanto range.
      - **Trainers**: FireRed's ids 1-623 were Hoenn trainers' ids. Now `KANTO_TRAINER(n)` = 2048 + n
        (`include/constants/opponents_frlg.h`), `TRAINERS_COUNT` 2816, both `.party` files in `gTrainers`
        (`src/data.c`), "defeated" flags -> `kantoTrainerFlags` (`battle_setup.c` TrainerFlagGet/Write).
      - These constants pass through the script assembler's macros: **no spaces inside them**, and script
        arguments need their commas (one FRLG script had none).
      - Checked with the new test-script command `state WHAT ID [VALUE]` (var / flag / trainer / save; answers
        in `state.log`): an old GBA-size save loads with Kanto all clear; writing Kanto var 0x5050, flag 0x1003
        and trainer 2362 leaves Emerald's var 0x4050 and trainer 314 alone; after saving (file grows by the PC
        block) and loading again all of them are still set. `trainerbattle 2362` is Leader Brock with his
        FireRed team.
- [x] **K5. Kanto scripts, specials, object events, heal locations, wild encounters, trainers work.** Done 2026-11-13
      (session 019khs4X). Checked in game: Route 1 wild battle (FireRed's table, Lv3 Rattata), Viridian Pokémon
      Center nurse (full heal script), Viridian Forest Bug Catcher Rick (sight, intro, battle), walking into the
      Viridian Pokémon Center door. Changes: FireRed's wild tables built in (`tools/wild_encounters/
      wild_encounters_to_header.py`, as Crossroads `FRLG_KANTO_MAP_WILD_PKMN = FIRE_RED`; LeafGreen's left out);
      both games' door animations (`field_door.c`, matched by tileset); new `IN_KANTO_MAP` (run-time "this map is
      FireRed's", `global.fieldmap.h`) instead of `IS_FRLG` for: Pokémon Center PCs, cycling/surf music, TV/food/
      machine signs, the after-white-out heal script, Safari Zone steps window and step count, the {REGION} text;
      new special `IsInKantoMap` used by `data/scripts/safari_zone.inc` (which Safari Zone to leave to); Route 5
      day care kept in `SaveBlockPC.route5DayCareMon`.
      **Left on purpose (later tasks):** `{RIVAL}` text still gives May/Brendan (rival name is story, S0); the PC is
      still "Lanette's PC" in Kanto (wording — ask owner); HM rule changed since (owner 2026-11-13): Kanto HMs come from Kanto Gym Leaders and need Kanto badges (Fly always works) — new task S-HM below;
      Trainer Tower / Sevii code still `IS_FRLG` (Sevii decided later); cable club attendants Emerald's.
- [x] **K6. Region-aware Fly and region map.** Done 2026-11-13 (session 019khs4X). Owner's choice: "switch on the
      map" — the Fly map opens on the region you are in; **L or R flips to the other region** once one of that
      region's fly spots has been visited (until then the button does nothing). Ported from Crossroads' Flight Call
      (`sUseForcedFlightRegion`, `GetActiveRegionMapType`, `InitMapForForcedFlightRegion` in `src/region_map.c`),
      no key item; normal Fly. No player head is drawn on the other region's map. Checked in game: Dewford → Fly
      map → R shows Kanto (Pallet Town) → L back to Hoenn; R then A on Pallet Town flies there. Test-script command
      `flymap` opens the Fly map from the field. Not done: no on-screen hint that L/R switch (wording/visual — ask
      the owner first).
- [ ] **K7. Kanto in 3D.** Seen 2026-11-14 (Windows build, 3D): Oak's lab shows the three starter Poké Balls on the
      table in 3D although their objects are hidden (2D is right) — check the 3D entity code honours hide flags.
       PAUSED 2026-11-13 (owner: story first, then 3D). Also done: `voxel_cells.py` reads FireRed's 32-bit attributes and 640 split (`split_for`, `read_attr16`), water lookups in relief fixes / buildings too. Done so far: the 3DS generators' map reader
      reads FireRed layouts (`layout_version: frlg` → 640/640 split, 7 palettes, `*_frlg` tileset folders;
      `voxel_building.py` LayoutArt, `dump_region_art.py` Tilesets — in `tools/voxel3ds/our_changes.patch`); Pallet
      Town composes correctly. **Left (big):** the rest of the generators still assume 512 (`NUM_PRIMARY` in
      `voxel_cells.py`, `voxel_terraces.py`, `gen_voxel_relief.py`, `voxel_bridge.py`, `gen_voxel_buildings.py`,
      `voxel_relief_fixes.py`) and their tree/cliff/rock tables are Emerald's metatiles; Kanto's buildings and rooms
      need modelling in `voxel_building_specs.py` the 3DS way (the 3DS port never did Kanto). Then regenerate
      relief/trees/buildings and check Pallet, Viridian etc. in 3D.
      **Restarted 2026-11-30 (owner's overnight order).** Done so far:
      - **Trees:** FireRed's 2x2 tree stands as a crown card (voxel_tree.c `KantoTreePart`/`kKantoTree`; tree texture
        256x256 via `tools/voxel3ds/kanto_trees.py`). Checked: Pallet, Route 1; Route 101 unchanged.
      - **Buildings + rooms:** `tools/voxel3ds/k7_kanto.patch` (on top of our_changes.patch) adds
        `3ds_port/scripts/kanto_specs.py`: every FireRed indoor layout up to 24x32 gets its room's shell (back wall,
        side walls dressed with its most common wall column) and its furniture blocks (blocked rectangles 2+ cells
        wide, one row taller when drawn so); every town's buildings are boxes that are their drawing in the GBA
        projection (auto-found blocked masses, by hand for Celadon/Saffron/Fuchsia/Cinnabar/Cerulean - `MANUAL`).
        **Correction 2026-12-09 (owner caught it: "the pc is flat"): the town boxes never shipped.** `kanto_specs.make()`
        had a second `out = []` before the rooms, so every run that made rooms (all of them) threw the towns' boxes
        away; buildings.bin had 0 placements on all 72 outdoor Kanto layouts in every version since cb67ecfd97, and
        every building outside stood flat in 3D. The line said "every town's buildings are boxes" without anyone
        looking at a town in 3D. Fixed in k7_kanto.patch; the boxes are made with `KANTO_ONLY=1 KANTO_INTERIORS=0
        gen_voxel_buildings.py --output DONOR` (12 s; `--verify` also lists the Hoenn allowances it did not lint) and
        spliced with `splice_kanto.py` (only the outdoor layouts are in that donor, so the rooms stay byte for byte).
        **Then the boxes were replaced (2026-12-09, owner: "Get all towns done"; "the roofs messed up, the fences and
        mailbox are flat when they should be 3d"):** every town building is built with Emerald 3DS's own builders
        (voxel_building_specs: `pitched_house`, `GableRoof`, `flat_block`/`flat_part`, `Frustum`, `Prism` with
        Proj/Tile/Band edges, `Vault`, `SectionPrism`, `PlanPrism`), one kind per drawing in `kanto_specs._families`
        (name, layout, rectangle, rows matched, parts, exact rectangles), found wherever its metatiles are drawn
        (`ANYWHERE`: by its pixels in every Sevii island's own tiles; Five Island's harbour bridges are painted dark,
        a kind of their own). A building a map's edge cuts is built in two, each map its part, the walls running
        to the edge (`gable_house(cut=)`: Five Island's purple house, its east two columns the Meadow's; the
        `ONLY_HERE` kinds). Each kind's real depth is its collision rows
        (a blocked row 0 is often a tree or fence, not the building). Every kind passes `--verify`: exact 0/0/0 and
        texel density 0. A box (`kanto_box`) is made only for a building no kind draws, and stands only where no kind
        stands (`kanto_one_box_each`); three are left, all on routes: Route 10's Power Plant (2,33), the Pokemon
        Tower's top rows drawn on Route 10 (15,73), Bill's cottage on Route 25 (49,0). Count and overlaps:
        `coverage.py` (session scratch; 1284 Kanto placements modelled, 3 boxes, no cell stood on twice).
        Fences: FireRed's grey picket fence post by post with `voxel_fence.py` as Emerald 3DS builds the General's
        (`KANTO_FENCE_POSTS`, the General's metatiles with a post's cap drawn, `KANTO_FENCE_ALSO` in towns' own
        tiles); FireRed draws the fence down a column 4 wide, so that is a railing band 10 high read column by column
        as Emerald 3DS reads Lilycove's railings (`kanto_fence_column`); its first and last posts are drawn in the
        corners' own cells (`KANTO_COLUMN_ENDS`): the column takes those pixels (component `part`, a `keep` per
        metatile; `seam_art` masks a corner cell the same way; a 2-row end past a block's seam is judged in the block
        north, which draws it, and an empty block is not placed), the row's fence leaves them (`leave`: kept in its
        texture, not laid on the ground nor judged; a corner post's foot read down its outline where the column's
        post covers its middle - `voxel_fence._foot`). Log fences log by log (`KANTO_LOG_POSTS`, voxel_fence kind
        "log", as Mauville's stakes). Fuchsia's fence round the pond is the same fence drawn whole on the bottom
        layer of Fuchsia's tiles (`kanto_fence_fuchsia`, voxel_fence `lower`: the posts' outline and shadow read off
        that layer too; its column `kanto_fence_column_fuchsia`). Saffron's blue iron railings as Emerald 3DS's
        Lilycove/Rustboro railings (`kanto_railing_saffron`: height 12, hull 12, bridge 3, the row's bars on a
        column's sides), Fuchsia's pen walls and grey panel walls as Petalburg's hedges (`kanto_wall_fuchsia`,
        11 high); a run ending within `height` rows past a block's seam is judged in the block north, which draws
        it (as for the column's ends). Pallet's mailboxes: boxes (`kanto_mailbox_pallet`; the same mailbox drawn in other towns' tiles found by its pixels: Saffron, Fuchsia, Four Island, Five Island's resort, Route 25). Generator changes, all
        marked `WJ (Project ARIA K7)` and leaving Hoenn's output as it was: `flat_block(back=16)` (a block whose
        collision starts at its drawing's top row stands back to Z 0), `_canonical_at` ignores Kanto boxes, a Kanto
        kind is matched by pixels only in another island's tiles (`strict`), component `part`/`leave`. Donor:
        `KANTO_ONLY=1 KANTO_INTERIORS=0 gen_voxel_buildings.py --output DONOR` (35 s; `--verify` lists every model
        but also fails on the Hoenn rooms' lint allowances, which KANTO_ONLY does not build, and on the box
        fallbacks, which are never exact), then `splice_kanto.py pc_data/voxel/buildings.bin DONOR OUT`: 59 outdoor
        layouts, 1287 placements. Not modelled yet (no building, no fence): statues, bollards, small bushes
        and cut trees, Two Island's market stalls, Cerulean's bridge sides, Celadon's fountain. (2026-12-10: the
        bushes, the bollard-like posts and the market are done - "Town props" below.)
        **Route buildings (2026-12-10, owner: "Route buildings, Town props, Mountains"):** the last three boxes are
        built with Emerald 3DS's builders: Route 10's Power Plant (`power_plant`: PlanPrism walls on its plan, the
        roof a PlanTop strip, its four turbines with their cradles and the four pylons flat_block units; the cliff
        behind it and the cells its turbines' tops are drawn over keep the relief: `relief_bare`, as Verdanturf's
        battle tent), the Pokemon Tower (`lavender_tower`: an octagonal plan, StoreyWalls dressed with the drawn
        wall, a ProjLathe dome and spire; its texture holds Route 10's drawing of its top over Lavender's; on
        Route 10 the top's cells stand over nothing (`kanto_tower_seam`), the model standing in Lavender draws them
        across the seam; judged on Route 10's drawing by `tools/voxel3ds/tower_top_check.py`), Bill's cottage
        (`bill_cottage`, a VaultCourse roof). All exact; no Kanto building is a box any more (coverage: 1374
        placements modelled, 0 boxes, no cell stood on twice). The game's ground variants are raised 160 -> 320
        (voxel_atlas.h `VOXEL_VARIANTS`, the generator's `MAX_VARIANTS`; NO LIMITS): Hoenn uses 132, Kanto 57;
        splice_kanto.py stops if they pass it. Generator (WJ-marked, Hoenn's output unchanged):
        `find_placements`/`same_building_pixels` skip texels past a model's texture (export compacts it; a model
        of bare cells only has none).
        **Town props (2026-12-10):** each as Emerald 3DS builds the same thing in Hoenn - the round bush (Viridian's,
        and the same bush in other towns' tiles: 203 placements in 18 maps) as Slateport's bush (ProjDome, cut to its
        drawing); the Indigo Plateau's white posts (12, and 65 on Route 23) as Slateport's bollard (ProjLathe);
        FireRed's low hedges (`kanto_hedge`, General_Frlg 0x13D-0x13F: Cerulean, Vermilion, Routes 13/24/25 draw them)
        read column by column as Petalburg's hedges; Two Island's market as Slateport's: the stall an Awning lifted 12
        (people walk under it), its crates, crate stack and TV as the market's crates (components, `upper`), its jars
        and flower baskets as the urn and the baskets (voxel_props objects `kanto_jar`, `kanto_basket`: the upper
        layer alone, found by their tiles, each on its cell's own ground - so both jars stand, each drawn on a
        different floor); Cerulean's parked bicycles as Rydel's (a card at the wheels' foot; a prop,
        `kanto_bike_cerulean`, so that each of its two cells keeps its own ground - the path's edge and the grass;
        generator fix, WJ-marked: `prop_specs`' card - no Emerald prop is one - is read off the drawing, not off the
        prop texture's three bands, which stood it three cells tall); FireRed's rocks in the sea as the General's
        `sea_rock` (a Mound, its foam laid on the water, the water round it the map's own: `kanto_sea_rock` tiles
        420-423 and `kanto_sea_rock_round` 173/174 over 189/190: 2021 of them in 33 maps, 6 of those FireRed's unused
        prototype maps); Celadon's fountain as Rustboro's (`celadon_fountain`: a round basin of PlanPrism/PlanRing,
        its jet the reference's card on a band of its own - FireRed's five frames are none of them the tileset's own
        drawing, which the texture holds; the PC renderer does not redraw live texels, so the jet stands still in 3D,
        as Rustboro's does - 2026-12-10: both move now, see "Fountain jets" below). Every one exact. Donor: 909 models; spliced: 76 outdoor layouts, 3634 placements, 217
        ground variants (of 320).
        **Renderer fixes (2026-12-10, voxel_world.c, WJ-marked):** the PC build never registered `VariantFits`
        (3DS-only), so a cell on a ground variant took the first variant of its metatile number and quarters in any
        map's tileset: Two Island's baskets (0x2BB) took Route 10's variant and a jar (0x2BC) Sky Pillar's, which
        their atlas never composes - a hole under them. Now registered on the PC too, FireRed's 640 primary metatiles
        counted. And a map whose FireRed trees lie on the General's grass 001 without painting any 001 itself (Two
        Island) grew its atlas every frame (the log's "atlas lacks metatile 1 of 37:13: grown", 547 times in one short
        visit): `AtlasCovers` asks for a tree cell's ground, `VoxelWorld_MarkUsedMetatiles` never marked it; it does
        now.
        Seen in the Wine shots: the flat tops of small models (Indigo's posts, the crates' lids, the fountain's rim)
        come out dark - Hoenn's Slateport market does the same (its crates, urns and baskets), so it is the renderer's
        lighting, not these models. (2026-12-10, looked into: a model copied into its map's chunks is shaded by
        `VoxelLighting_ModelShade` as the 3DS shades every model - the sun north-west, a face turned to the camera in
        its shade, which Gamma's lighting draws in the shadow's cool tint: the dark green of the round posts and the
        dock lights' towers. A model drawn from its own mesh (static: the statues, the sea rocks, Slateport's urns)
        is not shaded on the PC - `voxel_gl.c` `StaticModel` keeps its baked shade, where the 3DS's
        `StaticBuildSlice` applies the same `VoxelLighting_ModelShade` - so on the PC those look brighter than the
        3DS draws them. That upload is in Brennan's claim (POL-8/39): told the owner.) **Tried 2026-12-10 with
        Brennan's OK (through the owner: "He's said it's ok"), then undone on the owner's word:** `StaticModel` gave a
        lit model's triangles `VoxelLighting_ModelShade` as the 3DS's `StaticBuildSlice` does (the Gamma switch
        freeing the lit ones, as `StaticMeshesRelight`). In Wine 3D the statues at Indigo and on Route 23 came out
        like the posts - dark green on the side facing the camera, Gamma's sun being behind the scene - and the sea
        rocks a little darker in front. From the before/after pictures the owner first said "Keep it", then **"No
        make them grey again sorry"**: taken out before it was pushed. The PC keeps a static model's drawn shades,
        unlike the 3DS, on the owner's word - ask him before porting that shading again.
        **No-reference pieces (2026-12-10, owner: "Stand them up, pictures first" - each as the nearest Emerald 3DS
        piece; from the pictures, owner: "Good, push it all"):** every model exact against its drawing.
        - The statues: 39 (`voxel_props` objects `kanto_statue` - 6 at Indigo, 6 on Route 23 - and
          `kanto_statue_pillar` - Route 23's 27 in front of a gate wall's pillar, whose orange foot is drawn in the
          head's own tiles): the museum statue's build (`voxel_building_specs` museum_1f `statue_h` on
          `statue_h_base`): a box pedestal 16 x 13 x 12 (its top runs back to row 7, where the figure is first drawn
          the pedestal's whole width; deeper, it showed behind the head where the drawing has the ground), the figure
          turned on it (`lathe_fit`). The pillar's pixels in the head's tiles are not the statue's (generator, WJ:
          `prop_specs` `not_own`): laid flat on the head cell's ground as a patch while the wall was flat; since
          Route 23's walls stand (below) the pillar draws them (`not_own_ground` False). A new prop shape "parts"
          (WJ: parts made from the drawing by the spec's own function).
        - Vermilion's gate (3: the south pier, the east pier - walked under there - and the S.S. Anne's dock):
          Slateport's awning's front without its roof, none being drawn (`GateFront`: the board lifted 12 along the
          line of sight as the awning is, its back the board seen from behind, its posts flat cards with their
          brackets, standing 12 south of where drawn as the awning's do; judged down to the posts' shafts).
        - Vermilion's two dock lights: a turned tower (`lathe_fit`, 10 rings) on a box plinth, as Slateport's stone
          lantern is turned; the plinth's top laid from a band of the texture under the tower (no tower colour on
          it). Each cell on its own ground as a prop stands (spec "at" + "quads": the sea animates round it in its
          own lighter shades, the pier's edge stays) - a ground patch would have been a still picture of the sea.
        - Indigo's stairs: the walls down both sides 11 high (their fronts at Route 23's rows 21-31), across the
          Indigo/Route 23 seam (`kanto_indigo_stairs` on Indigo, `kanto_indigo_stairs_end` on Route 23, whose
          texture holds Indigo's last 11 rows of the walls' tops: its walls reach back over the seam - checked
          against Indigo's drawing, 352 of 352 pixels); the four pillars 22 high on the walls; the two arches on the
          pillars' caps 33 up, walked under, their openings the drawing's own; the small statues on the walls' south
          ends turned as the big ones. The walls' tops under the pillars and statues laid from a band of their own.
        **Route 23's walls (2026-12-10, owner: "Stand them up" - Hoenn has nothing like them, so pictures first):**
        the gates the road to the League passes through (stone courses between round pillars, a band at their foot -
        the pillars' orange bases, a tan band with doors - an arch over each gateway) and the walls down the route's
        sides and round its water, seen from above: 11 walls, flat in 3D before (the relief reads them as ground).
        Read from the drawing by `kanto_specs.r23_walls` (the Indigo tileset's pixels on the upper layer, the
        statues' apart but the pillar pixels in their heads; one wall per connected stretch with a pillar in it) and
        built by `r23_wall_parts`, each piece as the nearest Emerald 3DS one: every column of a wall stands 68 high
        at the foot of its drawn run, a pillar's 75 (7 over the wall, the drawing's round cap), the rest of the run
        its top back to its first row - so the gates, 72 rows drawn, are 68 high and 4 thick, the thicker gates
        (88-168 rows) 68 high with tops 16-96 deep, the long walls down the sides 68 high with their tops the
        length of the wall, the pillar strips on them ridges 7 over it. Columns alike (one foot, first rows within
        4) are one box as flat_block's unit (front and top projected, the back too, seen only through the top's cut
        corners); a pillar a statue stands in front of is drawn down to the statue's head - it stands in line with
        its gate's other pillars. Each arch is one card over the gateway (its rows, its columns) standing in the
        line of the pillars' fronts beside it, as Vermilion's gate board, its back a quarter pixel behind - walked
        under. The sides, never drawn, are dressed with a stretch of a gate's front without its door (a wall's)
        or the pillar's own shaft (a pillar's). Placed where read (spec "at"), every cell on its own ground less the
        wall's quarters, its cells the wall's own tiles' ("owned": a statue's cell in its rectangle is the statue's;
        "not_canonical", generator WJ: the corner cell of wall 0's rectangle is a rock's, still found there). All
        11 exact (0/0/0, density 0); 17k triangles in all. Ground variants: 355 with Kanto's (`VOXEL_VARIANTS` 320 ->
        480 in voxel_atlas.h and the generator's `MAX_VARIANTS`, NO LIMITS; 480 keeps the atlas at 4 pages).
        Tested in Wine 3D (rows 0-127: the test script's warp takes a row under 128, the game's warp numbers being
        signed bytes - the gates at rows 135-149 were seen in the generator's previews only): the gates stand with
        their arches, the player walks north under one past its guard, the statues stand in front of the pillars,
        the walls round the water and down the sides stand; their long sides, never drawn, came out dark green in
        Gamma's shade as every model's sides do. 2D as before. From the pictures, owner: **"Push as shown"**, the
        long walls' sides **"Make them lighter"** (only these walls'): their sides are written with shade 1.5
        (`R23_SIDE_SHADE`, the walls drawn from their own meshes - spec "static" - so the PC keeps it) and the PC's
        Gamma light reads a shade over 1 as a fill light of that much more (`voxel_gl.c`: the sun term
        `max(dot(n, sunDir), 0) * min(shade, 1) + max(shade - 1, 0)`; the plain light `min(shade, 1)`; every other
        face's shade is 1 or under, unchanged). Seen in Wine 3D: the long sides light grey, an orange band at
        their foot (the pillars' bases). In pc_data/voxel/buildings.bin.
        **Nugget Bridge (2026-12-10, owner: "Raise the whole deck" - as Route 110's cycling road):** drawn on the
        upper layer over the grass (Route 24 9-13 x 17-39, Cerulean 21-25 x 0-4), walked at elevation 3. Its south
        steps measure it - four of 2 px - so the deck stands 8 px up, its drawing laid on it 8 rows south of where
        drawn (v = z - y), as the cycling road's: blocks of two cells placed at each (`kanto_nugget_bridge`, 11 on
        Route 24 and one on Cerulean; Cerulean's rows 0-1 drawn with the ledge's end, `_ledge`), the posts' row a
        pixel wider each side as drawn; the north end a ramp up from the path (`ProjRamp`, projected), the south end
        the four steps between the stringers. Every cell on its own ground (spec "at" + "quads"). Walkers are lifted
        by deck cells as on the cycling road (`kanto_specs.deck_table`: 84 cells, elevation 0 - nothing passes
        under; the generator writes them, `kanto_deck_table`, WJ; splice_kanto.py takes FireRed layouts' deck cells
        from the donor and keeps the table sorted). All four kinds exact.
        **Relief fix (2026-12-10):** the walker on the bridge stood sunk in its deck: the K7 mountains relief
        (6304e02343) had read the walkway's planks as falling ground - every cell 0 at its north edge, -12 at its
        south (Route 24 10-12 x 17-39, Cerulean 22-24 x 0-3) - so a walker dipped 6 px each cell even on the flat
        bridge before; the same on Indigo's stairs (10-12 x 15 and 19). The models own those cells (the relief is not
        drawn there), so they are set level (`tools/voxel3ds/patch_relief_cells.py`, as POL-5 did for Trainer Hill's
        door): 86 cells. Other Kanto maps have cells under 0 too (mountain maps, Four Island, Sevault Canyon...) - not
        looked at. **Whoever regenerates relief.bin must patch these again** (README).
        Tested in Wine 3D: the player and the bridge's trainers stand on the deck (Route 24, the ramp, Cerulean by
        the steps); Route 110's cycling road lifts its walkers on the PC the same way; Indigo's stairs without the
        dip. 2D: Route 24, Indigo, Vermilion as before.
        **Fountain jets (2026-12-10, owner: "Make them move"):** a model's texels drawn from tiles the game animates
        (the generator's ANIM table: Rustboro's jet, Celadon's) were redrawn only on the 3DS (ctr_voxel.c
        `AnimateBuildings`); the PC renderer never did, so both jets stood still in 3D. Now it does as the 3DS does
        (`voxel_gl.c` `AnimateBuildingTexels`, from `AnimateAtlasTiles` on the quiet frame after the game writes its
        animated tiles): each run of the current map's layout that reads a tile just written is composed again
        (`VoxelBuildings_ComposeAnimRunRaw`, new: not graded - the PC seasons a page's colours before grading them),
        seasoned, graded and laid over its 8x8 blocks of the page's texture. The maps beside it keep the frame they
        were drawn with (VRAM holds the current map's tiles only), as on the 3DS. Celadon's four runs came with the
        donor but the splice dropped them: `splice_kanto.py` carries FireRed layouts' runs now (README). Tested in
        Wine 3D: both jets change from frame to frame (Celadon's band runs down the column, Rustboro's spray
        flickers), the colours right; 2D as before.
        (Cerulean's "lamp post" at 41,11, first on the no-reference list, is the top post of a fence down a column -
        0x0EF over 0x0F4 - which kanto_fence_column stands already.)
        **Signs (2026-12-09, fixed):** `pc_data/voxel/signposts.bin` (the signs the game stands as cards; Nov 13)
        was made when layouts.json numbered Kanto's layouts otherwise: its 250 Kanto records stood other maps' signs
        on wrong maps (27 on Route 23, which has one sign; 8 in Seafoam B3F; cells in Cinnabar Lab's rooms, Silph
        Co.'s elevator, the Dojo) and left most real signs flat (Saffron's, Cerulean's Gym sign). Emerald 3DS's
        `gen_voxel_sign_masks.py` run on this repo finds 142 Kanto signs; only Kanto's records are swapped
        (`tools/voxel3ds/splice_signs_kanto.py`: Hoenn's 292 byte for byte - a fresh run differs from them: 329
        found, 290 shared). Tested in Wine 3D: Cerulean (the Gym sign stands), Saffron, Route 23 (its one sign),
        Route 25.
        The generator also reads the built .4bpp/.gbapal under build/assets and FireRed's shared tile graphics
        (`dump_region_art._load_graphics`; before this every Kanto texel came out empty).
        Made with `KANTO_ONLY=1 python3 gen_voxel_buildings.py --output DONOR` and spliced into
        pc_data/voxel/buildings.bin with `tools/voxel3ds/splice_kanto.py OURS DONOR OUT` (Hoenn byte for byte).
      - **Five Island's bay (LAYOUT_FIVE_ISLAND_ARIA_BAY, layout 788), 2026-12-09** (owner: "let's get those 3D").
        Its tiles are the Aqua Hideout's (General + Facility, in the bay's own palettes), so `kanto_specs.aria_bay`
        stands the pieces Emerald 3DS stands on those same tiles in the hideout (`voxel_building_specs.aqua_hideout`
        and the Stern's Shipyard pieces it finds again): partitions 23 px (back wall, side walls, the two middle
        walls; `BAY_MAP` is the bay read as `AQUA_MAPS` reads those tiles), railings round the four tanks 12 px with
        the floor and the fluid seen through them (the west ones 15 px, as the hideout's), the tanks with pipes 20 px
        (`AQUA_TANKS`), the Shipyard's capsule (40) + its nose (12), robot console (24), tables (6), desks (10).
        What the hideout leaves flat stands too (**owner 2026-12-09: "Stand them up anyway", then "All three as
        shown"** from in-game pictures; no reference, each as the nearest Emerald 3DS piece): the glass pods turned
        17 px like Mauville Gym's coils, the stools turned 6 px like the Centers' (you walk on their cells, so a
        stool shows at your feet - the owner saw that and picked it), each lone computer the desk's left half.
        Colours: `AQUA_FLOOR`/`AQUA_SEE`/`SHIPYARD_FLOOR` through the bay's palettes. `--verify`: 0 px off the
        drawing; 13 lint faults allowed with reasons in `assets/voxel/interior_lint_allow.toml` (all the bay's
        palettes: the same pixels pass in the hideout's colours). The generator's page limit is raised from the
        3DS's 512x512 to the PC reader's 1024x1024 (`MAX_TEXTURE`; the bay's side walls are 576 px tall). All in
        k7_kanto.patch. Made with `KANTO_ONLY=1 gen_voxel_buildings.py --only kanto_aria_bay --verify --output
        DONOR`, spliced with `splice_buildings.py --layout pc_data/voxel/buildings.bin DONOR OUT 788` (a page of its
        own; every other record byte for byte). Tested in Wine 2D + 3D.
      - **Not yet:** relief (Kanto's mountains, ledges and caves stay flat: voxel_cells reads FireRed's trees as
        cliffs, so the relief generator would raise every wood), signposts, rooms wider than 24 cells (S.S. Anne
        decks, big floors).
      - **Next (owner 2026-12-09, "let's get those 3D"):** Kanto's mountains - about 45 outdoor maps carry FireRed
        mountain rock (Routes 3, 4, 9, 10, 22, 23, 25, the Sevii Islands...); pilot on Route 4 through Emerald 3DS's
        mountain solver (gen_voxel_relief.py reads General rock by its colours and tiles; FireRed's rock has to be
        read as its General twin). Caves: Emerald 3DS only raises caves drawn in the outdoor mountain rock (Meteor
        Falls 1F_1R, Rusturf Tunnel are in relief.bin); Granite Cave and Victory Road (cave tiles) stay flat, and so
        would every Kanto cave. **Owner: "Raise cave walls anyway"**, then how: **"Like Meteor Falls"** - each
        cave's rock read as a mountain with the same FireRed reader, after the outdoor mountains.
        **Correction 2026-12-09 (told the owner):** Emerald 3DS did NOT read Meteor Falls 1F_1R / Rusturf Tunnel
        with the solver - relief_fixes.json types their heights in by hand ("cells", "drawn", edges / belt). He
        picked on that wrong fact: ask again (hand heights as the reference, or the reader) before any cave.
        **WIP (2026-12-09):** `gen_voxel_relief.py` (in k7_kanto.patch) reads a FireRed map named in env
        `KANTO_DRAWN` as a General map: `frlg_twins` matches each FireRed rock tile to the General rock tile drawn
        most like it (FireRed's rock colours as the General's, `FRLG_ROCK`; the same metatile number while it is
        within 10% of the best; `FRLG_TWIN_FIX` 0a9 -> 0a7, the cave mouth); `FrlgArt` draws the twins as the
        General does and every other tile as its own (never read as rock); the export writes its own tiles back.
        Inert without `KANTO_DRAWN`. First run, Route 4 alone (`KANTO_DRAWN=LAYOUT_ROUTE4 VOXEL_RELIEF_CACHE=DIR
        gen_voxel_relief.py --layouts LAYOUT_ROUTE4 --preview DIR --at 30,8`, 2.5 min with the cache): 13
        terraces, -8..48 px, cliffs and the Mt. Moon mouth in its face, FireRed's own drawing on them.
        **Done 2026-12-09:** every FireRed outdoor map on the General's tiles solved (`KANTO_DRAWN` =
        `kanto_relief_changed.py --drawn`, 72 maps; 49 of them get relief), and where a map's edge meets no other
        map and its border block is FireRed's mountain top (0x71), the edge is filled the way Emerald 3DS fills
        Route 111's and Fallarbor's: the border block, its top 32 px over the base, the whole edge (owner, from
        pictures of three ways: the Hoenn way). Those fills are in `assets/voxel/relief_fixes.json` (k7_kanto.patch;
        14 maps: Cerulean, Lavender, Routes 3/4/8/9/10/22/24/25, Two Island, Ruin Valley, Sevault Canyon, Mt. Ember),
        made by the rule in session scratch `kanto_fills.py H`. Only Kanto's records are taken into
        pc_data/voxel/relief.bin (`splice_relief.py` with `kanto_relief_changed.py`; every Hoenn record byte for
        byte). Tested in Wine 3D (Routes 3/4/9/10/22/23, Cerulean, Lavender, Two Island, Ruin Valley, Sevault
        Canyon, Indigo Plateau; Route 111 as before) and 2D. Seen in the pictures, there before the fills too:
        thin light slivers at a few maps' top edges (Cerulean, Route 4, Ruin Valley). Caves: **owner 2026-12-10 "By
        hand"** - their heights typed in as Emerald 3DS typed Meteor Falls' (relief_fixes.json "cells"), not read.
        **Caves by hand - plan (2026-12-10, started):** the reference's hand caves, in
        `3ds_port/assets/voxel/relief_fixes.json` "layouts" (format: `scripts/voxel_relief_fixes.py`'s docstring):
        LAYOUT_METEOR_FALLS_1F_1R - "drawn", "edges", 1260 cells each with its 5x5 "grid" (px, 111 distinct; -96
        to 144) and 217 "cut" records; LAYOUT_RUSTURF_TUNNEL - "drawn", "belt" 48, 771 cells: 349 "level" (16/32/48:
        flat terraces) and 422 "grid" (the slopes between). Kanto: ~60 cave rooms (Mt. Moon 1F/B1F/B2F 48x40 on
        gTileset_General_Frlg + gTileset_Cave_Frlg, Rock Tunnel on gTileset_RockTunnel, Victory Road, Seafoam,
        Cerulean Cave, Diglett's Cave, the Sevii caves). Order: Mt. Moon first, pictures to the owner, then the
        rest. Each room: read the drawing (rock ridges raised a level or more, their drawn south bands their faces;
        ladders, holes, sand), write its cells into relief_fixes.json (generator patch), make relief.bin
        (gen_voxel_relief.py, as the README's Kanto relief), splice only Kanto's changed records into
        pc_data/voxel/relief.bin, patch Nugget Bridge's and Indigo's cells again (README), Wine 3D + 2D.
        **How (2026-12-10, second pass - the first was wrong):** `tools/voxel3ds/kanto_cave_levels.py` reads a
        room and writes its cells; its docstring has the model and every rule. The reference's model
        (gen_voxel_relief.py's docstring): a drawn point lifted h px stands at (u, h, v + h), so the GBA view is the
        drawing whatever h is, and a face row whose height falls 16 px over the row stands straight up - Emerald
        3DS typed Rusturf Tunnel's faces and stairs as such grids (column 12: 48 -> 32 -> 16). So: floors and rock
        tops flat at their level, every face row (stairs, ladders on it) a grid falling 16, the first row of a raised
        surface rising in its first quarter from the ground north of it (its back). Levels from the faces (N rows tall
        = 16 N px); roles typed per tileset (`ROLES`: floor, prop, rimmed floor, rock top, rimmed top, side strip,
        face, black, water) from sheets of each tileset's metatiles in their rooms; per-room corrections in `HAND`
        (rock height round the room, a region's level, a cell's role). **The first pass (Mt. Moon 1F/B1F, pictures
        the owner OK'd) raised each ridge's face row flat - every ridge stood a row too far south, over the row
        walked in front of it (the player's body hidden under it in Wine). Redone; the owner was told and shown
        before/after.** Tested in Wine 3D: Mt. Moon 1F (the spots of the fault: the player in front of the ridges),
        B1F, B2F (raised rooms up their stairs, the sunken room, the thick walls, the terraces); pictures sent.
        **Side strips (2026-12-10, third pass - my error again, found checking the shots):** the reference types a
        rock's side strips (the bands drawn down a rock's west or east edge) as slopes falling 16 px across the cell
        towards the lower side - Rusturf Tunnel's x 0-2 48 -> 32 -> 16 -> 0, Meteor Falls' 68 such cells - and
        blends the corners where a face meets a strip (Rusturf (2, 6) 16 - 4 min(i, j) at a room's inner corner,
        (2, 5) 32 - 4 max(i, j) where a strip falls round a face's end). The tool had typed them flat at the
        top's level with a straight drop beside: a wall the reference does not have, and small triangles at the
        rooms' inner corners in Wine (Diglett's entrance). Fixed in the tool (strips fall to their low side, their
        high edge the face's or strip's beside them; a face at a room's corner takes the strip's edge; a strip's
        first row the back rule too, Rusturf (9, 6)) - it gives Rusturf's own corner cells exactly; every room
        written again. Also: a face with one floor over and under it (a ledge across a floor, a low wall with a
        gap - Icefall 1F, Cerulean Cave 1F) stands up from the floor as a lip, not a dip; a back wall drawn round
        in bands (the Tanoby Key room) from one rim ("rim"), not jagged.
        **Rooms read (88, in relief_fixes.json via k7_kanto.patch, and in pc_data/voxel/relief.bin):** Mt. Moon
        1F/B1F/B2F, Rock Tunnel 1F/B1F, the Altering Cave (gTileset_RockTunnel: the cave tileset's ids), Victory Road
        1F-3F (platforms agree with the cartridge's elevation 4), Dunsparce Tunnel (both), the Lost Cave (15 rooms),
        Diglett's Cave B1F (a tunnel through a flat plateau: the bands drawn across it not faces) and its entrances,
        Sevault Canyon's Tanoby Key room, Cerulean Cave 1F/2F/B1F (water at the lowest land it touches; the
        cartridge's elevations split floors walked at 3 and 4 - its stairs are drawn where elevations do not change,
        so the drawing stands the floors), Mt. Ember's Ruby Path (8 rooms) and Summit Path 1F/3F, the Tanoby
        chambers (7), the Dotted Hole (6), Seafoam 1F-B4F and its two current-stopped floors (waterfalls a face of
        water; B4F's floors stand over the snow round them, the belt at their level), the Icefall Cave (4: the
        entrance's waterfall seven rows of face, its bands its terraces climbing face by face as Meteor Falls' do,
        -96..144 in the reference), Kindle Road's Ember Spa (the same, its two waterfalls faces), Navel Rock (19 of
        its 20 rooms: 1F, B1F, the fork, the base's eleven paths and the summit's four - the Lost Cave's frame - and
        the base, a deep round chamber drawn as nine bands down each side, each a level over the one inside it),
        Mt. Ember's Summit Path 2F (a path up a mountain drawn in bands every way - read band by band it stands
        hundreds of px: only the faces on the path stand, its four stairs two rows each - 0, 32, 64, 96, 128 - and
        the mountain rises a level a cell from the path, up to 160: HAND "plateau" + "keep" + "cellwise").
        **Left:** Navel Rock's summit (a tower on a peak in the sky, its front drawn in the same pieces as the
        base's walls; read either way its tower's face does not stand): flat for now.
        **In the game (2026-12-10):** the 88 rooms made by gen_voxel_relief.py --layouts (one run) and spliced into
        pc_data/voxel/relief.bin by splice_relief.py with their 88 layout indices; kanto_relief_changed.py: exactly
        those 88 records differ, every other record byte for byte (Nugget Bridge's and Indigo's cells kept: not
        spliced, no need to patch them again); 404 cut variants as before. A side strip lower than both its sides
        (Ruby Path B5F and the Sapphire room: black slots down both sides in Wine) now stands a step over its
        lower side. Tested in Wine 3D, 40 spots: Mt. Moon 1F/B2F, Rock Tunnel, Victory Road, Cerulean Cave,
        Diglett's (both), the Lost Cave, Dunsparce, the Tanoby Key room and a chamber, the Dotted Hole and its
        Sapphire room, Mt. Ember (Ruby Path 1F/B3F/B5F, Summit Path 1F/2F), the Ember Spa, Seafoam (every floor),
        the Icefall Cave (every room), Navel Rock (1F, the fork, the base); 2D: Seafoam B3F and Mt. Moon as
        FireRed (relief.bin loads: 213 layouts). Owner, from the pictures: **"Push all 88"** (Summit Path 2F and the
        Ember Spa as shown) - pushed.

## Also open on the 3D side (branch `deluxe-3d`, see docs/DELUXE_WORK_QUEUE.md)
- **DLX-28 furniture in every house 3D** — mostly done 2026-11-13 (session 019khs4X), checked in game: Dewford hall
  (table, partition, bath wall), House3/4 + Lilycove house + Tunneler's + Trick House entrance + Cove Lily Motel (low
  tables, cushions, jars), Pacifidlog 1/2 + Cutter's (table, chairs, kitchen), Steven's (table, cases), Rustboro
  houses/flats + Sootopolis houses (tables, a bed), Wanda's (partition, bed), Fossil Maniac (case, bookcase),
  Pokémon School (desks). In `tools/voxel3ds/our_changes.patch` (`PLAIN_FURNITURE` etc.); passes `--verify` except
  the 4 lint failures the reference already had (Briney's room etc.). **Left:** the Fortree houses' tree trunk
  (`fortree_room()` written but fails lint "under" — not hooked up), Fortree decoration shop benches, flower shop
  counter (3DS left it flat on purpose). The shipped `voxel/buildings.bin` is regenerated from this patch.
- **DLX-22 black lines in Granite Cave** — still there on the owner's GPU (not visible in Mesa software GL).
  Full-width straight rows across the floor. Need a picture from the newest build.

## Phase 2 — Story (see `docs/KANTO_PROJECT_ARIA.md` chapters)

- [x] **S0. Remove FRLG's own story start** (done 2026-11-14, steps 1-5 in `data/scripts/aria_kanto_start.inc`, log `docs/KANTO_S0_STRIPPED.md`) (Oak's parcel, rival intro etc.) where it conflicts.
- [x] **S1. Chapter 0 — the call:** Mom → Birch → S.S. Anne ticket; Wally's send-off at Slateport.
- [x] **S2. Chapter 0b — arrival:** S.S. Anne to Vermilion, fade to black, Oak's lab in Pallet.
- [x] **S3. Chapter 1 — the investigation team:** Oak, Varnell, Blue; first assignment (Mt. Moon).
- [x] **S-HM. Kanto HM licenses** (2026-11-14): Kanto badges are now their own flags (`FLAG_KANTO_BADGE01..08_GET`,
      FireRed's gym scripts set them — before this they set Hoenn's badge flags, which a post-game save already had).
      `src/field_move.c` HasBadgeForFieldMove: in Kanto maps each field move needs FireRed's badge for it (Flash Boulder,
      Cut Cascade, Strength Rainbow, Surf Soul, Rock Smash Marsh, Dive/Waterfall Volcano); Fly always; Hoenn unchanged.
      The player's HM items are their Hoenn ones (owner: HMs are a licence). Test: `state fieldmove ID`.
      Old notes: (owner 2026-11-14: Rock Tunnel needs Flash — the player must have a way to get
      Flash from a Kanto Gym Leader before ch. 3b; Brock's badge allows Flash in FireRed.) on Kanto maps, Cut/Surf/Strength/Rock Smash/Waterfall/Flash/Dive need the Kanto
      badge from the Gym Leader who gives that HM (FireRed's badge→HM table); Fly always works; Hoenn unchanged.
- [x] **S-LEAGUE. Kanto League lineup** (already decided, design doc §1): Viridian Gym leader Giovanni → **Blue**
      (8th badge, ch. 10); Fuchsia → **Janine**; Elite Four (owner 2026-11-14): **Lorelei, Bruno, Agatha, Koga** (Koga in Lance's room);
      **Lance = Champion** in the Champion's room (replaces FireRed's Blue there). Giovanni is hidden only in the Rocket Hideout (S0 step 2); the Viridian Gym and Champion's room
      objects are untouched until this task. Mt. Moon: fossils kept (ch. 2) — Miguel's fossil scene stays.
- [ ] **S-LEAGUE2. Kanto boss type coverage rework** (owner, 2026-11-15: "max coverage ... there shouldn't be one kind
      of Pokemon or typing that can just carry somebody through"). **Decided 2026-11-15:** Blue = Flying Gym (Mega Pidgeot),
      his title defense = real Blastoise team; Sabrina promoted to the E4 (Agatha out); Copycat = Normal Saffron Gym;
      **Janine = Ghost** (owner: "Janine can be ghost"). Lineup in KANTO_PROJECT_ARIA §1. Coverage now: Ground still hits 4
      bosses (Brock, Surge, Blaine, Koga) - unavoidable with those types, so each carries an in-type Ground answer
      (Aerodactyl, Air Balloon, Charizard, Crobat/Weezing) + coverage moves; no other type hits more than 3 of 13; the
      E4+Lance block: no type hits more than 2 of 5. **E4 order decided 2026-11-15: Koga → Lorelei → Bruno → Sabrina → Lance**
      (owner: "Koga, Lorelei, Bruno, Sabrina, Lance"). To do: move the E4 trainers/scripts to their new rooms; Koga's approved
      after-battle line "Go. The Champion awaits." no longer fits room 1 — draft a new ending (KANTO_SCRIPT L.2) for approval. **Open:** **Janine's Ghost team needs Pokémon from other regions** (Gengar is Kanto's only Ghost family) —
      proposed story reason, NOT yet approved: ghosts from elsewhere slip through the tears and she takes them in, finding
      her own path apart from her father's Poison. Before showing any team: run the coverage checker (to be written as
      tools/aria_league_coverage.py) over all Kanto boss teams.
- [ ] **S-COPYCAT. Saffron Gym -> the Copycat, Normal type** (owner by voice, 2026-11-15, with the Sabrina-to-E4
      plan: asked who takes Sabrina's place; Copycat chosen; "we still want her to be strong" — copying is her flavour, not
      every Pokémon). She is a little girl in FRLG; our story is after FRLG, so she is **older** (teen/young adult) and needs
      a new overworld sprite + a battle picture (drafts shown first; research how good Gen 3 sprites are made first).
      **Team DRAFT (owner OK'd putting it in her draft):** Mega Kangaskhan (ace, Parental Bond), Snorlax (Curse), Tauros
      (Intimidate), Porygon-Z (Adaptability; owner: never two Porygon on one team), Blissey (special wall), Ditto
      (Imposter, her one copying signature). Kanto families only. Moves/items/natures still to do + coverage check.
      **Sprites (2026-11-15):** overworld draft OK'd ("her ingame sprite looks good": FRLG Lass recoloured, pink hair,
      straight bangs + long sides, white top/red skirt — `tools/aria_copycat_sprites.py`). **Battle picture: all four
      drafts rejected** (v1/v2 too close to the Lass, v3 "looks like shit", v4 "looks awful") — parked, come back later
      **RESOLVED 2026-11-15: Treston supplied the battle art himself** (`docs/kanto_art/copycat_battle_art_owner.png`) ->
      `TRAINER_PIC_COPYCAT`, via `tools/aria_copycat_from_art.py` + graphics/hicolor. **Name: Mimi** (owner, 2026-11-15: "Mimi is good"). Picture now cut at the thighs (figure 88 px) so the art's own eyes and Poké Ball survive; the hand-redrawn
      eyes/ball at full-body size were rejected ("You made it worse").
      (owner: "let's move on and return to this later"). Wanted: Hinata-style hair (blunt bangs, long side strands, long
      in the back), not recognisable as an existing trainer. Read `docs/SPRITING_NOTES.md` first; consider asking Treston
      for reference art (Janine/Varnell battle art came from his own art).
- [ ] **S-VARNELL-DS. Varnell's sprite remade from what Project Prism learned** (owner 2026-12-05). Overworld v8
      (DS style, 32x32) built and tested in game; **APPROVED 2026-12-05 ("Looks good", slate hair)**; owner chose
      **"Wait for DS people"**: v7 stays in the game until Prism's DS-style people go in, then switch (row in
      docs/TASKS.md so Polish/Prism knows). Details and files:
      KANTO_PROJECT_ARIA §7 "v8". Battle picture: his own art stays; more detail for it = ENG-HIRES below / Prism's
      high-resolution trainer pictures.
- [ ] **ENG-HIRES. Battle pictures with more pixels — ON HOLD** (owner, 2026-11-15: option 1, "but put that on hold").
      Same on-screen size as every trainer (keeps his 2026-11-14 rule "same size so they don't stick out"), but drawn at
      2x detail: a 128x128 full-colour picture in the 64x64 spot. Needs the PC renderer to draw those sprites at output
      resolution (src/platform/hicolor.c + sdl2.c — shared engine files, claim in WORK_CLAIMS first). Then Mimi goes back
      to full body from his art (eyes/ball/boots intact); Janine's and Varnell's art can use it too.
- [ ] **S-SAFFRON-GYM. Redesign the Saffron Gym for the Copycat** (owner, 2026-11-15) — it is Sabrina's teleporter maze now.
- [ ] **S-SABRINA-ROOM. New Elite Four room for Sabrina** (owner, 2026-11-15) — the 4th room (FireRed's dragon room, Lance's old one), alongside S-KOGA-ROOM.
      **Rule for all three (owner, 2026-11-15): before designing any map, research how people make good Gen 3 maps**
      (mapping guides, Porymap practice, well-regarded hacks) and write the findings down; don't just try.
- [ ] **S-KOGA-ROOM. Redesign Koga's Elite Four room (now the 1st room, FireRed's ice room) — later** (owner, 2026-11-15: "eventually we need 
      [to] redesign Koga's E4 room"). Koga sits in Lance's old room (S-LEAGUE), which still has FireRed's
      dragon-themed layout. Not started, no design decided yet — ask Treston what he wants before drafting.
- [ ] **S-ANNE. The S.S. Anne voyage** (owner, 2026-11-14): the trip from Slateport is played on the real ship —
      explore and battle like normal (boarding puts you in 1F corridor; stepping off = Vermilion, Oak's scene).
      Its trainers get teams for a Hoenn Champion arriving in Kanto (L4 level curve) and new lines — passengers and crew talk about the anomalies, Pokémon
      from other regions suddenly showing up (the ship carried the player from Hoenn). The captain is **not sick**
      and **does not give Cut** (HMs come from Kanto Gym Leaders); he gets his own new lines. Draft in
      `docs/KANTO_SCRIPT.md` first.
- [x] **S-ITEMS (TMs done 2026-11-14 — new TM51–TM100, see `docs/KANTO_TM_LIST.md`; HM spots and low-value ground items still open). No repeat TMs from Hoenn** (owner, 2026-11-14): TMs are infinite use, so no TM the player could
      already get in Hoenn is given again in Kanto (Gym Leader TMs, gifts, ground items) — replace each with a TM
      the player can't have yet. Battle Frontier items don't count. Useful items **may** repeat where it makes sense:
      nature mints, Bottle Caps, good healing items, Full Heals, Rare Candies, etc. But nothing weak for a Champion
      (no Potions healing 20 HP) — Kanto's ground items fit a Champion. Make a list (Hoenn TMs vs. Kanto planned)
      for the owner first.
- [ ] **S-WILD. Kanto wild encounters overhaul, same as Hoenn's** (owner, 2026-11-14): every non-legendary,
      non-mythical species obtainable across the game's wild encounters, placed believably (habitat, climate,
      terrain — the Hoenn rules in `WALLY_JOURNEY_OWNER_REQUIREMENTS.md`). Levels fit the Kanto curve (L-tasks).
- [ ] **S-NUGGET. Nugget Bridge** (owner, 2026-11-14): the five bridge trainers and the man at the end stay
      (the man wasn't dressed as a Rocket in FireRed). New, non-Rocket dialogue for all of them; the man becomes
      an ordinary trainer (no recruiting, no Rocket trainer class/team). His FireRed object is still visible now
      with his Rocket script — fix in this task. Teams for the player's level.
- [x] **S-FOSSIL. Fossil revival in the Pewter Museum** (approved ch. 2 text: Miguel says the museum in Pewter can
      bring the fossil back to life; FireRed did it at the Cinnabar Lab, which is closed in ARIA until ch. 9).
      Done 2026-11-14: FireRed's fossil scientist (same script, `CinnabarIsland_PokemonLab_ExperimentRoom_EventScript_FossilScientist`)
      now stands in `PewterCity_Museum_1F_Frlg` at (8,2). The "go for a walk" wait is finished by
      `Aria_PewterFossilReady` in `PewterCity_OnTransition` (revive state 1 -> 2), so leaving the museum and
      coming back is enough. His text never names Cinnabar. Only Helix/Dome/Old Amber are handled (FireRed's list);
      Hoenn fossils are revived in Rustboro as before.
- [x] **S-BLOCK. Road blocks** from `docs/KANTO_PROJECT_ARIA.md` §4 (table confirmed by the owner 2026-11-29).
      In game 2026-11-29. Scripts + text: `data/scripts/aria_blocks.inc` (Underground ranger lines approved; the
      rest DRAFT in `docs/KANTO_SCRIPT.md`). What opens each one (later chapters must do this):
      Saffron gates `VAR_MAP_SCENE_ROUTE5_ROUTE6_ROUTE7_ROUTE8_GATES` = 1 (ch. 6; FireRed's gate triggers restored,
      tea removed) · Underground east–west `VAR_ARIA_STORY` ≥ 19 (ranger on the stairs, steps aside) · Cycling Road
      `FLAG_ARIA_CYCLING_ROAD_OPEN` (ch. 7; Route 16 + Route 18 gates stop everyone until then) · sea: no
      closure (owner 2026-11-29; Surf needs Janine's badge; ch. 8 must keep Blaine's Seafoam Gym shut until ch. 7
      ends) · Cinnabar
      `FLAG_ARIA_CINNABAR_OPEN` (Route 20 column 2, Route 21 South row 44) · Viridian Gym `FLAG_ARIA_VIRIDIAN_GYM_OPEN`
      (ch. 10; no longer badges 2–7). Victory Road gate (`route23.inc`) now checks Kanto badges, not Hoenn's.
      Badge 6 shows as "Mirrorbadge" (`gText_Marshbadge`, Sabrina's FireRed lines too). Nugget Bridge: nothing
      new — the ch. 3 officer at Cerulean's north exit holds it.
- [x] **S-REMOVE-FRLG-START (owner 2026-11-29):** remove Blue on Route 22 (battle + scene), Oak's Parcel, and the
      old man blocking the road north of Viridian (Route 2 / Viridian Forest open from the start). Kanto start step 6.
- [x] **S-NO-BIRDS (owner 2026-11-29):** no legendary birds for now - Zapdos (Power Plant), Articuno (Seafoam),
      Moltres (Mt. Ember) hidden.
- [ ] **S-MEGA-KANTO (owner 2026-11-29):** no Mega Stone is Battle-Point-only (checked). The 11 that nobody can get
      (Mewtwonite X/Y, Diancite, Zygardite, Heatranite, Darkranite, Magearnite, Zeraorite, Absolite Z, Garchompite Z,
      Lucarionite Z) go into late Kanto (owner OK); show the placement first.
      **Placement APPROVED (owner 2026-11-30)** - swapped into existing item balls (no new flags): Mewtwonite X
      Mansion B1F (Full Restore), Mewtwonite Y Mansion 3F (Max Potion), Zeraorite Power Plant (Max Potion),
      Heatranite Seafoam B4F (Ultra Ball), Absolite Z Seafoam 1F (Ice Heal), Zygardite Safari West (Max Potion),
      Diancite Victory Road 2F (Guard Spec), Garchompite Z Victory Road 2F (Full Heal), Lucarionite Z Victory
      Road 3F (Max Revive), Darkranite Rocket Hideout B3F (Black Glasses), Magearnite Rocket Hideout B4F (Max Ether).
      **Order (owner 2026-11-30): items come after the story is done and before K7 (3D)** - the Mega swap goes in
      with the ground-item pass (S-ITEMS: ~50 weak item balls, ~180 hidden items, Icefall Cave's leftover HM07).
      **Done 2026-11-30 (overnight, owner's order):** `tools/aria_kanto_items.py`, 129 changes listed in
      `docs/KANTO_ITEM_LIST.md` for the owner's review. Tested in game: Viridian Forest ball -> Life Orb, Power Plant
      -> Zeraorite, Route 9 hidden -> Max Ether. Not touched: what Kanto marts sell (question for the owner).
- [ ] **Ch. 6 build** (KANTO_CH6_DRAFT.md, all questions answered 2026-11-29) + S-FUCHSIA-EARLY.
- [ ] **Ch. 7-11 scripts** from the owner's 2026-11-29 call (KANTO_PROJECT_ARIA.md "chapters 6 to 14"): Safari,
      Power Plant, Seafoam ranger + Blaine test, Cinnabar + Mansion, Rocket Hideout, Viridian, private request,
      Hall of Fame vault room. Lines not OK'd in the call go to the owner as DRAFT first.
      **Progress 2026-11-30:** ch. 7, 8, 8b, 9, 10 and 10b built (`tools/aria_ch7_build.py`, `aria_ch8_build.py`,
      `aria_ch9_build.py`) and pass the 2D test (Safari, Power Plant generators + self-closing tear, Seafoam ranger +
      Blaine, Blaine home, Mansion key + tear + Blue, Game Corner seal, Rocket record, office delivery, Blue's call,
      Viridian call, Varnell's request + Transfer Pass). Lines are DRAFT unless the call approved them.
      Ch. 11 vault: mockup sent to the owner (scanner panel on the Hall of Fame's left wall, vault from Hall of Fame
      tiles, the Orb case in the middle of the back row) - OK'd, plus secret panel + case labels (owner 2026-11-30).
      **Ch. 11 built + 2D-tested 2026-11-30** (`tools/aria_ch11_build.py`): Lance's approved line + exit, secret
      panel, vault (8 sealed DRAFT labels + Orb), Hall of Fame ending from the vault, Indigo wake-up call, Ferry
      Ticket, Seagallop to Five Island, Route 22 gate closed at story 43. Fixed on the way: Kanto Hall of Fame
      record hung forever (field_effect.c), Hall of Fame floor was ice, Lance respawned.
      **Ch. 12 part 1 built + 2D-tested 2026-11-30** (`tools/aria_ch12_build.py`): Varnell in his office at the
      Five Island warehouse, the handover (Orb removed, story 47), Blue's approved call as you walk out, Blue arrives
      (48) and waits inside.
      **Ch. 12 part 2 built 2026-11-30** (`tools/aria_ch12b_build.py`, overnight, DRAFT, picture for the owner at
      the code phrase): FireRed's 3x3 Rocket Hideout stairs appear in Varnell's office from story 48; at the office
      door Blue says there was never a lower floor (49); the stairs lead to the **holding bay** - the owner-seen
      mockup `docs/kanto_mockups/bay2.py` grid, Void recolour as two new bay-only tilesets (Emerald tiles, new
      palettes in `data/tilesets/aria_bay/`), a wall doorway left of the core as the way back up, the four
      legendaries standing in their tanks, a log on each tank, the "Good night, Aria." terminal; the confrontation
      with the owner's four lines kept exact and the reveal (50). NOT built: tank pulse, Red Alert, fluid tint on
      the legendaries, ch. 13-14.
- **Owner 2026-11-30 01:39 (standing, overnight):** publish v0.12.8 after the ch. 11 test, then work on **items
  (S-ITEMS + Mega swap) and K7 Kanto in 3D without stopping** until the owner says the code phrase "I'm awake".
  When K7 feels done: one last **visual audit of every Kanto location** (every building inside, every route,
  every spot). Save all questions and updates for the code phrase.
  Then (owner 01:39): **fix everything the audit finds, then go back to the story** (ch. 12-14). (owner 01:40):
  **when everything is done, publish it all** (another release with the spoiler-free notes).
- [ ] **S-SEVII-LEGENDS (owner 2026-11-29):** after the finale the four legendaries scatter over the Sevii Islands
      (catch or defeat), before Johto; the Hoenn title defenses move to after Johto.
- [ ] **S-TALK. New dialogue for every Kanto NPC and trainer** (owner: each trainer unique and believable, Gym
      Leaders with their own story, longer is fine). Drafts go in `docs/KANTO_SCRIPT.md` for approval first.
- [x] Ch. 2, 3, 3b, 4 in game (2026-11-14). Script: `docs/KANTO_SCRIPT.md` (status per chapter).
- [x] **Season colours on Kanto buildings** (owner 2026-11-21, option 1): buildings keep their colours, only
      nature changes; roofs that share path colours get snow (owner OK). Option 2 (hand-made Kanto season
      palettes) not started. Details in `docs/TASKS.md`.
- [ ] **S-FUCHSIA-EARLY** (owner 2026-11-21): Fuchsia stays reachable early (Routes 12–15 once the Route 12
      Snorlax is awake; Cycling Road stays closed until ch. 7 per the confirmed §4 table), but the Fuchsia Gym and every ch. 7 event stay
      locked until ch. 6 is complete, and reaching Fuchsia early must not trigger later dialogue. Build with ch. 6
      (needs its VAR_ARIA_STORY values) — the Gym's "not yet" wording goes to the owner with the ch. 6 draft.
- [ ] Ch. 5 (Celadon office — new building, show owner a picture first), then ch. 6+.
      **Progress 2026-11-21:** office building + layout approved (owner); map `CeladonCity_VarnellOffice`
      (MAP 44.20, layout `LAYOUT_CELADON_CITY_VARNELL_OFFICE`, Condominiums tiles) built by
      `tools/aria_celadon_office_map.py` (also writes Celadon's door + path + moved sign into
      `data/layouts/CeladonCity_Frlg/map.bin`; idempotent). Scenes 5.1+5.2 play on entering at VAR_ARIA_STORY 19
      -> 20; staff lines 5.3; drawing = bg events (8,1)/(9,1). Exit = the middle mat tile (6,9) (south arrow warp,
      as in the FireRed Condominiums; the side mat tiles don't exit there either). Test: `state var 0x50FF 19`,
      `warp 37 6 45 25`, hold UP into the door. Left: 5.4 Blue at the Snorlax (Route 16), Erika, drawing wording
      approval.
      **Tested 2026-11-21 (Windows build under Wine), 2D and 3D:** holding UP from the street at (45,25) walks
      straight through the opened fence into the office; 5.1 + 5.2 play with the right name boxes, Blue walks out,
      VAR -> 20; the drawing reads from (8,2)/(9,2) facing up; leaving by the middle mat works; the sign reads
      "Varnell Research Office". No bad-memory-access lines in the logs. In 3D the office is flat like the rest of
      Kanto (K7 paused). Note: the follower Pokémon can take the mat tile, so test inputs must step round it.
      **5.4 IN GAME 2026-11-21:** Blue stands in front of the Route 16 Snorlax (32,13) at VAR 20; coord events at
      (34,12..14) start his approved lines as you walk up from Celadon; he steps aside to (33,12); the flute and
      battle are FireRed's script; after it he walks off east (no lines). VAR -> 21. If the player wakes the
      Snorlax before the office scene (VAR 19), FireRed's script runs alone. Test: `state var 0x50FF 20`,
      `state flag 0x1136 1` (Poké Flute), `state flag 0x1055 0` (Snorlax shown), `warp 37 34 38 13`, hold LEFT.
      Tested 2D + 3D under Wine (scene, flute, battle).
      **FIXED 2026-11-21 (see docs/TASKS.md, `sdl2.c` VDraw; was in every build since 2026-11-13, proven on the
      Nov 15 build). Original note:** **BUG found while testing (NOT from this work — same with Blue absent and
      with the season fix switched off):** in autumn (`WJPC_TEST_SEASON=2`), after the Route 16 Snorlax battle the field comes back washed out
      in a flat brown haze and stays that way (seen 10+ s later). Kanto is not in the live-weather regions
      (WREGION_NONE), so not that. Not yet checked: other seasons (the summer test was blocked by the season
      notice), ordinary wild battles, Hoenn. Suspect the season/day tint being applied on top of a palette fade
      after `dowildbattle`. Repro: the test above with var 21, KO the Snorlax.
- [x] **S-ARIA-CANON-LOCK (DOCUMENTATION ONLY — owner 2026-11-15):** Three historical points locked
      in `docs/KANTO_PROJECT_ARIA.md` and `docs/KANTO_NARRATIVE_AUDIT.md`: (1) young Varnell was **forced
      outside Pokémon Tower** during Rocket's raid; (2) Clefairy remained **captive with a Rocket member
      inside** while Aria searched for it (until the **post-jump** collapse began; clarified 2026-11-16: Clefairy then escapes and runs back to Aria); (3) Lavender residents **speculate the unrecognizable adult
      man found in the rubble might have been a Rocket member**. This is **not** approval of exact NPC
      dialogue and **not** a claim the current game scripts implement these decisions.
- [ ] **S-ARIA-LOOP-IMPLEMENTATION (STORY / SCRIPT — unimplemented; owner-approved facts only, wording DRAFT):**
      First read `docs/KANTO_NARRATIVE_AUDIT.md` and the locked §2 history in
      `docs/KANTO_PROJECT_ARIA.md`. Draft and obtain approval for: (a) Chapter 3 Kiyoshi's failed
      stabilizing rescue instead of the old forced-seal scene (current `data/scripts/aria_ch3.inc` is
      **superseded but still in game**); (b) the understated Lavender NPC account of a girl seeking
      captive Clefairy, unexplained collapse, severe damage to the unidentified man, and locals' **mistaken
      Rocket-member speculation**, without revealing any relationship; (c) later subtle clue placement;
      (d) Chapters 12–13 staged time-loop finale, where the **one-way retrieval portal stays stable
      until Varnell jumps**, and his reverse crossing FIRST triggers the old Tower collapse.
      **Owner-clarified 2026-11-16 final sequence:** stable window and Aria's refusal while Clefairy
      is captive → Varnell jumps backward → FIRST shaking / roof fall → Clefairy escapes
      Rocket's custody and runs to Aria DURING the collapse → Aria, Clefairy and future
      Varnell die together. **Owner-locked motivation 2026-11-16:** Varnell believes the historically recorded time of Aria's death is almost here; she will not leave without Clefairy, so he jumps because he thinks he must save her himself. He does not know his jump causes the death he fears. Never start shaking or release Clefairy before Varnell jumps. Exact countdown/portal-time behavior and spoken wording remain DRAFT.
      **Progress 2026-11-21 (owner approved the exact wording 2026-11-20):** (a) Kiyoshi rescue 3.4–3.6 is IN GAME
      (`aria_ch3.inc`; Varnell's lines after the first ring are normal name-boxed lines on the same call so the
      PokéNav doesn't re-dial); Blue's Vermilion opener now "Bill told me what happened up at the cape."
      (`aria_ch3b.inc`); (b) the Lavender resident draft is IN GAME (`Aria_Ch4_Text_OldMan`); Fuji after the
      tower: "The crying stopped... ...... ...Thank you." then the flute (his "waiting for someone" line removed).
      Tower 7F: ~~the echo runs round the LEFT STATUE~~ → **owner 2026-11-21: the echo stays in place, white flash,
      gone (no run). Approved; clips `docs/kanto_mockups/tower_echo_ch4_2d.gif` / `_3d.gif`.** The callback to ch. 13
      is the same cry (see KANTO_PROJECT_ARIA.md "Continuity, owner 2026-11-21").
      Test scripts: route 25 with `state var 0x50FF 11` + `state flag 0x12F4 1` (Kiyoshi already battled) ->
      warp 37 44 52 7, step right; Vermilion `state var 0x50FF 12`, warp 37 5 22 2, step down; tower
      `state var 0x50FF 16`, warp 35 94 11 8, step up. Celadon on hold until this sequence is approved + tested.
      **Tested 2026-11-21 (Windows build under Wine, 2D):** Route 25 rescue + Bill + Varnell's callback, Blue's new
      opener, the Lavender resident, Fuji's new line + flute — every box shows, right speakers, no crash. Tower
      echo run checked in 2D and 3D. Side finding, NOT from these changes: just warping into Vermilion (no ARIA
      scene) logs one `WJPC: skipped a bad memory access ... address 00000000` from the frame callback — engine
      issue to look at separately.
      **Unresolved blocking:** decide who forced young Varnell outside, exact placement and
      mechanism of Clefairy's escape from the Rocket member, and why the historical body
      cannot be identified by surviving effects. These details are DRAFT, not in game.
      Keep all new dialogue labeled **DRAFT** until the owner approves exact text. Build/test
      WallysJourney.exe for branch-specific flags, old saves, optional interactions, skipped dialogue,
      revisits, and the exact cutscene timeline; **do not** mark this done before game verification.
- [ ] **S-ARIA-CONTINUITY-REVIEW (DRAFT, 2026-11-16):** Review `docs/KANTO_CONTINUITY_SOLUTIONS_DRAFT.md`
      sections P01–P09 with the owner. Proposed, **not canon**: who forced young Varnell outside;
      how Clefairy escapes **after Varnell jumps and roof starts falling**; Lavender echo's hidden
      targeting role; public vs hidden Blue research; Palkia/Dialga/Giratina causal tests;
      credible League vault transfer and delayed audit; Orb-to-Giratina capture timing;
      independently charged one-way receiver; final choreography with only approved assets.
      Do not edit live script or mark approved without owner sign-off; do not expose to Polish.
- [x] **S-ARIA-NARRATIVE-DRAFT-PASS (DOCUMENTATION ONLY — 2026-11-16):** Drafted revised
      Chapter 3 Kiyoshi rescue (tether expires, not player-forced seal), understated
      Lavender rumor, Chapter 5 later optional photo, and key Chapters 6–14 beats and
      dialogue in `docs/KANTO_NARRATIVE_SCENES_DRAFT.md`. Added
      `docs/KANTO_STORY_QA_MATRIX.md`: fixed history, character-knowledge by chapter,
      first-playthrough vs hindsight clues, live-script conflicts and gameplay test plan.
      `docs/KANTO_SCRIPT.md` now explicitly labels its prior Ch.3 / Ch.4 IN GAME text
      as obsolete **without replacing it**. All newly drafted words and physical staging
      remain **DRAFT**, not owner-approved; no playable game scripts/build changed.
- [ ] **S-ARIA-OWNER-APPROVAL-AND-IMPLEMENTATION:** Owner review of drafted replacements
      and Ch.6–14 scenes; resolve explicit `docs/KANTO_STORY_QUESTIONS.md` decisions
      before choosing precise cutscene blocking or a League authorizing signatory. Only
      after approval, integrate scene-by-scene into `docs/KANTO_SCRIPT.md`, write the
      corresponding scripts/flags, and **test in the complete Windows game** with early
      and late saves, 2D/3D, optional clue skips and final battle win/loss/retry.
      **Open:** owner sign-off, implementation, tests and verified Windows package.



## Phase 3 — Levels and balance

- [ ] **L1. Hoenn post-game rules:** remove May/Brendan lab battle (and from the E4-rematch unlock); lower
      Steven to Wally's strength; Gym Leader rematch EXP 5% (or none); repeat Elite Four runs 5% EXP;
      Champion defenses locked until Kanto is beaten.
      **Done 2026-11-14:** lab battle removed (May/Brendan still say what they decided; E4-rematch unlock no
      longer needs it); Steven in Meteor Falls cut to ace 67 = Champion Wally (`WallyJourney_ScaleMeteorFallsSteven`,
      his title-defense team unchanged); Leader rematches 5% EXP; every Hoenn E4 battle after the first League
      win 5% EXP (`WallyJourney_IsRepeatEliteFourBattle`). **Open: Champion defenses lock** — waiting for the
      owner to say what the Champion's Room does on a repeat run before Kanto is beaten.
- [ ] **L2. Re-run `tools/exp_curve_full.py`** with L1's rules; update the arrival level in the design doc.
- [ ] **L3. Kanto trainer and wild levels** per the design doc; check with `tools/exp_curve_kanto.py`.
      Include the two Snorlax (Routes 12 and 16, still FireRed's level 30) and the other one-off encounters.
- [ ] **L4. Kanto Gym Leaders / Elite Four / important teams** (Kanto families only, no regional forms) —
      show the owner before adding.

## Done

(nothing yet)
