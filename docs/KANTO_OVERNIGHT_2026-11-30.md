# Overnight 2026-11-30 — updates and questions for Treston (for the code phrase "I'm awake")

ARIA-only file (story content inside). Owner's order (01:39-01:40): items + K7 Kanto 3D without stopping, then a visual
audit of every Kanto location, fix what it finds, go back to the story, publish when everything is done. Everything
below was saved for the code phrase instead of asking during the night.

## Done overnight
- v0.12.8 published (chapters 6-11).
- S-ITEMS: 129 item changes (Mega Stones placed, later-gen TMs, pooled items -> held items), list in
  `docs/KANTO_ITEM_LIST.md`.
- K7 Kanto in 3D: Kanto trees, room shells with furniture, big floor plans, town buildings, ledges
  (`tools/voxel3ds/`, `pc_data/voxel/`). 148 Kanto layouts in `buildings.bin`.
- Chapter 12 part 1: the handover at Five Island, Blue's approved call, Blue arrives (2D-tested).
- Chapter 12 part 2 (DRAFT): the stairs in Varnell's office, Blue's "never a lower floor", the holding bay (built
  from the bay mockup you saw, Void colours), the tank logs, the "Good night, Aria." terminal, the confrontation with
  your four lines kept exact, and the reveal. Pictures: see below.
- 2D audit of every Kanto map: nothing game-breaking.
- 3D audit of every Kanto map: see "Audit" below.

## Questions (story)
1. **[ANSWERED 2026-12-05: "Looks fine" — approved as built]** **Holding bay** — built from `docs/kanto_mockups/bay2.py` with the Void recolour (pictures in
   `docs/kanto_mockups/bay_ingame_*.png`). OK as is? The way back up is an Aqua Hideout wall doorway left of the core.
   Not built yet: the tank "breathing" pulse, Red Alert (ch. 13), the fluid tint on the legendaries.
2. **Stairs** — FireRed's Rocket Hideout stairs appear in Varnell's office (left side, under his machines) from the
   moment Blue arrives. OK, or should it be a hidden door you open?
3. **Ch. 12 DRAFT lines** — every line except your four is DRAFT: Blue's stairs lines, Varnell's "You shouldn't be down
   here", Blue's "This is what it was all for", the reveal ("Aria. Her name was Aria. / Rocket took her Clefairy. She
   went into Pokémon Tower to get it back. / She never came out." / "Project ARIA was never about the tears, Blue. It
   was always about her." / "A world without her isn't worth having."), the four tank logs. Text is in
   `tools/aria_ch12b_build.py` (dictionary `T`).
4. **Music in the bay** — FireRed's Rocket Hideout theme for now. Which track do you want?
5. **Chapter 13** — needs: Varnell's battle team (the four legendaries + which others, levels), Aria's sprite (no
   official one exists; frankensprite like Varnell's?), the portal/Tower scene blocking. Not started.
6. Earlier DRAFT lines in chapters 6-11 still wait for approval (listed in `docs/KANTO_SCRIPT.md`).
7. The forged transfer order's signer: Oak was proposed. Still open.

## Questions (other)
8. Kanto Mart items: which shops sell which new items (not changed overnight).
9. Fog maps (Navel Rock, Dotted Hole, Lost Cave) look washed out in 2D — FireRed's own fog. Keep?
10. Kanto mountains and cave cliffs are flat in 3D (cliff shapes not solved yet for FireRed maps). Next 3D task?

## Audit
3D audit: every Kanto map (419) warped to in 3D under Wine, one picture each, sheets reviewed by eye.
Found and fixed:
- **Saves could load the wrong map layout** after a version that added a map in the middle of the layout list
  (ch. 11's vault in v0.12.8 shifted all later Kanto layouts by one). Fixed in the game: a save's layout number is
  only kept when a script really swaps that layout in; otherwise the map's own layout loads. New maps are now added
  at the end of the list (rule 8 in KANTO_TASKS.md).
- The ch. 12 bay was first inserted the same way: moved to the end before release.
- Gideon (FireRed's scientist) reappeared in the warehouse during the story: hidden until the story ends.
- 3D art tools looked up two FireRed tilesets by the wrong name (no change to the built 3D data; tools fixed).
Still open (pictures in the audit sheets):
- Cerulean bike shop / Lost Cave entrance (grey screen) and Cerulean House 1 (black floor, magenta rug): retested on
  their own in 2D and 3D 2026-11-30 07:2x - all three draw correctly. The bad audit pictures were taken mid-load.
