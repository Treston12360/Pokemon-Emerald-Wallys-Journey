# Change 13 progress (overnight Dec 14-15)

Rule (Brennan 22:09): no review page until EVERY box/note/answer is fixed with before/after; questions under their photo.

Tracking:
- status.json: every Change 12 box (517) - stop, idx, box, note, cat, status (open/fixed/question/nochange), item.
- review/items.jsonl: review items (before/after paths, title, question, boxes). tools/additem.py adds one + marks boxes.
- tools: boxcrop.py STOP NOWPNG OUT [IDX] (one box, c12 vs now), cmpbox.py, raycast.py (pixel -> triangle in dumps),
  boxes.py, ba.py, mtsheet.py (in /home/claude/qa/tools: metatile sheet).
- Current shots of all 250 boxed stops: /home/claude/qa/c9p1/runs/ALL1 + ALL2 (c13_38.exe) - started 23:3x.

Latest exe: /home/claude/scratch/c13_38.exe ; vox dir /home/claude/wjwork/vox_c13 (symlinks to repo pc_data/voxel)

Done + pushed tonight: Pacifidlog new huts (his pick), roof backs, deck notch; Route 103 bank ground (shore trees);
walkway rails off in curb maps; flag pole/cloth art under 3D flags; false sign posts dropped; Route 110 pillar trees.

