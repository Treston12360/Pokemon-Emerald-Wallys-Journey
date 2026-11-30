# POL-68: capital letters on the naming keyboard (2026-11-29)

Brennan 19:38: "when naming a pokemon the first letter always makes itself lowercase even when you try uppercase.
prioritize this and publish once fixed."

**Cause:** commit ec06267d ("Decapitalize all game text", 2026-11-03) also lowered letters that are not text to
read but the keys themselves. The capital-letters page of the naming keyboard (`sKeyboardChars` in
`src/naming_screen.c`) became `Abcdef` / `Ghijkl` / `Mnopqrs` / `Tuvwxyz`: the keys still showed capitals, but
every letter except A, G, M and T went in small. The keyboard turns to small letters after the first letter (Gen 6
behaviour, `AUTO_LOWERCASE_KEYBOARD`), so this showed up as "the first letter is always small".

**Fix:** the same lines put back as they were before ec06267d (nothing else in that commit changed):
- `src/naming_screen.c`: the capital page `ABCDEF .` / `GHIJKL ,` / `MNOPQRS ` / `TUVWXYZ `, and
  `sText_AlphabetUpperLower` (A-Z a-z).
- Same mistake, same commit: `src/text_input_strings.c` Union Room chat keyboard capitals (`ABCDE` ... `UVWXY`;
  they are both the keys shown and the letters typed), `src/string_util.c` hex digits `0123456789ABCDEF`,
  `src/dodrio_berry_picking.c` player letters `ABCDEFG`.
- Not changed: the titles ("Your Name?", "Box Name?" ...) - those are text, and stay in the owner-approved style.

**Test (Linux build, same code as the .exe):** new game, Birch's "What's your name?", B pressed on the capital page,
then r-e-n-n-a-n (`type_brennan_script.txt`, run with `WJPC_SCRIPT=s.txt WJPC_3D=0 WJPC_NO_UPDATE=1`).
Before: `brennan`. After: `Brennan`. Pictures: `POL-68_naming_before_after.png`, `POL-68_naming_closeup.png`.
Pokémon nicknames, box names, the online name/password/code screens use this same keyboard table.

**Affects:** names typed before this build stay as they were saved. Online game codes are matched without caring
about capitals (tandem_net.c SameCode), so codes worked before and still do. A password whose letters were typed on
the capital page was saved small; typing it again on the capital page now gives capitals (the screen always showed
the real letters, so type what it showed). `kanto-port` has the same lines from ec06267d (ARIA's branch: told in
docs/TASKS.md, not changed there).
