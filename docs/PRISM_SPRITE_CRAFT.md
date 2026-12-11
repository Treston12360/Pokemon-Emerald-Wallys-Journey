# Project Prism - sprite-editing checklist (Brennan 2026-12-08 20:46: "try researching into how to better your sprite
# making/fixing skills ... let me now what you find out and how it helps")

Research sources (read 2026-12-08): Chesu's "GBA/DS Trainer Overworld Tutorial" (PokeCommunity), Lospec "Pixel Art
Outlines" parts 1-2, Pixel Parmesan "Anti-Aliasing Fundamentals", the Scroll Boss "Frankenspriting" tutorial,
FFHacktics head-swap tutorial, general pixel-art mistake guides (pillow shading, banding, doubles, jaggies).

Rules every Prism fix is checked against before a review goes out:

1. Head swaps (players_bw.py, people_ow.py HEAD_SWAP): line the head up on every frame the same way - eyes/face
   first, then the head's middle over the body's middle (median of the body rows, not the feet or the back of the
   old head). Cut at the neck; remove leftovers of the old head (floating outline, hair-tie pixels) on every frame.
2. Parts from two sprites must be the same size and build; side and front frames the same height and width; all
   frames of one motion the same size (walk vs run).
3. Light comes from above and a little toward the viewer: light on top of hair/hats/heads, dark underneath. Never
   shade from the outline inward (pillow shading); no bands of colour that follow the outline.
4. Outlines: black on the outside of the body; where two parts meet inside (arm on torso, hair on face) use a dark
   shade of the part's own colour, not a thick black line. No doubles (extra corner pixels), no lone outline pixels,
   no gaps in the silhouette after removing something (fill and re-outline).
5. Hair: one colour ramp for the whole head of hair (2-3 close shades), shiny highlight on top; recolour every shade
   of the old hair, including the darkest/bottom one.
6. Removing a part (hat, headset, arm): rebuild what was under it from the other side (mirror), the same frame's
   neighbours, or the original sprite - never leave a dent, hole or bump.
7. Small eyes on overworld sprites are black 1x2 slits (Gen 3/4/5 style) unless the reference shows otherwise.
8. Keep detail minimal at 32x32: big readable shapes; when Brennan says "reference the original sprite", copy that
   sprite's shapes (hat size/shape, face height, clothing blocks), not just its colours.
9. Check every fix at 6-8x zoom next to the original Emerald sprite AND in the game, before the review.