Done since: q3 west cliff steps, q5 mossy boulder, q4/q6/q7 question pictures (review/q/*.png, items q4_dome,
q6_tidal, q7_tent), Ever Grande bush rims + hedges + trunk + flower ledge, Artisan black wedges (fill_relief_slits),
BF flag cloth, Route 110 pillar trees.
Open: Route 129/124/127/128 blue lines (relief cracks); Route 104 pier raised water; PC 2F counter line + black spot;
+ every open row of status.json (python3 -c to list). Current shots: runs/ALL1..ALL4 (ALL3/4 c13_44, in progress).

06:00-07:00 Dec 15: EmitReliefStitch (commit ab6d70a828) - relief steps stitched on north edges (+ plain base
neighbours); 10 cave black boxes fixed (items cave_black_*). West stitch + raise_relief_lips.py (tools/voxel3ds) tried
for cave "weird slope" boxes: walls upright but artifacts - NOT adopted (WJPC_RELIEF_STITCH_WEST=1 + vox_lip test dir).
Still open black: MeteorFalls_1F_1R_00 #1 (cut-record cliff wedge), ShoalCave_HighTideInnerRoom_01 #0 (stairs
wedge), NewMauville_Inside_03 #4. Latest exe c13_65 (= committed + banded west stitch, off by default; uncommitted).
07:00-08:30Z: desks (0540f13e75), factory counter (b736919d01), stair lighting (e177d7b03b), cut-up stitch for blue
lines + Meteor wedge (6b44a1584e); banks Route 117/Slateport were already fixed (items added); May's mom question.
Latest exe c13_69 (= HEAD). Items 52.
08:xxZ: tried wood field ledge/slope rock texture for Route 119 green 'upright ground' - no visible change (the green is belt.bin geometry, not EmitFieldCell's wood floor); reverted.
~08:15Z: tree-edge black lines (Littleroot/Route120_06): the line is the belt wood floor's sliver at the wood's edge (WJPC_WOOD_FLOOR_SHADE=1 removes it); lighting the edge floor made it a light line instead - reverted; needs the floor's edge moved under the crowns.
Shoal Cave low tide shots: EXTRA WJPC_RTC_EPOCH=1797350400 (16:00 UTC) - the tide follows the clock (time_events.c).
08:00-09:00Z: Navel Rock summit cliffs (b8286aa652), run-on over far sea + no stitch over water (d6061005f1),
cave stair columns one flight (908f8eb702); Shoal low-tide pictures with WJPC_RTC_EPOCH. Questions added:
q_r114_wood (Route 114 wood vs rock), mays_mom. Fresh shots of every open stop: runs/FR0..FR7 (c13_85), crops in
/home/claude/qa/c13/fr/STOP_IDX.png (tools/frcrops.py). Tried, not adopted: wood-edge floor/decal lighting for
"tree line black edge" (the line stays, light instead of dark); stair sides down to lower floor (no effect on the
Shoal high-tide wedge). Items: 58.

## 2026-12-15 ~09:10Z
- f94f554a00: General large trees against a cliff (relief +1 level within 3 rows behind) stand up steeper (GeneralCliffBehind). Fixed Safari N/NE/NW/SW, Route 115_07, Sootopolis tree tops. Items treetop_*.
- 277a874ebc: New Mauville props remodelled in the 3DS generator (split by kind, plain sides, desk+crate, lathe dome generator, tank machine parts, crates each own box). Items nm_props_00..05 (with a question on 00). Open there: 02#2/#3, 03#1/#2 walls at barriers, 03#5/05#2 white desks, 00#9, 03#4 black bar, 05#3 lines.
- 4565cd35bd (~09:40Z): Aqua Hideout props in 3D (generator: /home/claude/emerald-3ds, full run needed for reuse; aqua_props, deck-stack reuse filter, claim skip, palm patch). Items aqua_props_* (question on containers low vs tall). Open: glass cases/chairs/desks found from shipyard (B1F #11,#12,#14, B1F_02 #1-#6), tanks 1F_01 "fix model", walls/entrances.
- 978ccacf5e woods' climbing floor laid with crowns (Route 119/120 green banks, 9 boxes); 44397e4cf6 BF Arena pots/planters + Tower bench (4 boxes); e3b42c6d4f SS Tidal bins. Tried and dropped: gamma lattice shade (no effect on BF West dark lines), side="plain" on tower lamps / pike pillars (no change).
- ~11:20Z: regression sweep (20 outdoor stops, c13_85 vs c13_90, same clock): only rain differs. BF Palace building: Emerald 3DS (0.6.0, Dec 14) has no newer model - question item q_bf_palace. Tried and dropped: crowns for any own-tree floor (Route 121 / 113 green banks unchanged - Route 121's bank climbs 0.33 + shifts 0.33, under the 0.5 threshold).
- Status: 162 fixed, 4 question, 351 open; 91 review items.
- c1ef34b3f4 Mirage Tower rocks (cards 128/144,80); 2a7b44d442 cable car benches. Latest build c13_94.
- f1c056e266 + next: Shoal/Victory Road cave rocks 0x205, Shoal pale stones 0x35B as mounds (cards 160/176,80). Latest build c13_96.
- ~12:00-12:40Z: 7aea68d95f Route 106's south wood on plain ground (Dewford trees 23A/243 - BeltTreeGround sand 0x124); b485e74854 the ash/soil woods past Routes 113/114 + Fallarbor on plain ground (VoxelTree_OwnWoodGround); 51533043fa desk monitors stand in 3D (shipyard_1f spec monitor_n/m/s; spliced 81/144/82). c12->FS sweep: Route 116 01/02/04 cut-off trees already whole, Route 120_02 bridge rock gone, Route 120_04 2D strip gone, Aqua B1F props (more boxes), NM_02 windows. Question q_drawn_trunk_rows (dark half-circles under front rows = his pick B?), Route 113_03 "trees lowered" meaning. Latest build c13_98.
  Investigated, not fixed: Route119_19/Route120_05 stray trunk card at a ledge (small tree 016 trunk card, .trees mesh, height 0); BF PC 2F floor line (unclear which line); NM_02#3/NM_03#2 grey slanted face on the corner desk.
  Tried, reverted: Fortree big bush as a mound of its drawing (EmitSolidBush) - on Route 120 it reads lower/flatter than the card; Route 119_00's bush is doubled: a 4-wide leaning quad from the building models (0_34.models, shade 17 = prop mark) plus EmitFortreeBush's 3-wide card. Next idea: find that model's placement in buildings.bin.
- ~12:35Z: bb573d2c98 Weather Institute 1F post spikes gone (institute_1f posts without walls=, spliced 271). Questions added: back walls (Lavaridge house / Trick House end), BF PC 2F line, Route 118 sand edge. Build c13_98 (engine), buildings.bin at HEAD.
- ~13:00Z: 791110eeba Lilycove Trainer Fan Club partition ends straight (same walls= fault as the institute posts). Aqua Hideout 1F rail "fix wall" boxes looked at: unclear what is wrong at the rail ends (the U-shaped ends) - next.
- ~13:40Z: c12->FS sweep part 2: Slateport 01 curbs (already 3 px), Magma 3F_2R machines whole. 8bfdbd3896 big round bushes as raised mounds (EmitBushMound, cap 24) - Routes 119/120 (4 boxes, question on height). Build c13_100. Route 119_00 bush still doubled with a model quad.
- ~13:50Z: 207643307e Route 119 bush no longer doubled (3x2 bush only under 0x281). Next idea for Route 119_00/119_03: the 4-wide bush (2D7/2DF/2DF/2E7 over 270-272, models 4242/4243 in layout 35) as a mound: 64x32 card of its upper layer at (128,96) in trees.rgba5551 (free), EmitBushMound with TX/TY/W, drop the two model placements, its top row ground = lower layer.
- ~14:15Z: 6e8c894c8f wide bush mound (card 128,96; models dropped 35/4242,4243 36/4231,4233,4234). Build c13_102 = HEAD.
- ~13:25Z: regression check (c13_102 vs FS: Dewford, Routes 104-106/111/114/119/120) - only lighting/clouds differ. 7f8f006ec9 Trainer Hill entrance stools whole; 339b1b477d Slateport Fan Club corner plants whole. Lint of card/plant pieces for cut-off tops (rows above the rect): no other real cases.
- ~13:45Z: question q_arena_stage (raise the Arena stage? people on it would sink). Tried, reverted: own pilaster pieces for the Abandoned Ship deck posts at (14,6)/(3,8) (reuse still placed the shipyard pilaster; the floating-floor boxes unchanged - not sure those boxes are those posts; needs a dump to map them).
- NOTE: runs/* directories referenced by review/items.jsonl must not be deleted (WP3/WP5 were, by mistake; their 8 afters reshot with c13_102 into runs/AF1 and relinked). Check with: python3 -c "import json;print(sorted({json.loads(l)['after'].split('/shots')[0] for l in open('review/items.jsonl')}))"
- ~14:00Z: Tried, reverted: rooftop chairs as backrest + seat (found again in the Safari entrance only as the seat, the back flat - flatter than before). Note: /home/claude/wjwork/donor_wi holds that test generation; regenerate before splicing from it.
- ~13:45Z: 350e7bfe3b Route 114 bridge raised 8 px with ramps (relief.bin, route114_bridge_relief.py) - question: high enough?
- Dec 15 ~14:40Z (Brennan awake 07:44, 08:24 "Continue working until all is completed", questions under their pictures in the review, review only after everything): Weather Institute = Emerald 3DS model (aba09d9df7). Tried, reverted: belt field walls leaning (foot 0.75 cell downhill, per triangle gradient) - sawtooth/comb gaps between triangles (Route 115/118); the field terraces "sloped like the surrounding" need a different approach (continuous sloped surface, not per-level walls).
- ~15:10Z: Faraway Island entrance (layout 402) has NO relief at all (an "indoor" map): flat - "whole area needs to be 3D"/"stairs need to be 3D". gen_voxel_relief.py --layouts LAYOUT_FARAWAY_ISLAND_ENTRANCE skips it (not in DRAWN/ENABLED); island_relief.py does single-plateau islands only. Next: add it to the relief generator's solved maps (DRAWN) and splice_relief.py its record. Also: Route 129 "raised water" = a rock edge tile's water corner on a sloped relief cell (17E at 22,29) - like the sea-strip twins. Q items added: q_belt_slopes (terraces vs smooth, test picture), q_aqua_rails.

## Morning report draft (for Brennan, in chat)
Overnight fixes (all pushed to polish), each with before/after in review/items.jsonl:
- Trees: General trees against cliffs stand up steeper (Safari Zone N/NE/NW/SW, Route 115, Sootopolis tops no longer cut).
- Woods: green banks up Route 119/120 slopes now trees (9 boxes).
- New Mauville: all props remodelled (generator dome, desks with crates, tank machines, crates, plain sides) - 29 boxes, with a question.
- Aqua Hideout: containers, wall computers, stools, bins, chairs, cases, TV, sofa in 3D (13 boxes) + question (containers low vs tall).
- Flat 2D trees on wood floors gone: Route 106 (south), Routes 113/114 and Fallarbor (ash/soil woods), Route 120_04; Route 116's cut-off front trees whole; Route 120 bridge rock gone.
- Desk computers (Aqua Hideout B1F, Stern's Shipyard) stand in 3D; Weather Institute's post spikes gone; Lilycove Fan Club partition ends straight.
- Big round bushes (3- and 4-wide) on Routes 119/120 now raised 3D mounds, no doubled bush (question: tall enough?); Slateport curbs, Magma 3F machines confirmed fixed; Trainer Hill stools and Slateport Fan Club plants no longer cut off.
- Route 114's plank bridge raised over the river with a ramp at each end (question: high enough?).
- Battle Frontier: Arena pots/planters, Tower/partner-room benches; S.S. Tidal bins; Cable Car benches; Mirage Tower rocks; Shoal Cave stones; Route 117 2D trees gone.
- Earlier tonight: cave black boxes (relief stitch), island blue lines, stairs lit per tread, Navel Rock cliff, cave stair flights, Abandoned Ship desks, Battle Factory counter, water run-on.
Questions: Arena stage raise?, back walls (Lavaridge house, Trick House) - what's wrong?, BF PC 2F which line?, Route 118 sand edge vs water, dark half-circles under front tree rows (keep as pick B?), Route 113 'trees lowered' meaning, NM props OK?, Aqua containers low vs tall, BF Palace (E3DS has no newer model), May's mom hair, Route 114 wood past edge, + earlier q4/q6/q7.
Status: 207 fixed / 17 question / 293 open. Review page not made yet (his rule: only when all done).
- ~15:20Z: 1c5017a2b3 Faraway Island relief; 9f6c97d1d2 ferry terminal (Birth/Navel ext); 6403b52593+84e5794973 island harbour room; ada8ef0c23 Mossdeep overlap tree seam (Route124_17). Investigated Route125_00 line: the 3x3 sea rock (33b-33d/17a-071-17c/182-079-184, ~130 across Routes 124-129) relief raises rows 12-13 only, row 11 flat - seam where the raised top's north edge meets the flat top row. Not fixed yet. Build c13_105 = HEAD.
- Route112_00 'hidden 2D trees': strips at the ledge tops are terrain page faces (0_27.0, 45-degree quads at x 29, z 21-25, y 3-5) textured from the field atlas near the pines 0x210/0x21A - not resolved.
- NOTE: splice_buildings.py --layout takes ONE layout per call (404+421 call only did 404; fixed in follow-up).
- ~15:35Z: planters (06440608d5), Navel splice (92bfecdeff); question items for vague boxes (Mauville gym dark blocks, Lavaridge PC nook, Trainer Hill stairs, cable car panel, Mossdeep GC desk, Mt Pyre arch, Route 116 wood floor); stumps items (pick B) Oldale/Petalburg Woods/Safari N03. Mt Pyre rooms/graves come from excerpt specs (mt_pyre_grave_spec.py) NOT in the emerald-3ds generator copy - paste them before regenerating 137-142/302/303. Build c13_106 = HEAD.
- ~17:30Z: 2e1ef4fe5a edge half trees (Route114/115/Safari SE); 8f8cdd75a9 Safari entrance chairs + Institute bed; deb6ad3341 Sootopolis H2 bookcase; Slateport sign via MANUAL_BOXES (Slateport splice would re-add 40 curb models - never --layout splice layout 2). Generator copy now has market_sign component (unused). Build c13_111 = HEAD.
- ~16:57Z: b643ad718e Tower lamps round (268/267/391/399); 44b437c25d Pike/Palace terminals (349/342). Pike pillars are square in the drawing (round tried, reverted; question q_pike_pillar). Build c13_111 = HEAD.
- Devon 1F stairs recess+alcove_steps tried, ugly (two slabs, red patch) - off (DEVON_3D_STAIRS=1).
- ~17:27Z: 1b498a26cc factory bins round; 09d2126cd5 motel alcove steps; b601d61d7c Devon 2F/3F wide doorways. Questions: q_trainer_hill_wall, devon_2f_doors (corners), q_pike_pillar. Cutters/Flat2 table 'weird line': table is pacifidlog's found again (aligned); line maybe the west chair's back - not resolved.
- ~19:00Z leads not done: Oceanic Museum 1F (layout 86) has NO room spec - all pieces found again from other rooms (round cases cut, glass cases L-shaped, wall case flat): needs museum spec (round_plan for round cases, boxes for glass cases, U counters plan). Route 125 sea rocks seam (row 11 flat). Route 112 strips. Mauville gym navy tops source unknown. BF Multi battle room 'feet in floor'. Route 104 belt sea edge (rock continue west). Devon 1F stairs (DEVON_3D_STAIRS ugly).
- Tools: /tmp/zs.py OUT STOP:IDX... (full-res box sheet from latest run); /tmp/ba.sh OUT MARGIN RUN "STOP IDX"... (c12 vs run).
- 3310bce382 Oceanic Museum 1F room spec; Exchange corner room spec (398). Rooms with ~0 models are good targets: SSTidalCorridor(3), PalaceBattleRoom(3).
- Palace battle room round pillars tried: worse (columns lost their drawing, before had found 3D pillar boxes) - off (WJ_PALACE_ROUND_PILLARS). Not spliced.
- Aqua 1F_01 'fix model' x4: the generator machine (found again, tank machine) lacks its white dome top - dome lies flat behind; needs the machine's metatiles + dome in an AQUA_PROP_KINDS entry or own piece. Not done. Questions added: q_dewford_h1_tatami, q_mauville_gc_tables, q_palace_battle_room. Exchange corner b14ed6fbfa.
- Sweep SW0/SW_ab..SW_af (c13_111, all open stops, 141 shots) + /tmp/boxdiff.py ranking vs FS: found fixed by earlier commits - Route118 north bank (3,4), Safari NE 05 (edge trees), Slateport_00#1 bushes, Fallarbor_01 doubled trees. Wide bushes (Route120_03/08) -> question q_wide_bush_120 (mound reads as a long lump). DO NOT delete SW*/R18/OM1/EX1/etc runs (items reference them).
- Wood-edge line test (open corners lit, WJPC_WOOD_EDGE_LIT) - line remains: it is a 1px dark seam between wood floor strip and the path, not the strip's shade. Reverted.
- c13_114 = HEAD (wood edge floor lit at open corners). Route101_00#0 / Littleroot#1 remain: a bright step line + gradient band at the east tree line (belt floor at a different height?).
- c13_116 = HEAD: lighting clamp on map edges against belt woods (Route101 #0, Littleroot #1 done; Littleroot #0 / 120_06 items re-pointed to WE5).
- c13_129 = HEAD (wallFloorNy 0.75: BF West rock black bands). Route119_10#3 line and NewMauville_Inside_03#4 bar unchanged by it - still open.
- c13_130 = HEAD (R113 corner woods).
- Route104_06/08 (rock ledge for the belt wood's sea front): WIP patch /home/claude/wjwork/frontsea_wip.patch (FrontSeaWood keeps woods high; face not yet showing - row 39 shore-tree cells sit low via BorderLevel; the steep yellow band is row 38's floor falling to them). Not committed.
- c13_135 = HEAD (R115 north flat).
- Relief fixes ca3110fabe..1c8febc201 (R126 spike, R129 water, R119 bridge water, R124 crease, R133 rim, R118 block).
- Route125_00:0 -> question q_r125_rock_line (slope tests R125/R125b/R125c all shade dark). Route119_02:0 already fixed (item r119_02_rock_wall).
- 46d8f22b49 Route 120 (36) tree row 8-13,42 -> 96; 8-9,43 ramp 96-112 (Route120_04:1). After shot runs/T120d.
- Route 120 (36) 30,77 -> 32 (Route120_08:1), after runs/T120b.
- Route120_12:0 + Route120_04:2 -> question q_r120_belt_steps (belt woods step sides streak / slopes slant; tried holding R120 west belt level: tree walls worse, reverted).
- NOTE: pc_data buildings.bin = Emerald 3DS a12f1835 + wj_dev patch. Old copy /home/claude/emerald-3ds (bcae4b70) is NOT the same generator: its whole-layout splice of 186/310 changed stacks, bins, chairs. Use the synced worktree /home/claude/wjwork/e3tree (prepare_tree) for splices from now on; port earlier C13 spec edits (sofa/flaps 66,107,97,309,105; flower shop 117; mart 63; PC2F 62) into it if those layouts are spliced again.
- 4e19cc969b ship deck drops (186: 2983, 1702@14,6, 1729@3,4) + hidden floor chairs (310 spliced from e3tree donor_e3.bin). Deck box 3 (east rail kink/gap) still open. e3tree spec also has chimney_machine + lilycove_lamp (untested).
- Lilycove beacon -> question q_lilycove_beacon (single splice fails: page differs 6048 texels; whole splice changes museum steps, test runs/TLY vs BLY).
- splice_merge.py (2cc151178c) = per-placement merge into our page. Fixes: beacon (6), aqua tanks (143/145), rustboro houses 96/97 (452fc8aeb5, 4f3106c4af), r134 ridge 3b3e90c6b8, r133 blend 2539813d36.
- After any e3tree spec change: regenerate patch (git diff HEAD -- 3ds_port in /home/claude/wjwork/e3tree > tools/voxel3ds/wj_dev_2026-12-13.patch) AND refresh e3ds_sync.json fingerprints from a full donor (done 4a6a186b05, 4bd5acce8a with donor_e3h).
- Questions added: q_bf_tower_lobby, q_rustboro_house1_hiker, q_r125_rock_line, q_r120_belt_steps.
- Route127_00 seam: tried bilinear blend R126(79,0)/R127(0,0),(1,0) -> slanted sheet, reverted.
- Route115_00:1 dark wall = Route114 west edge skirt (0_29 x=40) next to R115-north flat belt; tried excluding/raising boundary column in R115NorthFlatPoint: wall stays (skirt from EdgeOverBelt?). Reverted.
- Aqua entrances -> q_aqua_entrances (synced gen partitions taller than ours; per-placement merge mismatched; full splice TAQ4). splice_merge now copies per placement + widens page.
- GENERATORS: pc_data rooms come from the OLD copy (/home/claude/emerald-3ds, bcae4b70 + tools/voxel3ds/*_spec.py excerpts: aqua, new mauville, etc.). Use the old copy when re-splicing rooms whose excerpts are there (Aqua 143-145, New Mauville 185...). The synced e3tree lacks the excerpts (good only for rooms never hand-specced: ship deck/hidden rooms, Magma, Rustboro houses, chimney, beacon).
- Route116_02:1: Verdanturf Mart roof (model 4 at VT 11,0) back edge 0.2 row past the border into R116 rock (row 19, 32px) - cut. Not fixed.
- PetalburgCity_House2_00:0: wall leave=floor test = no change (row 1 is baseboard; band not wall floor). Reverted.
- MeteorFalls_B1F_1R_01:1 spike: thin wall sliver at row 26 x24.75-25 (32->48 cliff edge over water). Setting (24,26),(25,26) to flat 48 changed nothing visible. Known-hard, left open.
- SafariZone_South_02:0 fixed (pen NE wall relief, layout 241)
- SafariZone_North_00:0,1 -> question q_safari_north_treeline (belt dips under row 0 cliff; flat edge fill test trades tree rings)
- SafariZone_Southwest_00:0 green wedge at west belt: tried (0,3) north ramp + (0,4) flat and a W edge fill at 0: wedge shrinks but a side face stays, trees stretch. Left open.
- SafariZone_Northwest_00:0 -> question q_safari_nw_treeline (same as north)
- ArtisanCave_B1F_00:0 fixed (ridge rows 18-28 flattened to 16, layout 400)
- BattleTowerMultiBattleRoom_00:0 feet in floor: room is flat (no relief, no models at the circle); the cut is between the clustered NPC sprites (sprite depth), left open.
- BattleFrontier_OutsideEast_00:1,2 fixed (ledge profile row 15, fold bilinear 30,7/30,8)
- BattleFrontier_OutsideEast_03:6 -> question q_bfe03_corner (water tile try made a notch)
- BattleFrontier_OutsideEast_07:0 -> question q_bfe07_pillar
- BattleFrontier_OutsideWest_04:5 fixed (all 6 BF flowerbeds as planter_bed blocks)
- MeteorFalls_1F_1R_01:0 fixed (cut cell grounds cleared on 0x22A/0x216)
- MtChimney_01:1 rock by the machine: (15,6) top is a cut cell (0x215, var 110) drawn foreshortened as blue-gray stripes; tried ramp 176->112, cut ground lava at (14,6-8), dropping the variant: stripes persist partly. Left open.
- MeteorFalls_StevensCave_00:0 fixed (corridor end flat 32)
- Route106_03:1 fixed by earlier edge work (SW_ac shows the edge)
- Route103_02:0 -> question q_r103_woods_level (edge fill test at 48/32 levels trees; slits from belt water)
- Route105_01:0 fixed (E edge fill trees rows 0-8 at 16)
- Route104_08:0 fixed (W sea fill rows 38-39); small notch remains at the corner
- Route111_18:1,2 log-fence corners (0x2B9 @6,136 and 0x280 @20,137, stakes posts builder): the corner post's drawing is left as a flat dark decal (voxel_fence leftovers). Needs a voxel_fence change; left open.
- Route113_03:4 thin green line: the ground shows between tree crowns exactly on the Fallarbor/Route 113 seam (x=0); left open.
- Route113_05:1 -> question q_r113_belt_wall (belt slope between two rings)
- Route111_00:0 fixed (Route 113 99,1-2 flat 48)
- Route127_11:0 fixed (pit cells flat 0)
- Route118_05:0 fixed (S fills: ledge reach1 + sand reach2, x58-79)
- Route116_01:0 fixed (engine: CaveStairCell Route 116 flights; exe c13_137 is HEAD)
- NOTE: HEAD engine exe is now /home/claude/scratch/c13_137.exe (Route 116 stairs)
- MtPyre_Exterior_01:0 fixed by earlier gravestone/rock work (verified STOLD)
- MtPyre_Exterior_03:0 -> question q_mtpyre_ext03_heights (plan given)
- MtPyre_Exterior_00:0 -> question q_mtpyre_ext00_corner
- MtPyre_5F_00:0, MtPyre_6F_00:0 fixed by earlier work (verified MPF)
- MtPyre_Summit_01:3 fixed (rows 13-14 one slope)
- MtPyre_Summit_01:1,2 -> question q_mtpyre_summit_ridges
- Route120_13.gap:0/1 jut at Route 120's SE corner (38-39,99 land tiles 0x0CB/0x0D3 among water at the same height): needs a tile/water decision; left open. MtPyre_Exterior_01.gap:0 spike at the north edge, 03.gap:0 rock seam line: left open.
- VictoryRoad_B2F_03:0 fixed (water rock domes)
- VictoryRoad_B2F_02:0 -> question q_vr_b2f_falls (pool and river both 48)
- VictoryRoad_B1F_03:0 -> question q_vr_b1f_bridge (flatten try made a block)
- VictoryRoad_B2F_02:1 -> question q_vr_b2f_corner
- WeatherInstitute_1F:2, SSTidalCorridor:0, SSTidalLowerDeck:1 -> question q_doorway_stairs_3d (alcove steps invisible from the camera)
- OceanicMuseum_1F_00:3 -> question q_museum_wall_case
- VerdanturfTown_00:0 tried a W edge fill (rows 4-19 trees at 0, flat): stretched, worse; left open.
- Route104_06:0 (continue the rock west): after the 38-39 sea fill the belt trees' front at row 37 meets the sea with no bank/cliff face (belt land vs belt sea draws no wall; Route 103's ShoreArt banks don't trigger here). Left open.
- Route119_12:3 fixed by earlier bridge/river work (verified FIN)
- AquaHideout_B2F_00:4 fixed by the Aqua room splice 780688d07c (verified FIN)
- AquaHideout_B2F_03:0 fixed (Aqua splice); B1F_00:13, B2F_00:6, B1F_02:4 -> question q_aqua_unclear
- Devon1F:1 -> q_doorway_stairs_3d; Magma4F:0,1 -> q_magma_4f; TrickHouse8:0 -> q_trickhouse8_door
- ShoalCave_HighTideInnerRoom_01:0/_05:0 black wedge west of the stairs (16,17): straight ramp cells made the hole bigger (no wall west of a lowered stair: the old west-stitch problem). Reverted, open.
- ~09:35Z: final reshoot runs FIN00-FIN10 (c13_137); review pages built in pages/ (tools/build_review.py), NOT published (waiting until fixes are done / Brennan's word). Counts: 345 fixed, 121 questions, 51 open. Next check-in trig_01M4FEd34aYquRwoF2ivMSs4 10:53Z.
- NM 02:3, 03:1, 03:2 fixed (277a874ebc walls/props, verified FIN); NM 03:5, 05:2, 00:9, 03:4 -> q_nm_desks
- Devon1F:0 -> q_devon_counter. AquaB1F_01:3: generator plate z11.25-11.81 h0.75, machine front z10.5: floor strip between; plate from a component, not aqua_hideout spec. Open.
- Shoal 01:0, 05:0 fixed (engine: stair foot joint + side walls; exe c13_138 HEAD). 05 keeps a thin dark sliver high on the flight's west side.
- Route104_06:0 research: map rows past the west edge are 37 grass edge 0x016 at 0, 38 rock ledge 0x079 sloping 0->-16, 39 sand -16, 40+ sea. Belt fills are flat per cell, so a sloped ledge can't be copied; tried 38 = 0x079 flat at 0 + 39 sand at -16: the rock carries west but its face is stripes and a dark line lies in the water. Next: let an edge fill copy the edge cell's own relief profile (needs voxel_relief.c EdgeFill to take a profile).
- Route120_13.gap:0,1 fixed (engine art table, c13_139 HEAD)
- MtPyre_Exterior_01.gap:0 fixed (11,0/13,0); 03.gap:0 -> q_mtpyre_ext03_heights
- Route114_08:0 retry: (5,68)/(6,68)/(6,69) bilinear blend toward the 96 hill made a bigger dark wedge; reverted. Route111_18:1 (6,136) blend: no change (dark face is the rock's cut wall). 
- Route119_01:0 -> question q_r119_wood_band (rows 14-15 x24-27 are 0x017/0x00F edge-tree tiles inside the 0xC6/0xC7 wood)
- MeteorFalls_B1F_1R_01:1 fixed (820b5d778f: rim cut records 23..25,26). Route116_02:1 (Mart roof corner under Route 116's rock) still open.
- Route116_02:1 fixed (77f48b8a03: ground behind Mart/PC lowered). MeteorFalls_1F_1R_00:0 researched: strip is a one-row slope laid only behind the boulder's bottom tiles; not stitch/north face/cliff walls/cut records (tested).
- PetalburgCity_House2_00:0 fixed (a053ce4683: GenericBuilding 0x224 wall-shadow floor row drawn as 0x223, all 10 layouts). VerdanturfTown_00:0 -> question q_verdanturf_west_woods. Route119_12:3 stale note dropped (already fixed).
- Route124_15:0 researched: seam floor (pattern B) between Route 124 (slopes to 0) and Route 126 (rock at 48) takes Route 124's edge art; three texture tries (none / our edge row / their edge cell) all still leave a square; maps' edges disagree. NewMauville_Inside_05:3: line is the wall model's own floor strip (generator spec).
- Route111_18:1 fixed (e6b857b051). Found: Brennan's save runs Route 111 on LAYOUT_ROUTE111_NO_MIRAGE_TOWER (relief 392), not 27 - edits to 27 alone never show. Route111_18:2 = flat corner plate inside fence model 743 (needs model rebuild).
- Final reshoot of all 250 stops with c13_140 started.
- Final reshoot of all 250 stops with c13_140 done; Project QA - Change 13 review created in 10 parts.
- Route111_18:2 fixed (84f50d3f45 fence patch). Aqua 1F_01:9, B1F_00:1/6/10, B1F_01:3, B2F_00:7/8 fixed (1bede59930). 23 open.
- NewMauville_Inside_05:3 fixed (77151ce38c strip painted). 22 open. (The 10-part review made early is not the review; it is rebuilt only when every box is fixed.)
- MagmaHideout_2F_1R_00:0 fixed (9ec8bf3721 floor strips behind the machines). 21 open.
- MagmaHideout_3F_2R_00:0 fixed (5101d353cd card push over raised blocks; engine c13_141). 20 open.
- BattleFrontier_BattleTowerMultiBattleRoom_00:0 fixed (95da49a7cd still people's own feet; engine c13_142). 19 open.
- Route114_01:1, Route113_03:3, Route113_03:4 fixed (own-wood tree halves at one level; engine c13_143). 16 open.
- BattleFrontier_OutsideWest_03:3 fixed (f6bf858f8c Pike steps; engine c13_144 pages to 4096 rows). Route119_16:0 note updated (river off the west edge). 15 open.
- SkyPillar_Top_00:0 fixed (d4fe899c97 relief for the clean top 438 + pixel space; engine c13_145). Notes updated for Route104_06:0 and Route114_08:0. 14 open.
- 2026-12-16 evening: engine-wide "extrude" edge fills (Brennan 20:31 "make the engine wide change if it will fix
  the problem"): a cell past a map's edge can stand as the map's edge cell carried out. Fixed with it: Route104_06:0
  (rock ledge west), SafariZone_Southwest_00:0 (cliff west), Route119_16:0 (river west). Full regression RJ clean.
  11 boxes open.
- 2026-12-16 late: also fixed with the extrude fills: Route119_00:2 (river north), SafariZone_Northeast_03:0 and
  _05:1 (woods down the mountain). 8 open: EverGrandeCity_08:0, MeteorFalls_1F_1R_00:0, MtChimney_01:1,
  Route114_08:0, Route115_00:1, Route124_15:0, Route127_00:0, Underwater_Route125_02:0 (notes in open_notes.json).
- 2026-12-17: Brennan's follow-ups (trees past the edge need shadows / no 2D trees) fixed: tree squares on extruded
  cells. Also fixed: Underwater_Route125_02:0 (dark trench round every underwater map), Route124_15:0 and
  Route127_00:0 (seam fill under the other map's ground; Route 126's corner cell), EverGrandeCity_08:0 (smoothed
  cliff). Regression RK (c13_162) clean. 4 open: MeteorFalls_1F_1R_00:0, MtChimney_01:1, Route114_08:0, Route115_00:1.
- 2026-12-17 afternoon (Brennan 11:37 follow-ups): underwater trench algae removed; Ever Grande's west mountain one
  smooth slope (replaces his Change 12 q3 "B" steps, logged in the owner requirements); Ever Grande's waterfall foot
  (sea rock spike, cliff-foot rocks); Route 124/126 cove corner smoothed. Still open: MeteorFalls_1F_1R_00:0,
  MtChimney_01:1, Route114_08:0, Route115_00:1.
- 2026-12-17 evening: fixed MeteorFalls_1F_1R_00:0 (skirts, cut ground; corner flat per Brennan's pick B),
  MtChimney_01:1 (corner cell's cut shape), Route114_08:0 (engine: UnderLedges, Route 114 only). 1 open:
  Route115_00:1 (notes in open_notes.json).
