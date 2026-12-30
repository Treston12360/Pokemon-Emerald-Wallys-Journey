# Wally's Journey — Owner Requirements / Permanent Project Memory

**Authority:** This is the standing record of the owner's requested design for Pokémon Emerald: Wally's Journey. Read this file **before** making changes, planning work, or claiming completion. Preserve these requirements between sessions. When the owner changes a decision, update this file in the same commit. Do not silently change the design.

**Project (owner, 2026-11-13):** a **native Windows game, `WallysJourney.exe`**. No GBA ROM is made, tested or released any more, and no GBA limit applies; old GBA `.sav` files must still import. Where older rows below say "ROM", "GBA build" or "emulator test", read "the .exe" and "test in the .exe".


## Owner PC bug reports — 2026-11-15 (reported; NOT fixed)

Owner reports the following six issues in the native Windows game. Treat these as authoritative **symptoms/desired behavior**, not verified root causes or completed fixes. The specific report and reproduction/ownership audit is `docs/PC_OWNER_ISSUES_2026-11-15.md`.

- "the houses lost their color for some reason"
- "there is black lines inside of certain areas like granite cave, pokemon center"
- "Allow us to leave the battle before the 3d battle transition happens once entering battle" — **CLARIFIED AND OWNER-LOCKED 2026-11-15**: skip the 3D cinematic battle introduction to reach the normally initialized battle command menu **immediately**, including the **Run** command in wild battles. Do not force-end a battle before its initialization, ignore normal Run success/restrictions, or allow escape from mandatory trainer/scripted battles. Exact skip button/input and implementation details are still to be agreed; **NOT implemented or tested**.
- "the zoom isn't working in 2d for some reason"
- "sometimes with certain screen settings the start menu goes off the screen and is too big"
- "the trees outside usually on the outskirts of the screen changes when you change routes"

All six require reproduction and testing in the actual Windows executable and both 2D/3D modes where relevant. Respect existing POL-6/POL-8/POL-30 and shared renderer work claims; no file or branch may be overwritten without coordination. **Documenting a report is not a fix.**

## Story, characters and world

- Emerald's core Hoenn adventure remains recognizable, but the story is rewritten/enhanced around **Wally's Journey**.
- **Norman remains the player character's father.** This is an explicit owner correction and must not be lost.
- Wally has **more rival battles** throughout the journey. His personality arc begins shy and unsure, then gradually becomes noticeably more confident, capable, and cool as the story progresses. Wally ultimately becomes **Hoenn Champion instead of Wallace**. Wallace is referred to as the **previous Hoenn Champion**.
- Wally is a prominent rival with an **extremely challenging, competitively cohesive team of six Hoenn Pokémon**. Optimize synergy, coverage, abilities, moves, held items, AI, and difficulty. Avoid copying another important character's signature ace. The precise final roster is **not confirmed here**; do not invent or freeze one without consulting the owner/record.
- May remains important as a rival/character.
- **Mega Evolution is restricted to Gym Leaders/gym trainers, the Elite Four, Champions, rivals, Steven Stone, and Battle Frontier opponents.** Ordinary route/world trainers must **not** Mega Evolve. Owner exception (2026-10-24): reformed Maxie and Archie as title-defense challengers may Mega Evolve (Camerupt, Sharpedo). Determine eligible gym-trainer battles deliberately; do not extend Mega Evolution to ordinary trainers.
- **Steven Stone gives the player the Mega Bracelet inside Wally's house after the player defeats Norman.** Steven acknowledges how much the player has grown, explains he found the bracelet while traveling in another region, and says he believes it can help the player reach new heights. This is the authoritative scene and timing; supersedes all earlier May/Steven and fifth-gym speculation.
- The relevant starter's Mega Stone should be available. Exact availability and Mega battle distribution still need implementation validation; do not claim they already work in the ROM.
- Gym Leader rematches should upgrade teams and grant/use a Mega Evolution where a leader did not have one previously.

## Quality-of-life mechanics

- Both **Mach Bike and Acro Bike** can be owned and used without returning to Rydel's shop to exchange them.
- **TMs are reusable/infinite**, not consumed when taught.
- **Field HM effects** require the relevant Gym Badge and HM item, but **never require any party Pokémon to know, be able to learn, or be compatible with the HM move**. Press A on a Cut tree, smashable rock, Strength boulder, etc., to activate the field move via the normal interaction; Surf/Dive/Waterfall must work at their map prompts too. Party-member selection is an internal visual effect only. Fly and Flash remain accessible via field actions without teaching the moves. Preserve this rule for all eight HMs.
- **HM acquisition/story dialogue overhaul:** Existing moments where other characters simply hand out HMs should use fitting normal dialogue instead where necessary; Gym Leaders will explain that unlocking an HM's field use through the badge means the player need not teach the move to any Pokémon, and the Gym Leader also awards the corresponding HM. Audit each HM, badge, map event and story dependency so the game never loses a required HM or locks progression.
- Pokémon can **relearn eligible moves conveniently**, in the spirit of Pokémon Legends: Arceus, without permanent lockout of previously learned moves. Final UI/implementation details need verification.
- An optional **game speed-up** should not pitch-shift, accelerate, or distort music; test it in the Windows game rather than promising arbitrary speedups.
- **Following Pokémon:** party Pokémon can visibly follow the player in the overworld, with appropriate sprites/behavior and **correct shiny variants** for shiny Pokémon.
- **Shiny odds: 1 in 4,096** for ordinary shiny generation; audit applicable encounter, gift, breeding, and static-generation paths and document deliberate exceptions.
- **Champion title defenses:** after becoming Champion, the player should be able to defend the championship in repeatable challenges; design proper triggers, teams, and progression.

## Gen 1–9 ecology and complete Pokédex obtainability — HIGH PRIORITY

- **Every non-legendary/non-mythical Pokémon species from Generations 1–9 must ultimately be obtainable in a single-player save** through a combination of wild encounters, evolution, breeding, gifts, fossils, and appropriately implemented events/other methods. Do **not** require one ambient wild slot for every evolved species.
- Across all games, review **all available Pokédex habitat/ecology descriptions** and historical wild encounter locations, including older and newer mainline entries. Make Hoenn placements believable for climate, terrain, season/weather, tide, elevation, caves and water environment. Favor canonical Hoenn placements where appropriate. **Do not infer ecology from typing alone.**
- Preserve Hoenn's native wildlife and progression; don't indiscriminately dump every species onto routes.
- Make **starters, pseudo-legendary families, and Pokémon historically very hard to find genuinely extremely rare**: typically at most **1% conditional probability per encounter method/rod** where applicable, only in a very small number of appropriate locations. Repeated slots must be added to obtain effective probability. Check scarcity across the *whole region*, not just each map. Stronger evolved pseudo-legendaries must remain highly exceptional, if encountered wild at all.
- Treat elusive species such as Feebas, Spiritomb, Rotom and fossils through appropriate limited habitats, conditions or acquisition mechanics. **Legendary and mythical species must not appear as ordinary ambient grass/surf/cave encounters**; special encounters/events require their own explicit plan.
- A Pokémon's **wild level must never be below the level at which it evolves under this project's actual evolution rules**. Include custom Emerald Legacy-style level changes. For stone/friendship/other special evolution mechanics, manually check story progression rather than inventing a single level threshold.
- **Crucial owner clarification:** If a catchable pre-evolution can legitimately evolve into its later stage, the later stage **does not need any wild placement** if no believable location exists. All species still must be obtainable, with their actual evolution, breeding, item, form and event requirements validated. Prioritize *family obtainability + plausible ecology* over inflated counts of unique wild species.
- Preserve **Pokémon Emerald Legacy-inspired solo evolution levels** instead of relying on a **Linking Cord**. Explicitly rejected: stocking Linking Cords or requiring them for solo trade evolutions. The broader evolution design must be checked species-by-species; do not automatically force all item evolutions to become level evolutions. Known verified code examples include Machoke→Machamp 38, Graveler→Golem 38, Kadabra→Alakazam 42, Haunter→Gengar 42. Gen 5 Karrablast/Shelmet were temporarily configured to evolve at level 38; treat that as this project's provisional extrapolation, **not a verified Emerald Legacy canonical rule**.
- Single-player completion cannot depend on link trades, inaccessible version exclusives, mutually exclusive one-off evolution items, or unavailable evolution conditions. Verify item shop/pickup availability, repeatable acquisition when needed, breeding and form mechanics.

## Research and acceptance criteria

- Maintain a **species-by-species evidence ledger** listing cross-generation Pokédex observations, documented game encounter locations, habitat justification, proposed Hoenn map/method, conditional effective encounter rate, minimum wild level, evolutionary line availability and remaining proof.
- Use `src/data/wild_encounters.json` and actual species/evolution definitions as source of truth. Existing scripts under `tools/` provide **partial static checks**; they are not proof of complete obtainable Pokédex.
- Check encounter slot structure, map/method rates, rod subgroups, starters and pseudo family rarity, effective repeated-slot rate, habitat fit, underleveled evolutions, species line reachability, and no unintended legendary/mythical ambient encounters.
- The initial audit identified **261 underleveled wild slots among 1,362 checked slots**, across Hoenn plus bundled non-Hoenn maps. **22 Hoenn slots were subsequently changed to catchable earlier stages** (commit `a04f4310`), with family-aware validator updates. Those source changes are committed but require fresh full-audit execution, ROM compilation, and emulator testing; never present 261 as the current post-change count without rerunning the audit.
- Build `WallysJourney.exe` and play-test encounters, evolutions, story, HM badge gates, TMs, bike switching, move relearning, Mega Evolution and save/load stability in it. Never claim a feature is fully complete until verified in the game.

## Status and decision hygiene

- **Requested** is not the same as **implemented**, **static-audited**, **build-passed**, or **emulator-verified**. Label status honestly in reports.
- The wild encounter ecology effort and cross-game Pokédex review are **not finished**. Do not give an invented percentage of completion.
- Prioritize the encounter/ecology/obtainability work when asked to 'continue' in this workstream, rather than diverting into unrelated trade-evolution changes.
- Related technical evidence: `docs/WALLY_WILD_ENCOUNTER_ECOLOGY.md`, `docs/wally-wild-evolution-level-audit.md`, `docs/WALLY_SOLO_EVOLUTION_ITEM_CHECKLIST.md` (legacy item checklist may contain outdated Linking Cord assumptions; this file takes precedence).
- Record future owner decisions and corrections here promptly and update conflicting docs/tests. When unresolved, state what's undecided rather than fabricate specifics.

## Current active work and resumable checklist (2026-10-16)

- **Active:** audit and correct remaining underleveled encounters without introducing implausible levels or habitats. Keep the earlier stage available; an evolved stage needs no wild placement when evolution is reachable.
- **Next:** run full static validators again, review their exceptions, and check complete evolution-chain reachability, including alternate forms, items, breeding, and event sources.
- **Then:** research Pokédex ecology and actual historical game locations for every Gen 1–9 family; maintain sourced per-species placement and rarity ledger and rebalance wild tables accordingly.
- **Later verification:** build the Windows game, run tests and play-throughs for wild encounters, evolutions, key story/QoL mechanics, and saving.
- **Update 2026-10-17:** static obtainability proof (0 missing Pokédex numbers), sub-1% mechanic and full underlevel correction are done; see the status ledger. Still open: alternate forms, deeper per-species habitat research, and emulator certification.

## Explicit owner decisions added 2026-10-16

The owner specifically rejected ordinary route trainers using Mega Evolution. Eligible categories only: gym trainers and Gym Leaders, Elite Four, Champions, rivals, Steven Stone, and Battle Frontier trainers. Steven gives the Mega Bracelet at **Wally's house after Norman is defeated**, with a speech celebrating growth and describing its discovery on a journey in another region. Wally develops from shy to confident through more rival battles and **replaces Wallace as Champion**; Wallace is identified as the previous Champion. Add following Pokémon with shinies, 1/4096 shiny odds, Champion title defenses, tougher Gym Leader rematches with Megas, and Gym Leader HM explanations and awards rather than relying on former HM-giver scenes.

**Implementation status:** These are confirmed owner requirements, NOT claims that scripts, assets, logic, trainers, or emulator tests are complete.

## Recovered earlier-conversation requests requiring tracking (2026-10-16 retrospective)

These points were recovered from earlier Wally's Journey discussions and compared with this file. An **idea discussed** is not the same as a final owner-approved specification.

- **Experience sharing / EXP All — CONFIRMED:** Support ordinary EXP Share and an EXP All mode. **EXP All must redistribute/scale experience rather than grant substantially more total progression.** A player who uses normal EXP Share should not end up underleveled relative to an equivalent player using EXP All, assuming comparable battles/participation. Define precisely how participation, party size, switching, fainted Pokémon, level curves and bonuses interact; benchmark matched playthroughs and tune around comparable overall team progression. Do not promise all six individual Pokémon always have identical levels across modes, or artificially inflate total EXP. If the player can select EXP All, document the mode control and verify it works.
- **Z-Moves — CONFIRMED OPTIONAL FEATURE:** Z-Moves must have an explicit **On/Off toggle in the in-game Options menu** so players who dislike them can play without them while players who enjoy them can enable them. Default setting and whether the toggle also disables opposing trainers' Z-Moves must be designed and tested consistently; do not silently make Z-Moves mandatory. Unlock timing, Z-Crystal acquisition and which opposing trainers use them remain unresolved. The setting must persist through save/load.
- **Feebas:** Prior discussions identified **special Feebas encounter/evolution changes**. Current Route 119 Good Rod hook is an existing implementation detail; preserve it until the precise owner-approved rarity/access mechanics are reconciled with original conversation decisions. Don't assume the 10% Good Rod conditional mechanic fulfills the exceptionally elusive target.
- **Wally rival frequency:** Earlier planning mentioned **12 or more Wally battles** and a developing rival relationship/character memory. Treat 12+ as a prior planning target, **not a finalized exact battle count**; confirm story pacing and record all final battle triggers.
- **Starter Mega Stone specificity:** The post-Norman Steven sequence should grant or enable access to **Sceptilite, Blazikenite, or Swampertite as appropriate for the player's chosen starter**. A prior discussion proposed Steven granting the matching stone in the same scene. Align the final script with the owner's confirmed starter-stone requirement, not a generic stone.
- **Wally's final team — OWNER APPROVED (2026-10-16):** Armaldo, Mawile, Ludicolo, Crawdaunt, Flygon and Mega Gardevoir (the Champion team already in `trainers.party`). His earlier battles build toward this six, starting from Ralts. The owner also approved retiring Wally's Victory Road rematch tiers to free trainer slots, since Wally becomes Champion.
- **Testing:** in the Windows game (`WallysJourney.exe`, or the Linux build of the same code with the test-script harness).

The above historical details must be checked against newer explicit owner instructions before implementation; newer decisions always supersede older brainstorms.

## Owner clarification: optional Z-Moves and EXP parity (2026-10-16)

- Z-Moves are requested as a game feature, **toggleable in the Options menu**. This must work for different players' preferences; it is not merely a debug switch.
- EXP All should spread/scale the experience awarded rather than create a progression advantage over normal EXP Share. **Matched game progression should result in comparable overall team strength/levels**. Compare total earned team EXP, level distribution and party-size effects with repeatable battle fixtures and playthrough checkpoints.
- Do not confuse equivalent overall progression with identical level for every party slot at every moment; avoid making EXP All users inherently stronger or penalizing ordinary EXP Share players.
- Both are **confirmed requirements, not implemented/tested features** at the time of this update.

## Battle systems, trainer AI, and implementation reuse — confirmed owner requirements (2026-10-16)

- **Physical/Special split:** Use the modern **per-move** Physical / Special / Status distinction rather than determining damage category solely from move type as in original Pokémon Emerald. Audit current engine configuration and move metadata first; if already supported, verify it rather than reimplementing.
- **Upgraded trainer battle AI:** Trainers should make noticeably smarter choices about moves, switching, type matchups, abilities, team synergy and battle strategy where appropriate. Difficulty should be **challenging but fair, never impossibly hard**. Scale intelligence and teams appropriately to trainer rank, story progression and available player resources. Ordinary trainers should not be tuned like competitive Champions, and still **must not Mega Evolve**.
- **Prefer existing compatible mods/implementations when sensible:** Before building major features from scratch, investigate existing Pokémon Emerald / pokeemerald-expansion / other fan-game implementations and patches. Compare compatibility, maintenance, code quality, licensing, integration cost, behavior and testing effort. Reuse/adapt proven code when it saves effort and preserves the desired behavior; implement internally when that is simpler, safer or more maintainable. Do not claim another project's feature has been integrated without testing.
- **Status:** These are confirmed requirements. Whether the current engine already supplies the physical/special split or sufficiently advanced trainer AI must be audited before calling either complete.

## Catch-rate realism and legendary spectacle — confirmed owner requirements (2026-10-16)

- **Catch-rate balance throughout Gen 1–9:** Audit species capture rates as well as encounter frequency. Pokémon that are canonically elusive, unusually powerful, or exceptionally rare should generally be harder to catch, while ordinary early-route wildlife should remain approachable. Encounter rarity (how frequently it appears) and catch rate (capture probability when found) are **separate mechanics**; evaluate both together using historical mainline catch rates, habitats, progression, and available Poké Balls. Avoid a blanket formula that would make every 1% encounter unfairly difficult or overwrite canonical rates without justification.
- **Kyogre and Groudon should feel grander and more legendary:** Make their respective story encounters more dramatic and meaningfully difficult to capture. Investigate improved or more imposing **movesets**, sensible battle levels and potentially **enhanced base stats**, with the exact values decided through balancing. Their upgrades should convey exceptional power without making story progression unreasonably difficult, breaking competitive/battle balance, or creating impossible captures. Evaluate presentation, cinematic story scripting, battle AI and encounter behavior as well as raw stats.
- **Important:** Treat proposals to change canonical base stats as a design decision requiring explicit review and testing; consider story-specific enhancements before changing species base stats globally (which could affect caught Pokémon and opponents everywhere).
- **Status:** Requested and documented; no claims that catch rates, legendary stats, scripted encounters, or movesets have been modified or emulator-tested.

## Sub-1% encounters — confirmed owner clarification (2026-10-16)

- Some exceptionally elusive non-legendary Pokémon should have **effective wild encounter probabilities below 1%** when their established scarcity, historical games, and habitat ecology justify it. **1% is a ceiling for many rare species, not a universal floor or fixed target.**
- Choose rarity case-by-case using cross-game encounter precedent, Pokédex ecology, availability elsewhere, location restrictions, encounter method, and capture difficulty. Avoid making every starter or pseudo-legendary equally rare by default.
- Existing ordinary encounter tables have 1% as their smallest slot. A claimed 0.1%, 0.5%, etc. requires a **real implemented/tested extra encounter-selection mechanic or other mathematically correct method**; do not fake sub-1% rates in the JSON table.
- Test effective per-method and per-location rates, and confirm rarity remains fair: extremely rare Pokémon must still be legitimately obtainable, without misleading UI odds or inaccessible conditions.
- **Status:** Confirmed design requirement; sub-1% runtime encounter implementation and empirical verification have **not** been certified.

## Evolution-item ecology and rare Mega Stone exploration — confirmed owner requirement (2026-10-16)

- **Every required evolution item must be obtainable in a single-player save**, through a variety of thematic sources rather than only being purchasable. Suitable routes include hidden overworld items, visible pickups in remote/deep locations, held items on appropriately related wild Pokémon, quests, NPC rewards and selective shop stocks. Item locations should make ecological and lore sense, reward exploring Hoenn, and be documented in a complete acquisition ledger.
- **Held-item sources:** Where appropriate, give specific wild species a chance to hold a relevant evolution item, with deliberate and verifiable rates and a reachable wild encounter. Verify the actual loot/Thief/Covet mechanics and ensure that obtaining the item is not dependent on unavailable events or inaccessible species.
- **Consumable item renewability:** One-off hidden items and rewards can make exploration exciting, but do not accidentally block a full living Pokédex or multiple evolutions; provide a legitimate repeatable route for items that players may require multiple times. Avoid forcing all items into shops as the only renewable method.
- **Mega Stones:** Treat stones as **rare and meaningful exploration rewards**, preferentially hidden deep in caves, remote routes, ancient ruins, mountains, underwater locations, and other appropriately themed places. Match each Pokémon's stone to credible habitat, lore and progression. Avoid distributing every Mega Stone in a generic shop. Some story-given stones are allowed where previously specified, especially the player's starter Mega Stone in connection with Steven's post-Norman sequence.
- **Progression and balance:** Keep early overpowered Mega Stones appropriately gated. The player's Mega Bracelet is received from Steven in Wally's house after Norman, and stone placement should respect that moment. Ensure all intended Mega Stones are actually obtainable and that hidden pickups, event flags, item balls and wild held-item tables work in the compiled ROM.
- **Item-access audit:** Maintain a per-item ledger with source type, map/species, acquisition conditions, minimum story progression, repeatability, quantity needed, and test evidence. A mention of an item in code is not proof it can be acquired.
- **Status:** Confirmed owner wishlist, not yet fully placed, verified, compiled or emulator-tested.

## Additional recovered ideas and constraints (historical cross-check)

**These were discussed earlier but are not all confirmed final specifications. Preserve them for design review; never silently implement an unapproved idea.**

- **Following Pokémon — CONFIRMED ALWAYS ON:** Party Pokémon follow the player by default, including correct shiny variants. **No Options toggle or other player-accessible switch to disable following Pokémon.** This overrides the earlier suggestion for a following toggle.
- **EXP All toggle — clarified historical intent:** An in-game choice between standard EXP Share and EXP All was discussed. Honor matched progression parity and verify save persistence, not just balancing.
- **No Dynamax or Gigantamax:** The owner earlier explicitly excluded them. Z-Moves were initially excluded as well, but the **newer explicit instruction supersedes that**: Z-Moves are allowed with an Options toggle. Do not accidentally add Dynamax/Gigantamax.
- **Wally-side narrative features — CONFIRMED:** PokéNav calls/messages, occasional Wally team-up/double battles, Wally visibly traveling across Hoenn, and recurring rival dialogue that reflects his growing confidence and journey. The approximate 12+ rival-battle count is still a planning target rather than an exact approved number.
- **World/activity expansions — CONFIRMED:** Enhance Secret Base activities, expand Pokémon Contests, expand Battle Frontier content, and provide more meaningful discovery/exploration interactions. Maintain the already-confirmed Champion title defenses, Gym Leader rematches, and Battle Frontier Mega eligibility. Exact activity designs and rewards are still to be scoped and tested.
- **HM script conflict reminder:** Earlier brainstorming entertained removing some handed-out HM items entirely; the **latest owner instruction wins**: Gym Leaders grant the relevant HMs and explain field use without teaching a move, while former HM-giving NPC scenes receive normal replacement dialogue. Verify that all HM gates remain functional.

**Status:** This is a historical checklist and conflict resolution, not evidence of implemented features. The owner may prioritize or approve the suggested side activities before development.

## Owner approval of previously suggested features (2026-10-16)

The owner explicitly approved **all previously suggested Wally narrative, exploration, Secret Base, Contest, and Battle Frontier expansions** and reiterated the choice between normal EXP Share and balanced EXP All. **Exception: following Pokémon must always be enabled by default and cannot be disabled through any in-game toggle.** Correct shiny follower appearances remain mandatory. No Dynamax/Gigantamax remains in effect; optional Z-Moves with an Options toggle remain in effect. These decisions supersede older 'suggested' labels and any proposed follower toggle. Features remain requested, not certified implemented.

## Modern move-effectiveness hints — confirmed owner requirement (2026-10-16)

- During move selection, show the modern Pokémon-style effectiveness label for each attacking move against the current opposing Pokémon, **but only after the player has previously encountered that Pokémon species** (seen/registered in Pokédex as appropriate to the game's intended seen-state rules).
- Labels should communicate **super effective**, **not very effective**, and **no effect** (immunity), with neutral moves shown consistently according to the chosen UI style. Do not reveal type matchup hints for truly unseen species.
- Calculate hints with current battle typing and relevant known mechanics rather than hardcoded species guesses. Handle dual types, transformations/forms, and temporary type changes where feasible. Distinguish nominal type-chart effectiveness from abilities or other hidden modifiers so the UI does not unfairly reveal unrevealed abilities or claim certainty it cannot support.
- Integrate neatly into the GBA move-selection UI without interfering with move names, PP, targeting, animations or menu performance. Inspect existing pokeemerald-expansion support and compatible implementations before writing a new system. Test seen vs unseen species, immunity, dual types, and state persistence in emulator.
- **Status:** Confirmed owner request; implementation and verification have not been established.

## Living Hoenn — seasons, weather, lights, routines and wildlife (owner-approved wishlist, 2026-10-17)

**Goal:** A living, beautiful Hoenn. This section records the owner's complete brainstormed wishes, **not implemented/verified features**. Preserve GBA performance, legibility, seamless story progression and existing region identities.

### Four real seasons, each lasting 48 hours IRL

- Use **48 real-world hours per season**: **spring → summer → autumn → winter → spring**, one full cycle every **8 real-world days**. This **replaces the earlier month-based seasonal schedule**. Count elapsed wall-clock time, even while the game is closed, not playtime. Use a stable clock anchor to avoid reset on reload/map change; handle invalid RTC, clock rollback and emulator compatibility without corrupting saves. Do not force a season-selection option that the owner has not requested.
- Seasons must show real **map artwork/palette/tileset changes**, not only colored daylight filters:
  - **Spring:** new green growth, blooming flowers, blossoming trees, soft refreshing colors, intermittent spring rain.
  - **Summer:** lush leafy trees, green grass, warm sunlight, brighter clear weather, occasional afternoon storms.
  - **Autumn:** visible trees with varied **red, orange, gold/yellow and brown leaves**, fallen-leaf touches, changing grass and bushes, cooler light, overcast/rainy days. Different trees can change differently rather than all using one palette.
  - **Winter:** actual falling snow and snow/frost on trees/ground **where appropriate to geography**, including elevated/cooler places; chilly daylight, winter rain in lower coastal and tropical places, not snow everywhere.
- **No Black/White-style season-only paths:** no snow pile ladders, changed collision, seasonal obstacles, blocked roads or mandatory items hidden behind the clock. Map layout, warp access, Cut obstacles, scripted story sequences and available services remain the same every season. Seasonal visuals are aesthetic, not a progression mechanic.
- Small unobtrusive **“Spring/Summer/Autumn/Winter has arrived in Hoenn”** notice the first time the player goes outside after a change; only once per change and never during important cutscenes.

### Realistic local weather that changes naturally

- Each route/city has its own weather determined by **biome, elevation, season, terrain, coastline and neighboring weather fronts**, instead of the same weather throughout Hoenn or pure unrelated map RNG. A route may just happen to be rainy on a particular day; weather can differ between routes and towns while being consistent at borders.
- **Gradual weather transitions:** clouds gather, skies darken, wind begins, drizzle grows into steady rain or a storm, occasional distant thunder, then clearing skies. Avoid abrupt weather popping when crossing maps or saving and loading. Use deterministic/stable state as appropriate; do not require actual weather-service/internet access.
- **Fortree/Route 119** humid and regularly rainy, mist, occasional thunderstorms; **Route 113/Mt. Chimney** retain volcanic ash and wind; **Route 111 desert** mostly hot/dry, occasional sandstorms; **Routes 114–115/Meteor Falls/highlands** cool mist/rain and plausible winter frost/snow; **Slateport/Lilycove** coastal breezes and passing showers; **Pacifidlog/open-ocean routes** tropical wind, sun, showers, sea mist. Other locations similarly tailored, with reasonable adjacent-route continuity.
- Preserve special weather for **Groudon/Kyogre/Rayquaza story events**, map-specific hazards and underwater maps; never override required weather or make critical NPCs, routes, species or events inaccessible. Weather-specific wild encounters may change *rates* but must not make Pokédex completion require months of waiting.
- **PokéNav local weather forecasts** for towns/routes, using the same underlying weather schedule rather than invented unrelated predictions.

### Atmospheric day/night and automatic town lights

- Distinct visually convincing **dawn, morning, daytime, dusk, evening and night**, smoothly transitioning and maintaining readable map/character colors, consistent interiors and follower sprites.
- **Streetlights automatically illuminate at night**; glowing **house windows, porch lamps, street/shop lights** switch on where those fixtures/windows exist. Homes have varied schedules, some go dark late; shops may shut their lights, while Pokémon Centers stay lit overnight. Do not illuminate every building identically.
- Lights may turn on **earlier during overcast storms**; where feasible, light pools and subtle wet pavement/puddle reflections enhance rainy nights. In snowy evenings, warm windows contrast with cold outdoor scenery. Keep reflections/lightning tasteful, readable and performant, never strobing.
- Preserve the original game's environmental tone, with appropriate city-to-city differences.

### Responsive people, Pokémon and ambience

- **NPC schedules/routines:** people travel between sensible existing spots during day, evening and night; go home, visit shops, shelter from rain, use umbrellas, seek shade on hot days, or visit beaches on pleasant days. Dialogue reacts to season, weather and time and respects milestones. **Never** make Gym Leaders, HM/story NPCs, critical services or quests unavailable due to NPC schedules; avoid blocking doorways/paths.
- **Visible wildlife:** small appropriate Pokémon in grass/trees/sky/coastal water, flying overhead, moving through underbrush or briefly surfacing, plus occasional realistic weather/season reactions; not swarms that overwhelm the GBA or battles.
- **Follower reactions:** a following Pokémon can respond to rain, snow, sunny beaches, hot springs, landmarks and weather, where feasible without disrupting gameplay.
- Seasonal/time/weather encounter variations must **preserve every required species/form as obtainable on a single save** without real-month waits; rare pseudo-legendaries stay appropriately rare. Preserve established lore/ecology placement, and Deerling/Sawsbuck seasonal forms should match the newly agreed **48-hour cycle**.
- **Ambient audio:** forest wind/leaves, rain against rooftops, insects/crickets at night, distant thunder, birds, water and waves; mix subtly under original music and do not alter music speed or pitch.
- Tasteful extras: falling/blowing leaves, seasonal blossoms, small environmental discoveries, optional weather-reactive NPC conversations/rewards, and **visible recovery after the legendary weather crisis** (repair work, cleaned-up environments, public reactions using appropriate existing locations).
- Locations should feel distinct across conditions: e.g., Fortree at autumn dusk with red/orange/gold trees, rain, warm windows and people seeking shelter.

### Implementation and certification notes

- **Existing baseline (observed in code, not end-to-end gameplay certified):** pokeemerald-expansion day/night is enabled (`OW_ENABLE_DNS TRUE`, `OW_TIMES_OF_DAY GEN_LATEST`, `OW_USE_FAKE_RTC FALSE`); Wally's Journey currently has **real-calendar-month season selection**, season-dependent daylight tint, deterministic per-day map weather on eligible sunny/cloudy maps, and Deerling/Sawsbuck seasonal wild forms. These are **not** the newly requested 48-hour seasons or full foliage/snow/window-light/NPC/weather-front systems.
- Build in stages: (1) RTC correctness and stable 48-hour cycle; (2) seasonal foliage/snow/tile/palette art; (3) geography-aware weather and smooth transitions; (4) night exterior/window/street lighting; (5) schedules, reactions, ambient audio and optional PokéNav forecasts; (6) emulator and physical hardware performance/collision/save tests.
- Reuse compatible upstream day/night, seasonal tile, weather and palette techniques when licenses permit. Check maps, story flags, weather clashes and frame rate in the Windows game. (No GBA limits apply — see AGENTS.md "NO LIMITS".)
- **Acceptance tests:** all four seasons on the same map; tree recolors visually obvious; snowy and rainy routes where appropriate; changing between routes without unnatural weather snapping; day/night window and streetlights; NPCs behave sensibly; same path access in every season; full Pokédex remains achievable; time advances predictably after 48 hours offline; no wrong dialogue/cutscene/screen glitches, corrupted saves, or unacceptable performance loss.

**Status (2026-10-17): OWNER-APPROVED WISHLIST. All new features in this section require implementation and gameplay verification; do not mark complete because related older tint/weather code exists.**

**Progress (2026-10-17):** Stage 1 clock switched — `WallyJourney_GetSeason` now uses 48 real hours per season from the RTC (spring → summer → autumn → winter, 8-day cycle; keeps counting while the game is off; broken/missing clock falls back to summer). The existing season tint, per-day seasonal weather and Deerling/Sawsbuck forms follow the new cycle automatically. build-passed, not emulator-verified. Stage 3 weather (build-passed, not emulator-verified): `WallyJourney_SeasonalWeather` / `WallyJourney_UpdateLiveWeather` in `src/wally_journey.c`. Seven weather regions (west coast, inland, Route 111 desert, highland, Fortree rainforest, east coast, southern ocean). At most one weather front a day crosses Hoenn west → east (0–8 h delay per region), so neighbouring areas match. Each front builds up and clears: overcast → rain or storm → rain → overcast (owner playtest 2026-10-17: the engine's "sunny with clouds" weather draws cloud reflections through ledges and other see-through tiles, so the living-weather system no longer uses it; grey autumn days are overcast instead, and town lights only switch on early for real storms). Season shapes fronts (spring showers, short summer storms, long grey autumn rain, winter cold rain and snow on Routes 112/114/115 and Mt. Pyre). Local character: Fortree afternoon downpours and canopy mist, dawn sea mist and summer tropical showers in the south, mountain mist, coastal fog, desert stays dry. Weather re-checks once a minute while standing on a map and fades in/out through the normal weather engine; only scripts-free, controls-free moments. Applies only to maps whose header weather is sunny, cloudy or the Route 119/123 cycles; ash, story weather (`FLAG_SYS_WEATHER_CTRL`), coord-event weather (Route 111 sandstorm) and scripted weather are never overridden; a broken clock leaves header weather. Simulated over 20 weeks: ~74% fair, 12% cloudy, 11% rain/overcast, 1% storm, 2% mist, snow only in highland winters. Coord-event weather tiles on Routes 111/119/120/123 that only flip between sunny, cloudy, rain or the old daily cycles now defer to the regional weather (desert sandstorm, ash, fog and shade tiles still work); Route 120's fixed rain strip only applies while story weather is active. Mt. Pyre keeps its own mist.

Stage 5 pieces (build-passed, not emulator-verified): **season notice** — "Spring/Summer/Autumn/Winter has arrived in HOENN" once per change, the first time you're outdoors and free to move (`WallyJourney_TrySeasonNotice`, `VAR_WALLY_SEASON_SEEN` 0x40A8; a new save starts quietly; never during scripts, fades or story weather). **PokéNav forecast** — the PokéNav region map shows "Now: Rain" and "Clearing in 3h" (or "Storm in 2h", "No change soon") for every route and for towns you can't fly to yet, using the same schedule as the routes; fly-able cities show the current weather at the end of the name row when it fits.

Stage 2 foliage (build-passed, not emulator-verified; checked with offline map renders of Fortree, Route 104 and Route 114): outdoor tileset palettes are recoloured when they load (`WallyJourney_ApplySeasonalFoliage`). Only greens change: spring fresher yellow-green; summer untouched; autumn red/orange/gold/amber with a different colour per palette so tree types differ (Fortree's canopy turns red-orange); winter dull green on the coast and frosted near-white foliage on Routes 112/114/115. The autumn day tint was softened since the leaves now carry the colour. The primary palette is re-coloured when a connection leads into or out of the frosted highlands. Limits: palette recolouring cannot add new art, so there are no blossoms, fallen leaves or snow drifts yet, and any green roof or sign on an outdoor map changes colour with the trees.

Stage 4 town lights (build-passed, not emulator-verified): built on the engine's existing light sprites, spawned automatically from each outdoor map's warps (no map edits). Pokémon Center "P.C" and Mart "MART" signs glow. (Door porch glows were removed after owner playtest feedback 2026-10-17: they read as glowing doors; windows carry the house light.) Lights come on in the evening, at night and under storm/overcast skies. Pokémon Centers stay lit all night, Marts switch off at 22:00, each house goes dark at its own hour between 22:00 and 02:00, and about 15% of houses stay dark (`WallyJourney_IsLightOn`, `SpawnWarpLights`).

Stage 5 townspeople (build-passed, not emulator-verified): 118 outdoor flavour NPCs (generated list, `tools/gen_wally_ambient_npcs.py` → `src/data/wally_ambient_npcs.h`) go home at night (about 65%), some leave early in the evening (20%) and some shelter during rain or snow (45%), a different mix each day. Only NPCs whose script is plain text are listed; trainers, story characters, item givers, flagged NPCs and any NPC a script refers to are excluded, so nothing can block progress. Hidden NPCs never move to new spots, so doorways can't be blocked.

Winter snow cover (build-passed; checked with offline renders of Routes 112, 114, 115): on the snowy highland routes in winter, light earth, paths and sand also turn snow-white while dark cliff faces keep their colour, alongside the frosted trees.

Follower reactions (build-passed): new follower lines for snow (Ice types love it, others catch snowflakes or huddle close), thunder, mist, Lavaridge hot springs, spring air, summer by the sea, autumn leaves and winter cold (new `MSG_COND_SEASON` follower condition).

Visible wildlife (build-passed, NOT emulator-verified — highest-risk item): the engine's overworld wild encounter system is switched on (`WE_OW_ENCOUNTERS`). Up to 4 wild Pokémon at a time appear and move in grass and water from the same encounter tables (rare visitors and seasonal forms included); walking into one starts the battle. Hidden random encounters still happen as before. They despawn when entering towns and never spawn in the Battle Pike/Pyramid. Options menu **SEE WILD MONS ON/OFF** (`FLAG_WALLY_OWE_OFF` 0x35; new games start ON) turns them off if they cause problems. Upstream recommends uncompressed overworld graphics for this feature to avoid VRAM issues; we kept compression on (ROM space), so watch for sprite glitches.

More (build-passed, not emulator-verified): **spring blossoms** — in spring some tree types flower pink (e.g. Route 114's forest, Fortree's palm crowns) while others turn fresh green (checked with offline renders). **Falling leaves / petals** — in autumn (red-orange-brown leaves) and spring (pink petals), six small sprites drift and flutter across outdoor maps in fair or cloudy weather, blown gently west (not on the open sea, in the desert or during story weather; skipped if no sprite palette is free). **Seasonal NPC lines** — ten townspeople (Rustboro, Slateport, Verdanturf, Lavaridge, Fortree, Lilycove ×2, Mossdeep ×2, Pacifidlog) say something different in spring, autumn and winter (`WallyJourney_GetSeasonForScript`); summer keeps their existing line.

**House windows and street lamps (owner-playtested 2026-10-17: door glow removed, window glow lowered 8 px to sit on the pane; window positions checked on offline night renders of every town):** building windows next to each door now glow in the evening, at night and in storms, sharing their house's lights-out hour (22:00–02:00, some houses stay dark). Window metatiles were found by scanning every Hoenn building front next to a door and checked by eye (General houses and Gym fronts; Petalburg/Littleroot/Oldale, Rustboro, Dewford, Slateport, Mauville/Verdanturf, Lavaridge, Fallarbor, Fortree, Lilycove and Mossdeep house styles). Rustboro's street lamps light up for the whole night. Sootopolis and Pacifidlog houses have no visible windows.

Still to do in this section: NPCs walking between spots, ambient audio.

## Standard Poké Ball only — confirmed owner requirement (2026-10-16)

- **Only the standard Poké Ball may be used or obtained.** Remove all other player-facing capture ball varieties (Great, Ultra, Master, Premier, Luxury, Dive, Net, Timer, Quick, Dusk, Repeat, Safari and other special balls) from shops, gifts, pickups, held-item pools, rewards, crafting, PC/item menus and capture-item availability. Keep relevant internal engine definitions if required for stability; do not recklessly delete constants or break save compatibility.
- Ensure new-game starting inventories and all trainer/event rewards and scripts no longer hand out forbidden ball types. Update NPC dialogue and item descriptions as needed.
- Audit any required Safari Zone, story, tutorial, scripted captures and other ball-specific game mechanics. Convert or adapt them so **standard Poké Balls** work correctly without progression locks.
- **Owner correction on catch difficulty:** Do **not** soften or increase catch rates merely because only standard Poké Balls are available. The owner already catches Pokémon with only regular Poké Balls and explicitly wants difficult captures, especially **harder Kyogre and Groudon**. Design intentional, challenging capture rates rooted in rarity/lore; keep catches mechanically possible (not guaranteed, artificially easy, or literally impossible) and verify the mechanics without using Poké Ball-only restrictions as a reason to make legendary captures easier.
- Verify there is an affordable, repeatable, accessible supply of regular Poké Balls and that normal and special encounters remain completable on a single save.
- **Status:** Confirmed request and recorded in wishlist. Not yet implemented or tested.

## Owner override: preserve hard captures despite Poké Ball-only rule (2026-10-16)

The owner explicitly rejects rebalancing captures to be easier to compensate for restricting the player to ordinary Poké Balls. **Kyogre and Groudon must still be harder to catch**, and exceptionally elusive species may remain difficult to capture. Keep regular Poké Balls as the only obtainable/usable ball, but do not inflate capture chances as compensation. Supersedes any earlier language implying ball-only gameplay must force softer catch rates.

## Post-Elite Four event Pokémon and event items — confirmed owner requirement (2026-10-16)

- **After defeating the Elite Four for the first time**, unlock the event distribution items and legitimate in-game access paths for all applicable event-exclusive Pokémon supported in Wally's Journey. This includes **Deoxys and Jirachi**, plus other event Pokémon across Generations 1–9 as applicable to the game's supported species and event content. No real-world limited-time distributions, outside codes, trades, or online dependencies should be required.
- Event items should lead to **meaningful, themed quests or special encounters** at appropriate destinations, rather than simply putting every mythical Pokémon in ordinary wild grass. Preserve or appropriately adapt iconic encounters such as Deoxys's Birth Island event where feasible. Design similarly appropriate experiences for Pokémon such as Jirachi, rather than assuming all event species already have an original Emerald event map.
- **All such rare event Pokémon must be exceptionally hard to catch** (including Deoxys and Jirachi), consistent with the owner's Poké Ball-only rule. Do **not** increase capture odds to compensate for the lack of Great/Ultra/Master Balls. Ensure the encounters are mechanically possible and have sensible retry behavior if a player fails.
- Define the full event species/item acquisition matrix: species, event item if relevant, where/how it is received after the first Elite Four clear, encounter map and script, prerequisite flags, rematch/retry behavior, and verification evidence. Some mythical Pokémon originally had no event item; create an appropriate equivalent quest/unlock rather than inventing historical distribution items.
- **Unlock timing:** The first Elite Four victory is the gate; do not require additional Champion title defenses or unrelated postgame completion unless part of a justified individual quest. Account for Wally replacing Wallace as Champion when triggering this postgame flag.
- **Status:** Confirmed owner requirement; event unlocks, distribution, custom quests, difficulty tuning, and emulator verification remain to be implemented/audited.

## Implementation status ledger (2026-10-16)

Status words: **code-in** = written and compiles; **build-passed** = the Windows game builds; **game-verified** = played in the Windows game.

| Requirement | Status | How it's done |
|---|---|---|
| Both bikes from Rydel | code-in (earlier) | `MauvilleCity_BikeShop` script gives Mach + Acro |
| Reusable TMs | code-in (earlier) | engine switch `I_REUSABLE_TMS TRUE` |
| HM field use without teaching | code-in (earlier) | `WallyCanUseHmWithoutTeaching` in `field_move.c` + party menu; needs badge + HM item + compatible mon |
| Move relearning (Legends-style) | code-in (earlier) | engine summary-screen relearner, TM and pre-evo moves |
| Following Pokémon, always on, shiny | code-in (earlier) | engine `OW_FOLLOWERS_ENABLED TRUE`, no disable flag (`B_FLAG_FOLLOWERS_DISABLED 0`) |
| 1/4096 shinies | code-in (earlier) | `SHINY_ODDS 16` |
| Physical/special split | code-in (engine default) | `B_PHYSICAL_SPECIAL_SPLIT GEN_LATEST` |
| Effectiveness labels for seen species | code-in (engine default) | `B_SHOW_EFFECTIVENESS SHOW_EFFECTIVENESS_SEEN` |
| No Dynamax/Gigantamax | code-in (earlier) | `CanDynamax` returns FALSE outside tests |
| Steven Mega Bracelet + starter stone in Wally's house | code-in | Steven is hidden until Norman is beaten (`FLAG_HIDE_WALLYS_HOUSE_STEVEN`), then waits in Wally's house with the growth / other-region speech, gives the Mega Bracelet (engine Mega Ring item renamed) and Sceptilite/Blazikenite/Swampertite for the chosen starter, then leaves |
| **Gym Leaders award HMs** | code-in | `data/scripts/wally_journey.inc`: each Gym Leader gives the HM their badge unlocks and explains no teaching is needed. Fixes a soft-lock: earlier work removed every HM giver while field use still required the HM item. Leaders re-check on every talk, so a full Bag can't lose an HM |
| **Poké Ball only** | code-in (this batch) | All Emerald marts, item balls, hidden items and NPC gifts changed; every general mart now sells Poké Balls; Trainer Hill, Lottery (Master Ball jackpot → PP Max), Lilycove ladies, Battle Tent, Resort Gorgeous and the 10-ball bonus give Poké Balls; `AddBagItem`/`AddPCItem` convert any other ball to a Poké Ball as a safety net. Catch rates unchanged. Safari Balls untouched (Safari Zone uses its own counter). FRLG-only maps not edited |
| **Mega Evolution only for eligible trainers** | code-in (this batch) | `CanMegaEvolve`: opponents may Mega Evolve only in Gym maps, Frontier/link battles, or if class is Leader / Elite Four / Champion / Rival (Wally, Brendan/May, Steven). No trainers currently hold Mega Stones; team upgrades still to do |
| **EXP Share vs EXP All** | code-in (this batch) | Options → EXP. MODE. SHARE = normal held item. ALL = the total a normal player would get (participants + one EXP Share holder) split evenly over all eligible party members, so no extra total EXP. Saved in `FLAG_WALLY_EXP_ALL_MODE` |
| **Z-Moves On/Off** | code-in (this batch) | Options → Z-MOVES; default ON; OFF disables Z-Moves for everyone in battle. Saved in `FLAG_WALLY_Z_MOVES_OFF`. Z-Crystal placement still to do |
| Options menu scrolling | code-in (this batch) | Options list scrolls (7 rows visible) to fit the two new rows. Built in-house; the "New Options Plus" community patch targets vanilla pokeemerald and would need porting |

Still to build: Wally story/rival battles/Champion arc, gym leader HM scenes, upgraded rematches with Megas, Champion title defenses, Kyogre/Groudon upgrades, post-E4 event Pokémon, seasons, Contest/Secret Base/Frontier expansions, game speed-up, smarter trainer AI review, catch-rate audit, full Gen 1–9 obtainability and item ledgers.
| **Wally rival battles** | code-in | 10 Wally battles: Mauville (Ralts, shy start), then new fights after each badge from 3 to 8 at Verdanturf, Lavaridge, Fortree, Lilycove, Mossdeep and Sootopolis (outside each Pokémon Center, sight range 3), then Victory Road, Champion, and repeatable title defense. Teams grow toward the approved six; dialogue grows from shy to confident. Trainer slots: 5 new IDs + old `TRAINER_WALLY_VR_3` reused as `TRAINER_WALLY_SOOTOPOLIS`; VR rematch tiers retired. Victory Road team updated to the approved six with Mega Gardevoir |
| **Champion title defenses (escalating)** | build-passed | After the Hall of Fame, each repeat Elite Four run ends with a challenger in the Champion room, in order: (1) Wally, lv 70–75; (2) **Wallace**, the former Champion, lv 74–79 with Mega Swampert; (3) **Steven**, his Meteor Falls team, without consuming that optional fight; (4+) **Wally's final team**, lv 82–88, repeatable with its own lines. The challenger sprite switches to match (`OBJ_EVENT_GFX_VAR_1`). Counter `VAR_UNUSED_0x40FD` stops at 3. Trainer slot reused: old `TRAINER_WALLACE_REMATCH` (855) → `TRAINER_WALLY_CHAMPION_FINAL`; `TRAINER_WALLACE` (335) retuned |
| **Kyogre / Groudon grander** | code-in | Marine Cave / Terra Cave encounters now start with an "ancient power is awakening" build-up, are level 75 (was 70) and hold the Blue / Red Orb, so they undergo Primal Reversion in battle using the engine's existing feature. No global base-stat change. Catch rate left at the canon 3 (already very hard with Poké Balls only) |
| **Gym rematches with Megas** | code-in | Every leader rematch tier now has a Mega Pokémon (filled gaps for Roxanne, Brawly, Flannery, Norman, Tate & Liza, Juan). Tate & Liza tier 5 Mega Metagross swapped for Mega Gallade so they don't copy Steven's ace |
| **Postgame Jirachi** | code-in | After the first Elite Four win, Prof. Cozmo in Fallarbor tells the player about a star-shaped POKéMON past the underground lake in Meteor Falls (B1F 2R). Lv 70, canon catch rate. If knocked out or fled, it returns on the next visit. Other event Pokémon: earlier work opened Southern Island, Birth Island, Faraway Island and Navel Rock after the first Elite Four win |
| Engine test suite | ran 2026-10-16 | 5,398 passed. 19 failures were all tests that give the player special balls; the Poké Ball rule is now skipped in the test build only. Needs a re-run |
| **Z-Power Ring + Z-Crystals** | code-in | Owner decision: Z-Power Ring after badge 6, handed over by the first Gym Leader talked to after earning it. All 18 type Z-Crystals hidden in themed spots (see `docs/WALLY_MEGA_STONE_AND_Z_CRYSTAL_LEDGER.md`). Species-specific crystals not placed yet |
| **Mega Stones as exploration rewards** | code-in | Owner decision: stones for Hoenn-catchable families first. 75 Mega Stones hidden in themed caves, ruins, seafloor and route spots (ledger file), plus Latiasite/Latiosite on Southern Island. Strong ones (Tyranitarite, Salamencite, Garchompite, Metagrossite, Lucarionite, Galladite) are in late or postgame areas. Not yet placed: stones for mythical/legendary families not yet obtainable (Mewtwo, Diancie, Zygarde, Heatran, Darkrai, Zeraora, Magearna). Tiles were picked automatically for being walkable and far from entrances; reachability still needs in-game checking |
| **Wally late-game personality** | code-in, first pass | Mossdeep, Sootopolis, Victory Road, Champion and title-defense dialogue rewritten so Wally is confident, witty and dangerous; Champion intro explains Wallace stepped down after losing to him. Early fights stay shy. Still to do: entrances/cutscenes, interactions with Norman, family, May/Brendan, Steven and Wallace |
| **Wally team-up (double battle)** | build-passed | Mt. Pyre summit: Wally arrives as the player approaches the two Aqua grunts and joins a 2-vs-2 multi battle (`PARTNER_WALLY`: Gardevoir, Crawdaunt, Vibrava; player picks 3, same pattern as Steven's Space Center battle). Winning sets both grunts' trainer flags so they don't re-fight; backing out lets you fight them normally. `VAR_WALLY_PYRE_TEAMUP`, `FLAG_HIDE_MT_PYRE_SUMMIT_WALLY` |
| **Norman reconciliation** | code-in | After the Petalburg Gym win, Norman talks about Johto money troubles, coming to Hoenn to lead a Gym and provide, missing the player's childhood, apologizes, and commits to being home on Sundays. Gym flow, badge, TM, HM and Steven scene unchanged |
| **Moving-truck opening** | code-in | The opening no longer plays the truck driving/braking: it fades in on a parked truck and the door opens. Mom explains the player rode up front in the cab from the port because the family couldn't afford another ticket after the ferry from Johto, and only checked the boxes in back after parking |
| **Team Magma with a real case** | code-in, first pass | Maxie at Mt. Chimney now argues from housing costs, crowded cities, ash-ruined farms and young people leaving Hoenn; his retreat, hideout exit and Space Center reflection show conviction turning into overreach ("the problem is real, my answer was not"). Grunts get sincere reasons (farm family, apartment waitlist, flood victim) and some doubt (surveyor, shaking mountain). Aqua's ecological concern lines kept. Still to do: Courtney, other Magma scenes, Aqua side depth |
| **Game speed-up** | code-in | Options → TEXT SPEED now has a 4th setting, INSTANT (engine's built-in instant text), shown as `< FAST >`-style picker. Together with BATTLE SCENE OFF and the faster battle settings earlier work enabled, this is the in-ROM speed-up. Music is never affected. True fast-forward stays an emulator feature; the GBA can't safely run the whole game faster without speeding up music too |
| **Smarter, fair trainer AI** | code-in | Scaled by rank using engine AI flags: route trainers `Check Bad Move` → `Basic Trainer` (610); gym trainers and Magma/Aqua admins → `+ Smart Switching / HP Aware` (55); Leaders, Elite Four, Champions, rivals and team bosses that weren't already hand-tuned → `+ Smart Switching / Smart Mon Choices / HP Aware / PP Stall Prevention` (50). Nobody gets `Omniscient` (it reads the player's hidden moves/items). Physical/special split confirmed on (`B_PHYSICAL_SPECIAL_SPLIT GEN_LATEST`) |
| **Primal Kyogre/Groudon in the story + Mega Rayquaza vs the player** | code-in | Story: the Orbs never controlled the titans; they unlocked their PRIMAL forms (Seafloor Cavern Red Orb scene, Archie's realization, Steven in Sootopolis, Maxie's reflection). Rayquaza Mega Evolves on its own using the power of falling stars to stop them (Steven describes it). Postgame: Marine/Terra Cave Kyogre/Groudon hold their Orbs and go Primal in battle; Sky Pillar Rayquaza (lv 75) is given Dragon Ascent and is the one wild Pokémon allowed to Mega Evolve against the player. Caught Rayquaza keeps Dragon Ascent so the player can Mega Evolve it too |
| **Catch-rate audit** | build-passed (static audit) | `tools/audit_wally_catch_rates.py` → `docs/WALLY_CATCH_RATE_LEDGER.md` (480 wild species: canon rate, rarest/best encounter %, per-Poké-Ball chance fresh vs 1 HP asleep, matching the in-game Gen 6+ formula). Decision: ordinary species keep canon rates (no blanket formula). Species placed in rare slots only for Pokédex completeness stay easy to catch, since that slot is a placement choice, not natural scarcity. Elusive species already have low canon rates (Absol 30, Bagon 45, Beldum 3). **Change:** every legendary/mythical is capped at catch rate 3 (`WallyJourney_AdjustCatchRate`), so Mew, Celebi, Shaymin, Phione etc. are as hard as Deoxys/Jirachi. At rate 3: about 0.4% per ball at full HP, about 2% at 1 HP asleep. Kyogre/Groudon stay at canon 3: going lower truncates to near-impossible, and with Poké Balls only, lv 75 and Primal Reversion they are already far harder than vanilla Emerald. Safari Zone and engine tests unaffected |
| **Kyogre/Groudon grander (and Rayquaza)** | build-passed | No global base-stat change (owner caution). Postgame Marine/Terra Cave battles: lv 75, Primal Reversion via held Orb, the ground shakes before the battle, and signature movesets (Kyogre: Origin Pulse, Ice Beam, Thunder, Calm Mind; Groudon: Precipice Blades, Fire Punch, Stone Edge, Bulk Up). Each starts with a +1 aura (Kyogre Sp. Atk/Sp. Def, Groudon Atk/Def) via `settotemboost`. Full battle AI for Kyogre, Groudon and Mega Rayquaza (`FLAG_WALLY_SMART_WILD_AI` = engine `WE_SMART_WILD_AI_FLAG`, cleared after each battle). Retry: knocking one out no longer loses it forever; it retreats and is back on the next visit (the abnormal weather stays, so the cave stays open). Catch rate canon 3 (see catch-rate row) |
| **Gen 1–9 Pokédex obtainable on one save** | static-audited | New `tools/audit_wally_obtainability.py` counts wild slots on reachable Emerald maps (Kanto maps excluded), rare visitors, gifts, evolution and breeding. Before: 178 of 891 Pokédex numbers had no obtainable form (earlier counts included unreachable Kanto maps). After: **0 missing**. 92 slots changed (`docs/WALLY_GEN1_9_PLACEMENT_LEDGER.md`), each taken from a species that also lives elsewhere; Hoenn natives that had vanished (Surskit, Zangoose, Lunatone, Roselia, Meditite) returned to canonical spots. 136 alternate forms (regional variants, Pikachu caps, flower colors, Rotom appliances etc.) are not yet all obtainable |
| **Alternate forms obtainable** | static-audited, build-passed | `tools/audit_wally_obtainability.py` now reports **1044 of 1044 species/forms obtainable (0 missing)**, up from 136 missing. Sources: 55 new rare-visitor rows for regional, color, pattern and size forms; seasonal Deerling/Sawsbuck by real-world month; Rotom Catalog and nectars sold in Lilycove; a postgame Fan Club collector for event-style forms. In-battle forms are excluded as reachable from their base form. Details in `docs/WALLY_RARE_VISITORS.md`. Encounter validator and wild-level check still pass |
| **Sub-1% encounters** | code-in | Real mechanic: "rare visitors" with exact per-encounter odds on top of the normal table (`src/data/wally_rare_visitors.h`, ledger `docs/WALLY_RARE_VISITORS.md`), e.g. Comfey, Milcery, Porygon and Galarian Zigzagoon at 0.5%. Odds still need an emulator sample |
| **No wild Pokémon below its evolution level** | static-audited | `tools/check_wally_emerald_wild_levels.py`: 0 underleveled slots on Hoenn maps (15 fixed by swapping to the pre-evolution, owner rule). Validator and preservation checks updated to accept family members where the evolved form moved to its pre-evolution |
| **No Linking Cord** | code-in | The last 8 Linking Cord evolutions (Gigalith, Conkeldurr, Alolan Golem, Trevenant, all Gourgeist sizes) now evolve at Lv 38, Emerald Legacy style. Held-item trade evolutions already had use-from-Bag item alternatives |
| **Every evolution item obtainable** | static-audited | 44 evolution items checked against marts, gifts, item balls, hidden items, wild held items and Pickup. 21 had no source; all 21 (stones, apples, pots, teacups, armors, Sachet, Whipped Dream, Galarica items, Metal Alloy, Peat Block, Black Augurite) are now renewable at the Lilycove Department Store 2F, and 12 also have themed hidden copies (`docs/WALLY_EVOLUTION_ITEM_LEDGER.md`). Kubfu's scrolls skipped (legendary family) |
| **Day/night + four seasons** | code-in | Day/night: engine DNS (already on) tints outdoor maps through dawn, morning, day, evening and night with smooth blends. Seasons (new, from the real-time clock month): spring blossom-pink, summer classic, autumn amber, winter cool pale daylight tint. Seasonal weather on clear/cloudy outdoor maps, stable per day: spring showers, summer thunderstorms, grey autumn days, winter snow only on high ground (Mt. Pyre, Routes 114–115) and cold rain elsewhere. Never touches story weather or gates progress. Limitation: no seasonal tilesets (no repainted autumn trees or snow-covered ground art); the change comes from lighting and weather |
| **Mature story pass (continuity bible §3)** | code-in, first pass | Birch's trust and research stakes; Devon's jobs vs. costs and Steven's tension with his father; Archie's credible habitat case; Mt. Pyre's "soothe vs. command" mistranslation and Rayquaza foreshadowing; Magma's meteorite model with scientists' nonlinear-eruption warnings; submarine inside job (missing shipyard hand from the Sea Trust front) with Stern, police and Steven investigating; rival's research identity across Route 119/Lilycove; **postgame final rival battle** at Birch's lab (6 teams, by rival and starter, lv 67–72 with Mega starter) and closure; aftermath lines (Maxie/Archie making amends, Sootopolis repairs, Lilycove mixed feelings, Petalburg reacting to the Norman match). Second pass added: Petalburg Woods grunt (Devon runoff), Rusturf quarry protest, Cozmo tricked by the "Hoenn Land Initiative" front, Wally outside the Sootopolis Pokémon Center getting residents to shelter during the crisis, and Wally's Champion entrance (back turned, then turns) |
| **Story pass 3: remaining beats as dialogue (owner direction 2026-10-17)** | build-passed | No new screens; existing NPC lines rewritten, small flag checks only. §14 Norman keeps the Sunday promise (Petalburg Gym post-badge, postgame and rematch lines; home visit with S.S. Ticket; Mom). §11 Wally: Gym Leaders mention him (Wattson, Flannery: lost twice then won, Winona, Tate & Liza, Juan); his parents and Verdanturf relatives react, switching to Champion-pride lines once the broadcast is watched (`VAR_WALLY_BROADCAST_STATE` ≥ 3; old "he can't go to Ever Grande" line removed). §10 League rules via Gym Guides (BADGES recorded and licensed, yearly Gym review, HM field licence, 8-BADGE gate, Champion must accept anyone who clears the Elite Four) and Juan. §2 authorities' limits (Lilycove sailor and resident: no proof, Sea Trust permit; Space Center: a posted threat isn't a crime) and grunt dissent/sincere motives (Aqua Hideout ×3, Magma Hideout ×4, Lilycove grunt). §8 May/Brendan PokéNav calls: helping Stern map currents, relief work in Pacifidlog during the storm, reacting to Wally's title, research identity and invitation to the lab. §9/§13 aftermath after the 8th Gym: Pacifidlog, Fortree, Mauville, Slateport, Dewford. §12 Steven's postgame letter and the Lilycove ferry explain the survey islands (Birth Island meteorite etc.); Space Center foreshadows it |
| **Story pass 4: cohesion fixes** | build-passed | **Victory Road:** the entrance battle still had vanilla shy-Wally lines ("I'm not going to lose anymore"); it now has the Champion "last test" lines, and the postgame exit Wally speaks as the ex-Champion training to win the title back. **Hall of Fame:** the escort is now Wally (sprite and lines), not Wallace. **Juan:** Gym intro and PokéNav call acknowledge Wallace losing the title to Wally (teacher → student chain). **Sootopolis Pokémon Center:** line works before and after the broadcast. **Cave of Origin / Sky Pillar:** Wallace introduces himself as Champion, ties the Rayquaza search to the Mt. Pyre keepers, and leaves because Wally is holding the shelters alone. **Poké Ball-only lore:** Devon staff explain Hoenn's conservation law licenses only the standard Poké Ball (Repeat/Timer rejected). **Mr. Stone:** explains why a young trainer carries the letter (Aqua is watching Devon couriers). Fixed vanilla "your your" typo in Birch's Champion-room line |
| **Victory Road test + mature E4 lines** | build-passed | Owner design: Champion Wally meets you at the Victory Road entrance to test your readiness and says outright that he's holding back. His `TRAINER_WALLY_VR_1` team was the vanilla Vibrava/Delcatty/Roselia/Magneton set; it's now four of his real team at lv 50–53 (Mawile, Crawdaunt, Flygon, Gardevoir), no Mega, no Full Restores, class Champion. After the loss: "You're ready… Make it all the way to the top. I want a real fight. I'll be waiting." Elite Four post-battle speeches rewritten in a more mature tone, each acknowledging Wally's run through the League (Sidney, Phoebe, Glacia, Drake) |
| **Mature pass 2: teams + Wally timeline** | build-passed | 15 Magma/Aqua grunt and admin post-battle lines rewritten (Mt. Chimney, Weather Institute, Seafloor Cavern, Mt. Pyre, Space Center) with real motives (farmland, the sea before the factories) and growing doubt about Maxie and Archie. A few lighter grunt jokes kept for charm. **Timeline fix (superseded by the next row):** the Sootopolis Wally battle no longer happens after badge 8. Mossdeep, Fortree and Lilycove Wally lines sharpened to fit the confident arc |
| **Dialogue pass 5: living world** | build-passed | 66 NPC lines rewritten across every town and many houses, Marts and Pokémon Centers. People talk about Devon jobs vs. pollution, Magma's land and housing pitch, Aqua's sea, Fallarbor's ash, Fortree's lack of room, Lavaridge's springs, the Poké Ball law, Norman's drive, Wally's rise, Steven, and the Sky Pillar and Cave of Origin legends. Timeline-sensitive lines are worded to work before and after events. **World-reactive NPCs:** 26 NPCs now switch lines as the story moves on (`react.py` pattern: `goto_if_set` / `goto_if_ge`, latest event first). Triggers include each Gym win (Rustboro, Dewford, Mauville, Lavaridge, Petalburg, Fortree, Mossdeep), Devon Goods returned, Aqua at Slateport harbor, Magma stopped at Mt. Chimney, the submarine theft, the Space Center defense, the crisis, the recovery, Wally's broadcast and the player's Hall of Fame. Also fixed a leftover vanilla line in the Rustboro Pokémon Center that said the Cutter gave out HM Cut (Gym Leaders only now) |
| **Dialogue audit (2026-10-17)** | build-passed | Every new or rewritten text (1,169 labels) checked by `tools/lint_wally_dialogue.py` against vanilla expansion: 0 problems after fixes. Fixed in the ChatGPT batches H–W: build break from doubled backslashes (Petalburg, Mauville, Rustboro, Verdanturf), 38 texts with a third line drawn off the message box, 3 texts with blank first lines. Story fixes: Sootopolis Wally now says he cleared the Elite Four and the title match is tonight (matched Wallace, Juan and the Gym Guide); Victory Road loss line no longer contradicts his win line; Mauville "I lost again" (first battle) fixed; Norman and Wally's family/neighbours no longer call Wally Champion after the player takes the title (new postgame lines for Wally's parents, uncle, aunt, Petalburg neighbour); Maxie's vanilla "slag heap" line rewritten to his housing motive; vanilla "SOOTOPOLIS SPACE CENTER" typo fixed; Norman's Balance Badge line matches no-teach field moves; Winona, Mt. Pyre and Fortree-defeat Wally lines match the arrogance arc. Known leftovers: ChatGPT's two outdoor Wally's-mom lines in Petalburg are unreachable (she is hidden after the Petalburg Gym); postgame Victory Road Wally team is lv 52–55 |
| **Town lore pass (2026-10-17)** | build-passed | 97 townspeople rewritten, text only (no events, flags or NPCs added), approved by the owner via the Town Lore Dialogue Review doc. Topics: Magma/Aqua origins (Land Initiative / Sea Trust), housing crisis, Devon and the water, Steven's childhood, Mr. Stone, Wallace, Juan, Gym Leaders, Elite Four backstories (Drake and the S.S. Cactus storm, Sidney, Phoebe, Glacia), legends (Kyogre, Groudon, Rayquaza, Deoxys, Latias/Latios, the Orb mistranslation at Mt. Pyre), Safari Zone as a reserve. Norman's first visit: slept at the Gym, lucky to get the Littleroot house. ChatGPT fixes: May's Route 119 mid-sentence box break, Archie's Sootopolis line, 12 untabbed `.string` lines. All 1,348 changed texts pass `tools/lint_wally_dialogue.py` |
| **Trainer dialogue pass (2026-10-18)** | build-passed | Text only. Every Gym trainer and Leader now tells part of their Leader's story (Roxanne's school, Brawly's island, Wattson's New Mauville regret, Flannery's four months, Norman's rooms and the photo on his desk, Winona's nest room, Tate & Liza's parents, Juan as Wallace's teacher). Route trainers rewritten region by region with about a third carrying lore: Petalburg housing and Devon runoff, Rustboro school and quarry, Mauville crowding, Fallarbor ash years, Lilycove land, the dying reef and Pacifidlog storms, failed League hopefuls and the Elite Four on Victory Road. Magma/Aqua grunts start sincere (Land Initiative / Sea Trust) and show growing doubt. Two-Pokémon refusals, the dive/tide/Waterfall/Sky Pillar hints and the submarine clue keep their meaning. May and Brendan's defeat lines follow their arc: show-off with a head start, more into Birch's research than battling, honest at Lilycove that the player passed them; Route 119 ties Birch's overwork to Norman's |
| **Evolutions, hidden training items, Hyper Training, move colors, National Dex (2026-10-23)** | build-passed | Owner request. Every catchable Pokémon can now evolve: Kingambit (wild Bisharp hold a Leader's Crest 50%; level up holding one, or beat 3 Crest-holding Bisharp), Gholdengo lv 40, Galarian Yamask→Runerigus lv 34, Stantler→Wyrdeer lv 35, Ursaring + Peat Block→Ursaluna anywhere. Kingambit removed from the wild (Bisharp takes its Seafloor Cavern slot). Reaper Cloth and Protector added to Lilycove Dept. Store 2F. 21 nature mints, 8 Ability Capsules, 2 Bottle Caps and 1 Gold Bottle Cap hidden across Hoenn, all before the League; Frontier shop still sells mints and caps. Hyper Training NPC in Lilycove Pokémon Center (level 50+; Bottle Cap = one stat, Gold = all). Move names colored by effectiveness against Pokémon already seen (green super, blue resisted, red no effect; expansion B_SHOW_EFFECTIVENESS logic). National Dex from the moment you get the Pokédex; old saves upgrade on next map change; Birch's postgame scene reworded |
| **Archie & Maxie: Emerald Legacy teams** | build-passed | `TRAINER_ARCHIE` (Seafloor Cavern), `TRAINER_MAXIE_MT_CHIMNEY`, `TRAINER_MAXIE_MAGMA_HIDEOUT` and `TRAINER_MAXIE_MOSSDEEP` now use the exact species, levels, held items, movesets and IV tiers from Pokémon Emerald Legacy (cRz-Shadows/Pokemon_Emerald_Legacy `src/data/trainer_parties.h`, commit 6465639; Gen 3 IV byte converted to 0–31; Faint Attack → Feint Attack). Legacy's extra Archie (Mt. Pyre) and postgame Archie/Maxie (Marine/Terra Cave) battles have no trainer slot here (864/864 used); not added |
| **Wally beats you in Sootopolis (owner design)** | build-passed | Unskippable. The **first time** the player steps in front of the 8th Gym door, Wally calls out, walks up and battles: "WALLACE just left for EVER GRANDE. Our title match is tonight… No MEGA EVOLUTION, either. I'm saving that for WALLACE." He is far stronger than the player is expected to be: six Pokémon lv 60–63, 3 Full Restores, the strongest fair AI, no Mega. Winning is possible but very hard. Losing doesn't white out (`FLAG_WALLY_NO_WHITEOUT` = engine `B_FLAG_NO_WHITEOUT`) and the party is healed. Two reactions ("That's the first time I've ever beaten you…" / "Huh. Still you…"). The player then enters and beats Juan. On leaving the Gym with the badge, Steven stops them (`VAR_WALLY_RIVAL_PENDING` 8 → SootopolisCity ON_FRAME) and takes them to Juan's house for the live broadcast; Wally wins without Mega Evolution. Juan's intro, post-battle and Gym Guide lines updated for this order (`FLAG_WALLY_SOOTOPOLIS_DOOR_DONE`) |
| **Mandatory, organic Wally rival battles** | build-passed | All of Wally's battles are now unskippable, and none comes straight after a Gym. After badge 3: entering **Route 111** (desert wind). After badge 4: entering **Route 112** (mountain trail). After badge 5: entering **Route 118** (he's just been home to Petalburg). After badge 6: arriving in **Lilycove**. After badge 7: anywhere in **Mossdeep** except the Gym exit, usually stepping out of the Pokémon Center. He appears two tiles ahead of the player and walks up (`WallyJourney_EventScript_WallyWalksUp`). Losing no longer whites out (see the 2026-10-23 Wally row). The old optional Wally objects outside Pokémon Centers are gone. No Wally team before the Champion holds a Mega Stone |
| **Game speed / battle speed options** | build-passed | Options menu: **GAME SPEED** 1x/2x/4x (overworld walking, animations, camera; hold R for normal speed) and **BATTLE SPEED** 1x/2x/3x/4x. Music keeps normal speed because it's mixed once per hardware frame in the VBlank interrupt; only extra logic/animation passes run inside each frame. Overworld method follows HashtagMarky's *Overworld Speedup* tutorial (Team Aqua's Asset Repo wiki, written for pokeemerald, portable to expansion); battle applies the same idea to the battle callbacks with button presses counted once, so menus never double-select. Off in link/recorded battles and engine tests. Stored in `VAR_WALLY_GAME_SPEED`. **Fix 2026-10-17 (owner report: game froze using a Potion from the Bag with speed-up on):** added the safety rules Pokémon Emerald Rogue (Pokabbie) uses. Battles run at 1x while the player is choosing an action (Fight/Bag/Pokémon menus) and during any screen fade. The overworld runs at 1x during cutscenes/scripts, while field controls are locked, and during fades. Still needs an emulator re-test |
| **Reapply Repel (BW2-style)** | build-passed | Engine feature already on (`I_REPEL_LURE_MENU`). When a Repel wears off and you still have some, the game offers to use another; with more than one kind it lists Repel / Super Repel / Max Repel to pick from. Now also remembers your last pick for the cursor (`VAR_LAST_REPEL_LURE_USED` = `VAR_WALLY_LAST_REPEL`). Lures work the same way |
| **Contest / Secret Base / Frontier expansions** | code-in, first pass | Contests: every repeat win now pays a rank-based random prize (Normal: Poké Balls/potions; Master: PP Max, Rare Candy, Ability Capsule, Bottle Cap, Star Piece) instead of only Master rank. Secret Bases: after the Hall of Fame, Lilycove 5F sells the full "Champion's collection" of 29 dolls, including former Frontier/event-only ones and the Regi and Seedot dolls. Battle Frontier: Megas allowed for Frontier opponents, plus a new "Gimmick Collector" in the Exchange Service Corner who trades a random Mega Stone or Z-Crystal you don't own for 48 BP. Not done: new Contest categories, Secret Base visitors, new Frontier facilities |
| **Side content pass 2 (exploration + Frontier)** | build-passed | **Pokédex research rewards:** once you have the Pokédex, Birch's aide pays out on caught counts (25 Exp. Candy M ×3, 50 Ability Capsule, 100 Bottle Cap ×2, 200 Ability Patch, 300 Exp. Charm, 400 Oval Charm, 600 Gold Bottle Cap, 850 **Shiny Charm**), so catching is rewarded. Catching Charm deliberately left out per the hard-capture rule. **Battle Frontier:** new Training Goods clerk in the Exchange Service Corner sells all 21 Mints, the Ability Capsule and the Bottle Cap for money, alongside the Gimmick Collector. Contests and Secret Bases stay at pass 1 (rank prizes, Champion doll collection); no new facilities or Contest categories |

## Wally's late-game personality — definitive owner direction (2026-10-16)

- **Wally must grow into someone unmistakably confident, charismatic, stylish, formidable, and genuinely cool.** He can remain kind, empathetic, and respectful, but **do not** portray late-game/Champion Wally as perpetually timid, hesitant, fragile, apologetic, or merely a sweet underdog. He should feel like an accomplished rival and imposing Champion who *knows* he is exceptionally good.
- Show the transformation gradually through decisive actions, sharper and more self-assured dialogue, compelling entrances, visible leadership in crises, increasingly commanding battle presence, strategic team decisions, and a striking Champion reveal. His confidence is earned, not sudden or unsupported.
- Avoid turning him into a cruel bully, arrogant caricature, or an imitation of another rival. He can be relaxed, witty, competitive, composed under pressure, and occasionally playful while still caring about people and Pokémon.
- Preserve the beginning of his arc as shy and uncertain, and ensure interactions with the player, Norman, family, May/Brendan, Steven, and Wallace reflect his growth. The final Champion confrontation should make the player think **'Wally is cool as hell and genuinely dangerous to battle.'**
- This explicit personality target overrides any previous narrative suggestion that treats kindness or perpetual modesty as more important than visible confidence and coolness.
- **Status:** Confirmed creative requirement; specific dialogue, sprites, cutscenes, trainer scripting and implementation are not yet verified.

## Mature Team Magma ideology and Norman's family history — confirmed owner narrative requirements (2026-10-16)

- **Team Magma must make a compelling, grounded case.** Its proposals to increase habitable and workable land should arise from recognizable problems (crowded/expensive settlements, housing, farming, transportation, livelihoods, safe development, access to opportunities). The player should occasionally think **“they might have a point”** before seeing how Maxie's overconfidence and disregard for ecological consequences become dangerous. Give credible members sincere motives and dissent; do not portray everyone as stupid or cartoonishly evil. Maintain Emerald's balance by letting Team Aqua articulate genuine ecological concerns too, without making Magma secretly correct or endorsing catastrophic methods.
- **Family previously lived in Johto and struggled financially.** (Owner correction 2026-10-17: Johto, not Kanto.) Norman pursued Hoenn Gym leadership and better earning opportunities because he wanted to become a stronger trainer and provide a better life for his spouse and child. His ambition and financial obligations consumed his time, unintentionally leaving him emotionally absent as a father. He genuinely cares about the player, but good intentions do not erase the consequences of not being there.
- **Petalburg Gym victory must contain a sincere Norman conversation.** After losing to the player, Norman acknowledges that he came to Hoenn to become strong and earn enough to support the family, confesses that he let that goal make him too busy to be the father the player needed, and regrets lost time. Show affection, accountability, and a credible commitment to being present rather than making the player's victory instantly solve the relationship. Keep the original Gym, badge, progression and post-Norman Steven/Wally house scene intact.
- **Explain the Littleroot moving truck.** The family could not easily afford every aspect of relocating from Johto. The original opening scene has the player travel in a moving van/truck; write a coherent in-world explanation for the unusual arrival and address that transporting a child unsecured among cargo is hazardous and not treated as ordinary or sensible. The owner's example is that the family couldn't afford another train/transport ticket. Adapt that *financial premise* while avoiding an unconvincing assertion that it would make riding unsecured in the cargo compartment safe or legal. Possible solution to evaluate: the player travels in a properly seated cab on a final short, supervised stretch of the move; they hop into the cargo compartment only after the truck has parked while helping with boxes, preserving the recognizable opening shot. Another narrative alternative needs equally careful continuity.
- **Character continuity:** Norman and his spouse should sound like loving but stressed adults making imperfect decisions; don't vilify either or portray lack of money as moral failure. Link Wally's drive for independence and Team Magma's arguments about opportunity to the central story themes of ambition, family, security, and its unintended costs.
- **Status:** Confirmed narrative requirements / possible staging options, not implemented game dialogue or cutscenes. Script the exact opening geography, travel timeline, family finances, and Gym conversation consistently with Emerald's existing plot and its technical constraints.

## Mature Hoenn narrative reconstruction — OWNER APPROVED (2026-10-16)

**Scope and fidelity:** The owner explicitly approved every story improvement in the October 16 discussion. This is a **cohesive expansion and repair of Pokémon Emerald**, not a grimdark reboot. Preserve recognizable routes, Gym progression, Emerald's dual Magma/Aqua crisis, the iconic Rayquaza resolution, Norman as the player's father, Juan in Sootopolis, Wallace's prior Champion status, and Wally ultimately becoming a charismatic, formidable Champion. Keep charm, hope, humor and exploration. Rewrite only where it strengthens logic, character, pacing or consequences. All points below are approved **design requirements**, not claims of implementation.

### 1. Professor Birch, the starter, and the research journey
- Retain Birch's urgent encounter with a wild Pokémon and the iconic starter selection. Add credible motivation for why Birch entrusts the player with a rare partner and Pokédex: Norman's known reputation and connection to Birch, the player's demonstrated judgment, and responsible follow-up support.
- Give the Pokédex assignment meaningful research stakes. Birch studies unusual habitat changes, migration and weather patterns; player observations gradually connect to Magma/Aqua activity and the legendary imbalance.
- Do not make Birch implausibly reckless or omniscient. The player earns further responsibility through demonstrated accomplishments.

### 2. The authorities, Team Magma and Team Aqua
- Establish both groups' legitimate public fronts or activities: habitat conservation, development advocacy, restoration work, community aid or research. Give sincere ordinary members credible motivations; distinguish rank-and-file beliefs from escalating leadership decisions.
- Explain why organized authorities and adult trainers do not immediately dismantle the groups: incomplete evidence, deceptive fronts, limited jurisdiction, strategically timed distractions, and concurrent public-safety duties. Do not portray law enforcement and Champions as inexplicably idle.
- Team Magma's argument about housing, farming, economic mobility and useful land must be **genuinely persuasive**. Link those concerns to Norman's family history and actual Hoenn residents. Team Aqua's environmental concerns must also be serious and credible. Neither group's catastrophic methods are justified by those concerns.
- Show ideological disagreement and dissent inside the organizations as harmful actions escalate.

### 3. Devon Corporation's credible complexity
- Devon provides genuine jobs, equipment, research and regional prosperity but can still face credible criticism for industrial expansion, energy use, ecological impacts and economic power.
- Do not turn Devon into a secretly evil corporation. Show understandable tradeoffs, public accountability and differing views among affected NPCs.
- Tie Devon's technology and business relationships naturally to Team Aqua/Magma's debates and to Steven's personal conflict.

### 4. Mt. Chimney meteorite plan
- Give Magma a credible in-world geological hypothesis for using the meteorite and volcano rather than a vague, absurd plot device.
- Place warnings from scientists/researchers that their model ignores nonlinear and unpredictable volcanic consequences. Maxie's failure is hubris, selective evidence and willingness to gamble with others' safety, not lack of intelligence.
- Preserve the meteorite conflict, Mt. Chimney/Jagged Pass geography, and progression flags; ensure prior clues foreshadow the attempted scheme.

### 5. Legendary myth, orbs and Sky Pillar
- Lay out consistent ancient history linking Groudon, Kyogre, Rayquaza, the orbs, Sootopolis, Mt. Pyre, Seafloor Cavern and Sky Pillar.
- Ancient records should be incomplete, contested or mistranslated in plausible ways, explaining why Maxie and Archie mistakenly believe artifacts can control forces they cannot.
- Foreshadow Rayquaza without undermining its dramatic appearance. Keep the Emerald resolution but establish why awakening Rayquaza is the informed best option rather than an effortless last-minute deus ex machina.
- Respect the owner's requirement that Kyogre/Groudon encounters feel enormous, more threatening and harder to catch; no ball-based difficulty compensation.

### 6. Slateport/Lilycove submarine theft and response
- Rework the submarine theft as a credible operation involving advance planning, distraction, compromised information/access, or an insider, with believable security and timing.
- Captain Stern, Devon personnel, local authorities, and Steven should actively investigate and respond afterward. Show consequences and efforts to recover the submarine.
- Retain Emerald's plot order, named locations, and path to Seafloor Cavern; avoid creating a transport, badge or event-flag softlock.

### 7. Steven's values and family tension
- Develop Steven as Devon president's son who appreciates the company's contribution but can challenge it on environmental responsibility and ethical decisions.
- Steven should independently examine Team Magma/Aqua claims, ancient artifacts and the emerging crisis rather than showing up only to dispense key items.
- Give him concrete jobs during the crisis, credible relationships with Wallace and the League, and meaningful dialogue connected to his father's business.
- Preserve the confirmed **post-Norman Steven scene in Wally's house** gifting the Mega Bracelet and starter-specific Mega Stone with a personal speech about the player's growth and Steven's travels.

### 8. May/Brendan's sustained arc and closure
- Extend May/Brendan's growth beyond the original Lilycove rival stopping point. Add meaningful interactions through the escalating crisis, including research, relief or logistics work.
- Give their motivations dimension: they might start as an experienced, confident trainer and gradually discover a long-term identity combining research and battling.
- Provide a satisfying late-game rival confrontation and a meaningful resolution. Keep them distinct from Wally; they should not steal his Champion arc.

### 9. Magma/Aqua accountability and redemption
- Do not resolve the teams' moral failures with a single apology or instant universal forgiveness.
- After the crisis, show concrete ecological repair, aid deliveries, research cooperation and personal accountability. Some former members renounce the groups, others remain conflicted, and some residents remain angry.
- Maxie and Archie must face the specific damage caused by their overconfidence, while remaining capable of growth. Preserve hopeful tone without erasing consequences.

### 10. Establish coherent Pokémon League rules
- Define the Hoenn League's role in accrediting Gym Leaders, maintaining badge eligibility, authorizing Elite Four attempts, recognizing Champions and administering title defenses.
- Present rules naturally through conversations, signage, broadcasts and event scripts; avoid long bureaucratic exposition.
- Establish why Wallace is Champion earlier in the game and **how Wally legitimately defeats him for the title** before the player's final Champion match. Wallace becomes the former Champion; Juan's Gym role stays coherent.
- Define when Wally defeats Wallace, who knows about it, how much the player hears, and how the reveal avoids an implausible or spoiled surprise.
- Honor first Elite Four victory's postgame event-item eligibility while avoiding interruptions before Wally and the Hall of Fame. Confirm title-defense state after the player wins.

### 11. Make Wally's ascent visibly earned and extremely cool
- Wally begins genuinely shy and uncertain, then becomes **confident, cool, charismatic, composed, witty and fiercely capable** without losing kindness.
- Show his training, setbacks, choices, independently gained experience, strategic team building, reputation among Gym Leaders, and material contribution during the crisis. Place recurring appearances and PokéNav contact according to a timeline; the 12+ rival-battle idea is a planning target, not a mandatory exact count.
- Wally should demonstrate leadership and protect people/Pokémon in real scenes, not merely be praised by others.
- Build toward the witnessed or credibly documented Wallace challenge. Give Champion Wally a striking entrance, distinct dialogue and battle presentation, and a rigorously balanced, exceptionally synergistic **six-Hoenn-species team that doesn't simply copy other characters' signature aces**.
- He must feel like an imposing, stylish Champion and a genuine rival rather than a perpetually apologetic underdog.

### 12. Tie postgame mythical events and other content to the crisis
- After the first Elite Four clear, Steven, Birch and other researchers uncover ancient artifacts, restored access, recovered records and investigations explaining new opportunities across Hoenn.
- Provide event item/quest access for all applicable event-exclusive species, including Deoxys, Jirachi, etc., with themed locations and unusually hard captures; no external distributions required and only regular Poké Balls remain available. Do not weaken capture rates just because of that ball restriction.
- Keep the event unlock requirements clear and fair; do not require a second Champion defense simply to gain access.
- Frame Champion defenses, Battle Frontier, Mega Stone exploration, Secret Base activities and contests as a world recovering and growing rather than an unrelated checklist. Do not gate routine side content unnecessarily.

### 13. Persistent NPC reactions and real aftermath
- Update relevant dialogue and schedules as badges are earned, Devon incidents become public, Magma/Aqua activities escalate, the legendary disaster unfolds, and recovery progresses.
- People in Petalburg react to the Norman father/child Gym milestone; Slateport and coastal communities acknowledge interruptions; Sootopolis residents discuss specific events and repairs; people Wally helped recognize his growth.
- Stage visible consequences appropriately: temporarily disrupted work, evacuations, assistance, repairs, habitat cleanup and gradual recovery. Avoid false resets where everyone forgets the catastrophe.
- Keep event flags, rematches, save/load behavior and story skips coherent. Do not create calendar-dependent story locks from the requested day/night and seasonal systems.

### 14. Cross-cutting maturity, family continuity and pacing
- **Owner correction 2026-10-17:** the family came from **Johto** (as in original Emerald), not Kanto. The earlier "Kanto-to-Hoenn" note was wrong. Audit all dialogue so no line gives the family a Kanto origin.
- Norman's ambition, financial pressure, absence, post-Gym remorse and subsequent actions must be emotionally credible. The Littleroot moving-truck scene should retain recognizable imagery while resolving the safety/logistics oddity: show the player's safe travel, not an unattended long-distance ride among cargo.
- Let conflicts have understandable stakes and competing perspectives. The central thematic thread is **ambition, responsibility and the unintended costs of good intentions**: Norman, Maxie, Archie, Steven, the player and Wally reflect it in distinct ways.
- Use subtext rather than excessive monologues; preserve sympathetic but flawed adults, humor, warmth, Pokémon companionship and hopeful resolution.
- Prepare a **story continuity bible** with a chronological beat sheet, per-character knowledge/motivation tables, map and dialogue changes, lore rules, badge/item/quest gates, and a contradiction/softlock checklist before bulk script rewrites.

### Owner direction 2026-10-17: dialogue-first story delivery
- The remaining story beats (authorities' limits, team dissent, rival crisis work, aftermath, League rules, Wally's reputation and relationships, postgame research framing, NPC reactions, Norman being present) do **not** need new screens, maps or cutscenes. Deliver them by rewriting existing NPC dialogue where it fits, with only small flag checks where a line must change after a story event.

### Owner direction 2026-10-17: more mature and cool
- The game's tone should keep getting more mature and cool: grounded stakes, sharper dialogue, less childish phrasing. Wally in particular should read as composed, confident and dangerous. Apply this to every new or rewritten line.
- **Victory Road (owner design):** Wally, already Champion, meets the player at the entrance to test whether they're ready for the League. He says he is holding back (four Pokémon, no Mega Evolution, lv 50–53). After losing, he says they're ready and that he wants them to make it all the way to him for a real fight.

### Owner direction 2026-10-17: Wally battles, Mega reveal, HMs, broadcast timing
- **HMs come only from Gym Leaders.** No other character hands out an HM anywhere. Emerald has exactly 8 HMs for 8 Gyms, so there is no spare for Wally. (Verified: no `giveitem ITEM_HM_*` outside the Gym helper.)
- **Wally's Mega Evolution is first seen in the Champion battle.** No Mega in any earlier Wally battle. At Victory Road he calls Mega Evolution his trump card and says he won't use it, while the player can. The TV broadcast notes he beat Wallace without using it.
- **Every Wally rival battle is mandatory**, and none happens right after a Gym fight. Placements vary so they feel organic.
- **Sootopolis order:** Wally battles the player the first time they try to enter the 8th Gym (far stronger, almost unwinnable, two reactions). The Juan's-house TV broadcast happens after the player leaves the Gym with the 8th badge.

### Owner direction 2026-10-17: lots more dialogue, world-reactive NPCs, legacy villain teams
- Wants **tons of new, interesting dialogue** that makes the story and characters more cohesive and interesting, more mature and cool, referencing events, places and people's ideals.
- NPC dialogue should **change with world events**: Gym Leaders losing, Magma/Aqua incidents, the crisis, Wally's title and the player becoming Champion.
- **Archie and Maxie use their Pokémon Emerald Legacy teams and movesets.**

### Acceptance criteria / implementation tracking
- Every new/rewritten scene should record original scene replaced, location, trigger, mandatory flags, characters present, dialogue intent, progression consequence and relevant save/reload tests.
- Audit the complete original Emerald event order against planned changes, including Birch's starter event; Petalburg Gym and Steven's Wally-house scene; Devon goods; Mt. Chimney; Mt. Pyre; Slateport submarine; Seafloor Cavern; Sootopolis; Sky Pillar; Victory Road; Wallace-to-Wally succession; Elite Four; Hall of Fame and event unlocks.
- Validate plot continuity for different player gender/rival identity and optional scene order, ensure no duplicate items or stranded quests, and build/test the narrative in the Windows game.
- **Status:** All above is **owner-approved for the wishlist**. Detailed script changes, exact dialogue, cutscenes, trainer teams, event flags and emulator certification are **not yet completed**.

## Wally Champion victory broadcast after sixth Gym — owner-proposed narrative direction (2026-10-16)

- **Major owner idea:** Instead of concealing Wally's Champion status until the Elite Four finale, show him **defeat Wallace and become Champion much earlier, around the sixth Gym Badge**, while the player still has approximately two Gyms left. The contrast should make players realize Wally has developed much faster and currently stands far above them in the Hoenn League.
- **Proposed reveal scene:** On entering an appropriate house or similar building shortly after the sixth Badge, a resident exclaims something like “You have to see this!” and gathers the player around a television. A broadcast shows or narrates Wally defeating Wallace, announces a new Champion, and features genuine shock, excitement, and discussion from residents across Hoenn. Wally is visibly confident, cool, composed, and gracious.
- Wally may recognize the player indirectly in his Champion interview, making the League finale an emotionally charged goal rather than a hidden-boss twist. Ensure credible media follow-up and evolving NPC, Gym Leader, Elite Four, Norman, May/Brendan, Steven, Juan and Wallace reactions to his ascent.
- **Vital continuity implications to work out before implementation:** Establish Wally's own eight-badge progression and Elite Four qualification before his Wallace challenge; narratively justify his rapid growth and victories without robbing the player's journey of agency. Reconcile pre-broadcast Wally rival fights, chronology of existing Gym challenges, the currently unfolding Magma/Aqua crisis, the public Champion transfer, Wallace's continuing roles, and postgame title defenses.
- Ensure the cutscene is reliably seen at the intended story point, without being dependent on the player voluntarily entering one arbitrary house. A house/TV presentation is preferred, but use a required story route or a robust fallback trigger so it cannot be missed. Stage the event in a way compatible with GBA engine capabilities and assets (e.g., in-engine scripted TV narration/pixel battle vignettes rather than assuming full video).
- **Status:** Owner's strong proposed direction; details including exact trigger and dialogue still open. Not yet implemented or emulator-tested. This **supersedes previous proposal** to conceal Champion Wally's identity until the final League room, if finalized.

## Wally Champion broadcast — FINAL owner decision (2026-10-16), supersedes the sixth-badge proposal above

- **When:** after the Sootopolis crisis, right before the 8th Gym. Wally beats the Elite Four and Wallace after the crisis, while the player still has one badge left.
- **How it plays (unskippable):** Wallace, standing at the Gym door after Rayquaza, tells the player he must fly back to Ever Grande for a title match against "someone I've been keeping an eye on," then leaves. When the player steps onto the tile in front of the Gym door, Steven stops them ("I've been looking for you, you'll want to see this, follow me"), the screen fades, and they are in **Juan's house** (SootopolisCity_House7; its Pokéfan NPC removed). Juan is watching the TV, calls the player over, and they watch the narrated final turn: Mega Gardevoir vs. Milotic, Wally becomes Champion. The Gym is on its own island, so the trip is a fade rather than a walk.
- **Mentor chain:** Juan taught Wallace; Wallace guided (not trained) Wally; Steven guided the player. Juan: Wallace must have seen something special in Wally, the thing Juan once saw in Wallace. Steven: "…like I saw in you." Juan then returns to his Gym to wait for the player.
- **Wally timeline:** Lilycove (badge 6) and Mossdeep (badge 7, he has 8 and heads for the Elite Four) stay challenger fights; Wallace has been showing up at his battles. Sootopolis (badge 8), Victory Road, PokéNav and the Champion room all speak as Champion Wally.
- **Status:** emulator-verified 2026-11-05 (owner re-confirmed: Steven takes you to the TV after beating Juan). Fixed: Steven was standing off-screen when he "stopped" the player; he now hurries up to the Gym door. Released in 0.17.8.

## Emerald Legacy-inspired polish wishlist — owner-approved (2026-10-17)

These are **wishlist items, not claims of implementation**. Adapt the design principles to Wally's Journey's Gen 1–9 roster, current mechanics, and narrative; inspect existing systems first to avoid duplicate work.

### Highest priority
- Expand PokéNav trainer rematches, add optional specialist/type-master trainer challenges across Hoenn, and provide escalating Gym Leader rematch tiers with thoughtfully balanced teams and distinct dialogue. Preserve the existing Wally Champion arc.
- Allow Acro Bike bunny-hop movement up normal one-way ledges where safe, while retaining existing ledge/puzzle progression. Both Mach and Acro Bike remain owned and available simultaneously as previously requested.
- Improve berry cultivation: streamline planting interactions, make renewable crops convenient, review yield/timing and permanent depletion, and reduce Pokéblock/Contest friction without trivializing contests.
- Make useful postgame items, including evolution items, sustainably renewable through balanced challenges. Improve Battle Frontier and sidequest rewards; avoid unbounded free items and preserve progression.
- Improve small quality-of-life systems: optional milestone-gated fast travel, repeated medicine usage without reopening Bag, convenient overflow item storage where safe, IV/EV and nature display, Hidden Power type in summary, skippable PokéNav introduction, faster fishing, and selectively permanent clearance of non-puzzle obstacles.
- Consider additional move-tutor/egg-move accessibility where not already covered by the existing Legends: Arceus-style relearning plan; ensure no redundant feature implementation.

**Progress (2026-10-17, build-passed, not emulator-verified):**
- **Gym Leader rematch tiers:** each Leader now opens every rematch tier with a different line (tiers 2–5; `WallyJourney_GetRematchTier`), and tiers 4–5 have tougher defeat and post-battle lines that reference the postgame story. Tiers 2–5 for all eight Leaders rescaled for the postgame (aces level 70 / 76 / 82 / 88, rest of the team up to 4 below) and under-evolved members evolved (Probopass, Rhyperior, Machamp, Magnezone, Electivire, Magmortar, Honchkrow, Yanmega, Politoed, Cradily/Armaldo). Rematches still unlock after the Hall of Fame through the PokéNav as in Emerald. Still to do: specialist/type-master trainers, broader PokéNav trainer rematches.
- **Acro Bike ledge hop:** while bunny hopping, the player can hop back *up* an ordinary one-way ledge when the ledge faces them and the tile beyond is free. Normal ledge jumping, bumpy slopes and rails are unchanged.
- **Berries:** Gen 4 yields (2–5 per plant instead of 2–3) and ripe berries never wither away until picked (`OW_BERRY_YIELD_RATE GEN_4`, `OW_BERRY_IMMORTAL`). Growth times unchanged.
- **Renewable evolution items:** Lilycove Dept. Store 2F now also sells Fire/Water/Thunder/Leaf/Moon/Sun/Oval Stones, Razor Claw/Fang, Prism Scale, Deep Sea Tooth/Scale and Linking Cord (other trade items were already at the Pokémon League and Verdanturf/Slateport Marts).
- **Small QoL:** summary screen cycles Stats / IVs (actual numbers) / EVs; fishing bites more often near land, at morning/evening and with a friendly follower; fly straight from the PokéNav or Town Map (press R) once you have the FEATHER BADGE. Already in the engine and confirmed in code: using medicine repeatedly stays in the party screen while you still have the item; Hidden Power shows its real type on the summary; egg/TM/tutor move relearner.
- **Obstacles stay cleared:** Cut trees and Rock Smash rocks (62 across Hoenn) now have their own saved flags, so once cleared they stay gone. Rocks on the six maps where some Pokémon are only found with Rock Smash (Granite Cave B2F, Routes 111 and 114, Safari Zone North and Northeast, Victory Road B1F) come back each real day so those species stay catchable. Trick House puzzles and the two story rocks in Rusturf Tunnel are unchanged.
- Done 2026-11-05: overflow item storage (bag full → PC), skippable PokéNav intro. Frontier reward review done 2026-11-05 (overhaul row 39).

### Optional / requires narrative review
- Consider a postgame Zinnia appearance or Sky Pillar challenge **only** if it meaningfully fits the reworked lore, Wally's continuing role, and the player's agency. No automatic inclusion or copying of Legacy's event or dialogue.
- Compare Legacy's opponent AI, smart switching, rematch pacing and balance **for applicable concepts**, not direct team copying.

### Boundaries
- Do **not** import Legacy's old type-based physical/special mechanics: keep the planned modern physical/special split.
- Do **not** adopt Steven-as-Champion or Wallace-as-Gym-Leader story structure: Wally beats Wallace shortly before the eighth Gym and is the final League Champion opponent, per the latest owner decision.
- Do not wholesale copy Legacy trainers, script text, music, art, or balance tables. Implement original work consistent with this project's distinct direction.
- Before marking any item done, verify the actual code, build, and playtest the affected mechanics in the Windows game.

## Wally personality arc — FINAL dialogue-only owner direction (2026-10-17)

- Start Wally shy, insecure, grateful, and determined. As he wins, confidence gradually becomes arrogance and dismissiveness; he overcompensates for years of feeling weak.
- By Champion status, he sometimes condescends to the player and other trainers. Do not turn him into a villain or make him cartoonishly cruel; portray believable insecurity underneath his behavior.
- After losing the Champion battle, Wally sees how his attitude hurt others, apologizes sincerely, and remains confident and competitive without looking down on people.
- **Strict implementation constraint: communicate this arc ONLY by rewriting dialogue in ALREADY EXISTING SCENES. Do not introduce any new scenes, cutscenes, NPCs, triggers, battles, or altered event progression to support this character arc.** Existing scripted Wally moments and their current game flow must remain intact.
- Audit and update existing Petalburg, Mauville, Lilycove, Mossdeep, Sootopolis broadcast, Victory Road, League, and postgame dialogue for the gradual progression. The dialogue-only core arc has been started; the intermediate scenes and continuity still require verification and refinement.

## Wally Sootopolis and Victory Road rival encounters — owner decision (2026-10-17)

- **Mossdeep is pre-Champion.** Wally has eight Gym Badges and aspires to defeat the Elite Four and Wallace; his arrogance reflects anticipated success, never an already-earned Champion title.
- **Sootopolis, immediately before the eighth Gym:** Wally is nearly Champion caliber and deliberately much stronger than an ordinarily leveled player. His existing six-Pokémon encounter should win against most first-time, unprepared teams, without becoming scripted/unwinnable; skillful players can win. Preserve distinct dialogue for both battle outcomes, immediate party recovery, no normal blackout penalty, and the same mandatory story progression after either result. Balance correction (2026-10-17): Sootopolis Wally is now levels **53–58**, matching the Elite Four's 51–56 range while remaining below his first Champion team at levels 61–65. Tune competitiveness with strategy, items, moves, and real test results, not a large raw level advantage; test actual player progression and win rates before finalizing.
- **Victory Road (Wally is already Champion):** The existing encounter is Wally's arrogant test of the player: four Pokémon, no Mega Evolution, described as about half his strength. Both a player win and a player loss must trigger separate Wally responses, no standard whiteout, and identical ability to progress into the League. He continues to doubt the player's prospects even after losing the limited test. Verify battle setup matches his dialogue and that result handling works on emulator.
- **Narrative boundary:** no additional Wally scenes, NPCs, cutscenes, or encounters for his arrogance/redemption. Revise dialogue within established scenes, apart from technical outcome handling and approved difficulty adjustments of those same battles.
| **Important trainers: Emerald Legacy teams + competitive spreads** | build-passed | Every first-run Gym trainer, Gym Leader, Elite Four member, May/Brendan (Route 103 → Lilycove), Tabitha ×3, Shelly ×2 and Matt now use their exact Legacy team (species, level, held item, moves, IV tier; Legacy commit 6465639). Mega Stones we gave leaders/E4/rivals are kept on the same species (owner Mega rule), and Juan keeps his extra Mega Gyarados. All Leaders (every rematch tier), Elite Four, Wallace, Steven, every Wally fight, every rival fight, the admins, Archie/Maxie and the Winstrates have 31 IVs plus a nature and EVs chosen from each Pokémon's moves (hand-tuned spreads kept). Wally, final rival, Champion, title-defense and rematch-tier teams stay owner-designed. Legacy has no team for Gym trainers Brenden and Jocelyn, so theirs are unchanged |
| **Winstrates harder** | build-passed | Legacy's Winstrates are barely stronger than vanilla, so they're custom: Victor (Swellow 24, Loudred 23, Linoone 24), Victoria (Lombre 24, Masquerain 24, Roselia 25), Vivi (Azumarill 24, Numel 24, Breloom 24), Vicky (Hariyama 26, Pure Power Meditite 28 @ Black Belt), all with held items, perfect IVs, natures/EVs and the leader-tier AI. Still fought back to back |
| **EXP Share vs EXP All parity check (2026-10-23)** | sim-checked | `tools/exp_curve_sim.py` rules over every pre-League trainer: EXP All and normal EXP Share (rotating leads) end within 0.3% of each other in total team EXP (Victory Road: both ~lv 51 across six). Mainline Gen 6+ Exp Share on the same route would put the team at ~lv 63 by Juan; ours is ~lv 47, so EXP All is convenience only, not extra power. One Exp Share exists (Devon), so normal mode can't stack holders |
| **Egg moves learned by level-up (2026-10-23)** | build-passed | Every species' egg moves (its own plus its pre-evolutions') are now in its level-up learnset (`level_up_learnsets/gen_9.h`, the active set): 7,782 moves added across 874 learnsets. Placement: a damaging move goes at the level where that Pokémon already learns a move of similar power (never below power ÷ 4, so an 80-power move is lv 20 or later; stronger than anything it learns → a few levels after its last move); status moves sit mid-learnset, strong setup/hazard/sleep moves later (lv 20+). Evolutions get their own, later levels (Pikipek Brave Bird 43, Trumbeak 51, Toucannon 56). Side effect: wild Pokémon and trainers without set movesets can now know these moves at those levels. Move Relearner already includes pre-evolution moves (`P_PRE_EVO_MOVES TRUE`, checked against the Pokémon's current level), so a lv 22 Trumbeak can relearn Pikipek's lv 21 Fury Attack; largest relearner list is 45 moves (limit 60) |
| **EXP. ALL is an item from Devon (2026-10-23)** | emulator-checked | Mr. Stone's reward for the letter is now the **Exp. All** key item (new `ITEM_EXP_ALL` 874) when Options → EXP. MODE is ALL (the default for new games), or the normal held Exp. Share when it's SHARE. Use the Exp. All from the Bag to turn it on or off ("The Exp. All has been turned on/off."); it only works while it's in the Bag and on (`FLAG_WALLY_EXP_ALL_ON`). Changing EXP. MODE in Options swaps the item: SHARE → ALL takes the Exp. Share from the Bag, or off a party or boxed Pokémon, and gives the Exp. All; ALL → SHARE puts the Exp. Share back in the Bag. Older saves with ALL already chosen get the swap on the next map change. Checked in the emulator: swap to Exp. All, on/off messages, swap back |
| **Wild Hidden Abilities (2026-10-23)** | build-passed | Every wild Pokémon that has a Hidden Ability has a 5% chance to be generated with it, **plus 1% for every one of that species the player has caught** (40 Shroomish caught → 45%; 95 caught → always). Catches are counted per National Dex number (all forms share), in SaveBlock3 (`wjCatchCounts`, reset on New Game; older saves start at zero). Counted once per successful wild catch; checked in the emulator (catching a Zigzagoon set its count to 1). Roll is in `CreateWildMon` (`src/wild_encounter.c`, so it covers grass, caves, surfing, fishing, rare visitors, outbreaks and DexNav's base roll). Not yet seen in-game: the roll is random |
| **Toxic Orb and Flame Orb (2026-10-23)** | emulator-checked | Neither existed anywhere in the game before. Toxic Orb (owner decision): trade 1,000 steps of ash from the Soot Sack to the ash researcher (scientist) standing between the Pokémon Center and the Mart in Fallarbor Town; once only (`FLAG_RECEIVED_WJ_TOXIC_ORB`). Flame Orb: hidden in Fiery Path (12,11), the boulder area on the west side (needs Strength, like the vanilla TM there). Flame Orb pickup checked in the emulator; Toxic Orb trade checked in the emulator (see commit) |
| **No EXP for catching (2026-10-23)** | build-passed | Owner decision: catching a Pokémon gives no EXP (`B_EXP_CATCH` set to `GEN_5`). Only defeating Pokémon gives EXP. The EXP curve sim never counted catch EXP, so the level checkpoints don't change |
| **Nature stat colors (2026-10-23)** | emulator-checked | Summary screen: the stat a nature raises is green and the one it lowers is red (was red/blue). Green is loaded into the unused slot 15 of the summary text palette (`src/pokemon_summary_screen.c`). Checked on a Lax Treecko (+Def green, −Sp. Def red) |
| **Egg moves only by level (2026-10-23)** | emulator-checked | The separate egg-move relearner is off (`IsEggMoveRelearnerActive` returns FALSE), so egg moves can only be learned or relearned once the Pokémon reaches the level they're placed at in its level-up learnset. Checked: a lv 15 Treecko's relearner lists only Leer, Bullet Seed, Detect and Quick Guard, not Crunch (21) or Endeavor (36). Breeding still passes down egg moves the parents know, as in the main games |
| **Growing Gym Leader rematches (2026-10-23)** | emulator-checked (stage 1) | Talk to any Leader after their badge (and TM) to rematch, any number of times. **Before 8 badges** they use `TRAINER_X_2`, their post-E4 team (Emerald Legacy rematch tier 4 basis, Megas kept), rescaled at battle start by `WallyJourney_ScaleLeaderParty`: the ace matches the **next** Gym Leader's ace level (after Brawly, Roxanne and Brawly are both at Wattson's level, etc.), the rest keep their spacing below it; a Pokémon too low for its evolution uses its earlier form (level from the evolution data; stone/friendship/trade evolutions count as 20 for a first evolution, 36 for a second); the team starts at the size of the first fight and gains one member per later badge; moves are its level-up moves at that level; no Mega Stone before 5 badges (Mega Bracelet). Single battles (Tate & Liza double). **With 8 badges** (League eve): full team, ace 52, just under the Elite Four (Sidney 53 ... Drake 56), with the hand-picked moves. **After the Hall of Fame:** `TRAINER_X_3`, same team at 63-66, double battle. **After the Elite Four rematch** (see below; set when the title defense after that run is won): `TRAINER_X_4`, Legacy tier 5 basis + Mega at Champion Steven's levels (75-78), double battle. Juan's rematch teams were rebuilt from Legacy tiers 4/5 with Mega Gyarados in place of Mantine/Castform. Each Leader has an offer, defeat and post-battle line for every stage; the growing-stage offer names your badge count and the Leader whose level the team was raised to. Saying NO shows their usual post-battle line. The old Match Call rematches are no longer used for Leaders; `TRAINER_X_5` is unused. Checked: with 3 badges, Roxanne said "You have 3 BADGES now... raised my team to FLANNERY's level" and sent 5 Pokémon at 30/29/30/29/32 (Pupitar first) |
| **Stricter egg-move levels + no tutor relearner (2026-10-23)** | build-passed | Owner saw strong moves relearnable around lv 32. Two causes fixed: (1) the Move Relearner's **tutor** list offered every tutor move at any level, so it's off too (only level-up moves and TMs in the Bag remain); (2) egg moves were re-placed more strictly: a damaging egg move is never earlier than the level where the species learns a move at least as strong by itself, and never before power × 0.4 (80 → 32, 90 → 36, 100 → 40, 120 → 48); setup/hazard moves lv 28+. No 90+ power egg move is now learnable at or below lv 32 |
| **No affection effects (2026-10-23)** | build-passed | Owner decision: `B_AFFECTION_MECHANICS` off, so no "toughed it out", "shook off its status because it loves you", affection crits/evasion or affection EXP bonus |
| **Rematch EXP cut (2026-10-23)** | build-passed | Gym Leader rematches (`TRAINER_X_2/3/4`) give a quarter of normal EXP (`WallyJourney_IsLeaderRematchTrainer` in the EXP calculation), so they can't be farmed to overlevel |
| **Elite Four rematch: the last challenge (2026-10-23)** | build-passed | FRLG style, but it opens only after everything else: all eight Gym Leaders beaten in their post-League rematch (`VAR_WALLY_LEADER_POSTGAME_WINS` bits), the final rival battle at Birch's lab, and Steven in Meteor Falls (`WallyJourney_IsEliteFourRematchUnlocked`). Then every Elite Four run uses their rematch teams (Emerald Legacy `SIDNEY_2`..`DRAKE_2`, lv 67-75, Megas kept: Absol, Banette in place of Misdreavus, Glalie, Salamence; perfect IVs/natures/EVs) with new rematch lines. Slots: the unused `TRAINER_ROXANNE_5`..`FLANNERY_5` were renamed `TRAINER_SIDNEY_2`..`TRAINER_DRAKE_2`. Winning the title defense after such a run sets `FLAG_WALLY_E4_REMATCH_DONE`, which moves Gym Leaders to their final teams |
| **Open title-defense challengers (2026-10-23)** | build-passed | After Wally, Wallace, Steven and Wally's final team (the existing ladder, which used to repeat Wally forever), each title defense draws a challenger at random: Wally, Wallace, Steven, May/Brendan (their final team), or one of the eight Gym Leaders with their final team (double battle). Each has intro, defeat and after lines. The challenger sprite is picked when entering the room (`VAR_WALLY_TITLE_CHALLENGER`). Not yet: the player's own/friend's team (see owner question) |
| **Ash researcher: Flame Orb too (2026-10-23)** | build-passed | The Fallarbor ash researcher trades a Toxic Orb, then a Flame Orb, for 1,000 steps of ash each (`FLAG_RECEIVED_WJ_FLAME_ORB`). The hidden Flame Orb in Fiery Path was removed |
| **Wally is genuinely hard from Route 111 on (2026-10-23)** | build-passed | Owner design. Route 111, Route 112, Route 118, Lilycove and Mossdeep fights: stronger teams well above the expected player level (4 Pokémon lv 28-29 → 6 Pokémon lv 50-53), held items, healing items, perfect IVs with natures/EVs, best level-up moves for their level, Intimidate Mawile, the strongest fair AI. No Mega. Losing doesn't white out (`FLAG_WALLY_NO_WHITEOUT`), the party is healed, Wally has a line for winning (shy and surprised at first, cocky later) and the story continues either way. Sootopolis is unchanged (already this way) |
| **Secret challenger TRESTON (2026-10-23)** | emulator-checked | Owner's dream team, as the **first** title defense after the Hall of Fame (before Wally's): Dusknoir (Frisk, Leftovers: Poltergeist, Shadow Sneak, Earthquake, Will-O-Wisp), Golisopod (Emergency Exit, Assault Vest: First Impression, Liquidation, Leech Life, Knock Off), Toxtricity Amped (Punk Rock, Throat Spray: Overdrive, Boomburst, Sludge Bomb, Volt Switch), Krookodile (Intimidate, Choice Scarf: Earthquake, Knock Off, Stone Edge, Close Combat), Emboar (Reckless, Choice Band: Flare Blitz, Head Smash, Close Combat, Wild Charge), Mega Sceptile (Sceptilite: Leaf Storm, Dragon Pulse, Focus Blast, Earthquake); **owner: as hard as possible, but fair** — lv 74-77, perfect IVs, natures/EVs, 4 Full Restores (the maximum), the strongest fair AI (Smart Switching / Smart Mon Choices / Try To 2HKO / HP Aware / Ace Pokémon / PP Stall Prevention; no omniscient or prediction flags). **Every appearance after he's first beaten** uses `TRAINER_TRESTON_2` (unused `TRAINER_WINONA_5` renamed): Darkrai (Bad Dreams, Life Orb: Dark Pulse, Sludge Bomb, Focus Blast, Nasty Plot) in place of Dusknoir, lv 80-84 to match the late challengers, with a new intro line Shown as "???" until he gives his name. Beating him doesn't advance the ladder (Wally is next); after that he's in the random challenger draw. Slot: unused `TRAINER_NORMAN_5` renamed `TRAINER_TRESTON`; `FLAG_WALLY_BEAT_TRESTON` (0x38). Checked: entering the Champion room after the Hall of Fame starts his intro and battle (Dusknoir lv 73 first) |
| **TRESTON's teams grow (2026-10-23)** | build-passed | Each time he's beaten his next team takes over: (1) first title defense, Dusknoir team lv 74-77; (2) Darkrai replaces Dusknoir, lv 80-84 (`TRAINER_TRESTON_2`, was `WINONA_5`); (3) Deoxys (Normal, Focus Sash: Psycho Boost, Superpower, Ice Beam, Extreme Speed) replaces Golisopod, lv 84-88 (`TRAINER_TRESTON_3`, was `TATE_AND_LIZA_5`); (4) from then on, Giratina Origin (Griseous Core: Draco Meteor, Shadow Ball, Earthquake, Shadow Sneak) replaces Krookodile, lv 87-90 (`TRAINER_TRESTON_4`, was `JUAN_5`). **Emboar and Mega Sceptile are on every team** (owner rule). Flags `FLAG_WALLY_BEAT_TRESTON`/`_2`/`_3` (0x38-0x3A). Each stage has its own intro. After the first, he appears through the random challenger draw. All five spare `TRAINER_X_5` slots are now used (4 Elite Four rematches + TRESTON_2..4 + TRESTON) |
| **Spawn audit (2026-10-23)** | build-passed | All 382 added Hoenn placements checked against typing, every game's Pokédex text, past locations and the owner rarity rules; 50 changes (see `docs/WALLY_SPAWN_AUDIT_2026-10-23.md`). Fire starters out of Meteor Falls/Mt. Pyre/postgame Safari into volcanic/desert/mountain/grass routes (Tepig: Fiery Path); water starters from lv 40-45 Super Rod to 1% surfing in fitting water; pseudo-legendary lines (incl. native Bagon) and scarce species (babies, Lapras, Dunsparce, Audino, fossils, Gimmighoul) to 1%; desert species to Route 111 / Mirage Tower; Minior to Meteor Falls; duplicate and early final forms removed. Owner open question: Bisharp lv 35 vs evolution at 52 |
| **1,024 more trainer slots (2026-10-23)** | emulator-checked | `TRAINERS_COUNT` 864 → 1,888. Trainers 0-863 keep their "defeated" flag in the normal flag array, exactly as before (old saves unchanged); new trainer IDs 864-1887 (`WJ_EXTRA_TRAINERS_START`) keep theirs in spare SaveBlock3 bytes (`wjExtraTrainerFlags`, 128 bytes, magic byte so older saves start them undefeated, reset on New Game). All trainer-flag reads/writes go through `TrainerFlagGet`/`TrainerFlagWrite` in `battle_setup.c` (trainerbattle, checktrainerflag/settrainerflag/cleartrainerflag). Partner IDs moved past all trainers (`TRAINER_PARTNER` = `MAX_TRAINERS_COUNT` + partner) so new trainers are never mistaken for partners. Checked on the owner's save: setting/clearing extra trainers works and existing flags (Roxanne beaten) are untouched. To add a trainer: `#define TRAINER_X 864` (next free) in `include/constants/opponents.h` and a `=== TRAINER_X ===` block in `trainers.party` |
| 2026-10-23 | Bag has unlimited space, keeping old saves working | Every pocket has a slot for every item of its kind (Items 600, Key 80, Balls 30, TM/HM 110, Berries 70); pockets live in EWRAM (`src/wally_bag.c`). On save the first 30/30/16/64/46 slots go into the normal SaveBlock1 bag and the full pockets go into flash sector 31 (the old recorded-battle sector), tied to the save by a nonce kept in unused SaveBlock2 Pokédex filler. Old saves load from the SaveBlock1 bag. Battle recording is turned off (owner choice). Bag menu counters and swap position widened to 16-bit. Emulator test: 75+ items, item swap, save, reload with clean ROM: all kept. |
| 2026-10-23 | Fallarbor townspeople talk about what the ash costs them | Girl, produce-stand man, Pokémon Center farmer, Mart customer and the town sign now say: the ash buried farms, orchards and businesses, it makes people sick, sick people can't work, and nobody can afford to move. The ash researcher collects soot to find a cure and a way to grow crops in ash soil again; the orbs are a side product. Lint clean. |
| 2026-10-23 | Full spawn pass including original Emerald placements; vanilla species don't get priority | Every Hoenn grass/cave, surf, Rock Smash and rod table rebuilt from `tools/wally_spawn_redesign.py`. Surf rates 35/30/20/10/5 and Rock Smash 40/30/15/10/5 (were 60/30/5/4/1); 1% finds use rare visitors, now also for Rock Smash and each rod. Stone/trade/friendship final forms no longer wild. Details: `docs/WALLY_SPAWN_AUDIT_2026-10-23.md`. All encounter validators pass; obtainability 1044/1044. |
| 2026-10-23 | In-game clock always matches the device clock (PC / 3DS) | `RtcCalcLocalTime` keeps only whole days in the save's time offset; hours/minutes/seconds come straight from the cartridge clock the emulator provides. Fixes saves where a different time was set at the start. The intro no longer asks to set the wall clock ("The clock already shows the right time."). Emulator check: device time 16:13:20 -> in-game 16:13:20 on the owner's save (old build showed 19:47). Seasons still follow the 48-hour cycle. |
| 2026-10-23 | Species-by-species spawn audit; share a species between areas only where it cuts sameness and still fits | All 580 wild species reviewed against typing, Pokédex text and past locations: 528 fit, 32 changed (moves and rarity fixes), 20 documented judgment calls. Old Rod's 30% slot is now each area's local fish. Ledger: `docs/WALLY_SPECIES_AUDIT_2026-10-23.md`. All encounter validators pass; obtainability 1044/1044. Not yet playtested. |
| 2026-10-23 | Mega Stones sparkle, only exist after Steven's Mega Bracelet, and sit where their Pokémon live | Hidden Mega Stones are skipped by A-press and the Itemfinder until ITEM_MEGA_RING is in the Bag; after that each unclaimed stone on screen twinkles every ~1.6 s with Emerald's own sparkle (FLDEFF_SPARKLE). All 77 re-placed by `tools/place_wally_mega_stones.py` in the map where the Pokémon lives, on a reachable walkable nook tile (sand/grass/shore where fitting). Steven now says the bracelet lets you sense stones as a sparkle and that they rest where their Pokémon feel at home. Emulator: Route 104 with bracelet shows sparkles and "found one Meganiumite!"; without bracelet no sparkle and nothing to pick up. |
| 2026-10-24 | Every Mega Stone checked in-game | Emulator run for all 77: warped beside each stone with the Mega Bracelet, saw the sparkle, picked it up ("found one ..."). Found and fixed: Mawilite was on Victory Road stairs and Alakazite on a Granite Cave ramp (moved off height-change tiles); Tyranitarite's event height didn't match its floor (fixed). Placement tool now rejects stairs/ramps/bridges and sets each stone's height from its tile. |
| 2026-10-24 | Gym Leaders shouldn't talk about their team "reaching X's level"; they always held back for challengers but they do train | Every Gym Leader rematch offer rewritten (Roxanne, Brawly, Wattson, Flannery, Norman, Winona, Tate & Liza, Juan): before the League they say a Leader picks a team to suit a challenger's BADGES and they can hold back less now; "almost ELITE FOUR level" lines removed. Later stages already say "my full team" and "strongest team"/"I'll keep training". Dialogue lint passes. |
| 2026-10-24 | Test the big postgame features in the emulator | Gym rematch stages, E4 rematch, title defenses, hard Wally fights and rare-visitor odds run in a test build. Found and fixed: Juan's rematch teams were all one level (now 50/49/50/49/50/52, 64-66, 75-78 like the others); Gym Leader title challengers (random pool, 5th defense on) crashed the battle start ("trainer script ... called from player") and would not have continued to the post-battle warp - now started the same way as Wallace/Steven, and if you have fewer than two Pokemon able to battle Wally takes that challenge instead of a Double Battle; rare visitors listed later on a crowded map came up a little less often than listed (up to ~16% less on Route 120) - one roll now gives every visitor exactly its listed chance (measured 60,000 rolls: Route 120 18.2% vs 18% listed, each visitor within noise). Checked OK: E4 locked -> normal teams, unlocked -> SIDNEY_2/PHOEBE_2/GLACIA_2/DRAKE_2 lv 67-75; first defense TRESTON 74-77, then Wally 70-76, Wallace 74-79, Steven 75-78, Wally final 82-88, then random pool incl. TRESTON's Darkrai (80-84) and Deoxys teams in order; Wally on Route 111, at the Sootopolis Gym door and on Victory Road: losing doesn't white out, party is healed, Wally's own lines play and the story moves on; winning gets the win lines. Not played to the end: a win against a Gym Leader title challenger (the test party couldn't win a Double Battle unattended). |
| 2026-10-24 | May/Brendan as a random title challenger should match the rest of the pool | Her/his final team (67-72, used for the postgame battle in Birch's lab) is raised only in the Champion's room so the ace is level 78, like the other challengers (`WallyJourney_ScaleTitleRivalParty`). Emulator: Champion room May team 73-78; the Birch's lab battle is unchanged. |
| 2026-10-24 | Clock still wrong on the owner's 3DS (showed 11:34 PM at 3:34 PM: minutes right, hour 8 ahead) | The emulator hands the game a wrong hour, so following the device clock alone can't fix it. The wall clock in the player's room now asks "Is it showing the wrong hour?" and opens the clock-setting screen; only the whole-hour difference is kept (VAR_WALLY_CLOCK_HOURS, rounded), minutes keep following the device and the day count is untouched. Emulator: device 10:13 PM, set to 8 AM -> clock shows 8:14 AM afterwards and keeps running. Daylight-saving changes need a re-adjust if the emulator's hour is off that way. |
| 2026-10-24 | Maxie and Archie, reformed, as title-defense challengers (owner approved the dialogue first) | Added to the random pool from the 5th defense on (now 15 challengers, 1 in 15 each), as separate single battles, class "PKMN TRAINER" (their teams are disbanded). New trainers TRAINER_MAXIE_REFORMED (864) / TRAINER_ARCHIE_REFORMED (865), first use of the extra trainer range. Teams 75-78, no Groudon/Kyogre, no Megas (owner Mega rule). Maxie: Torkoal, Houndoom, Shiftry, Crobat, Weezing, Camerupt (sun). Archie: Pelipper, Mightyena, Crobat, Muk, Kingdra, Sharpedo (rain). Maxie's ex-members help test Fallarbor's ash-covered soil; Archie's crew works with Capt. Stern cleaning the sea. After losing, both say a new Hoenn would only have brought the same troubles back, so they now work to change Hoenn as it is (owner idea, wording approved). Emulator: both picked by the pool, intro text and teams correct. |
| 2026-10-24 | Maxie and Archie can have a Mega | Exception to the Mega rule: title-challenger Maxie's Camerupt holds Cameruptite and Archie's Sharpedo holds Sharpedonite (their aces, lv 78). |
| 2026-10-26 | Prove the untested title-defense paths | Test build with level-1 opponents so the test party can win, played to the end in the emulator. Found and fixed: Maxie's and Archie's Megas never happened, because the battle code only lets Leader/Elite Four/Champion/Rival classes (plus Gym maps and the Frontier) Mega Evolve; the two reformed trainers are now allowed by ID. Verified after the fix: Camerupt "is reacting to MAXIE's Mega Ring" and Mega Evolves; Sharpedo the same for Archie; both lose lines, after-battle lines (the "a new Hoenn wasn't the answer" text) and the warp back to the League lobby play. Roxanne as a title challenger (Double Battle) loses, says her line, and the warp works. No other trainer holds a Mega Stone outside the allowed classes. |
| 2026-10-26 | No confusing leftover text: Strength mentioned after a Rock Smash scene; temporary Aqua/Magma NPCs | Rusturf Tunnel: after the player smashes the two rocks, Wanda's boyfriend no longer says "With the HEAT BADGE, you can move heavy rocks using STRENGTH" (vanilla leftover from when he handed out the Strength HM); he now thanks you for smashing through the rocks. Checked every Aqua/Magma placement outside the hideouts (Slateport line and museum, Route 110, Rusturf, Route 112, Mt. Chimney, Jagged Pass guard, Mt. Pyre, Weather Institute and Route 119 lookouts, Lilycove, Mossdeep Space Center) against when each is visible (the flag that hides it and where it's set): every line is true for the whole time that NPC can be talked to. Affection: all six battle effects and their messages only run when B_AFFECTION_MECHANICS is on (it's off), and no dialogue mentions affection. |
| 2026-10-26 | Every temporary NPC's dialogue must fit the story | Swept all 147 flag-gated NPCs outside the hideouts (plus the 134 Aqua/Magma ones) against when each is visible. Fixed: (1) SCOTT at the Rustboro school told you to have a POKéMON learn CUT from someone in town (vanilla); he now points you to ROXANNE's STONE BADGE, which unlocks CUT. (2) CAPT. STERN's repeat line after the sub theft said you'd need a POKéMON that knows DIVE and someone in Mossdeep might teach you; it now says the MIND BADGE lets you DIVE. (3) WALLY in Verdanturf kept saying he'd challenge you "when he's stronger" after the Route 111 rival battle had already happened; after that battle he now says you battled on Route 111 and he'll keep getting stronger by battling you. Unchanged on purpose: Wallace calling himself Champion at the Cave of Origin (true then: Wally takes the title after the 8th badge). Removed an unused Stern text that still mentioned teaching DIVE. |
| 2026-10-26 | Remove the per-route slot limit (12 grass / 5 surf / 5 Rock Smash / 2-3-5 rods, 1% minimum) even if it changes the engine | Engine: `struct WildPokemonInfo` has `numMons`; a "weighted" table lists each Pokémon once with its own `weight` (chance in 1/10000) and, for fishing, its `rod`. Any length up to 255 per table; classic fixed-slot tables still work unchanged (Battle Pike/Pyramid, non-Hoenn maps). All slot readers use the table's real length (wild battles, abilities like Static/Magnet Pull, max-level rule, match call, ambient cries, Pokédex area map). Generator (`tools/wild_encounters/wild_encounters_to_header.py`) and the spawn builder emit weighted tables; every designed Hoenn table now uses the design's exact percentages instead of the nearest slot (rare species keep their exact %, common ones absorb rounding). Checks read both kinds via `tools/wally_encounter_tables.py`. Emulator: 40,000 rolls on Route 102 matched the table (grass and each rod separately); a real wild battle starts normally (Zigzagoon Lv4). Still an Emerald ROM hack; saves unaffected. |
| 2026-10-26 | Day/night spawns (owner reviewed the per-route proposal first) | `OW_TIME_OF_DAY_ENCOUNTERS` on, fallback `TIME_DAY`. Rules in `tools/wally_time_of_day.py`; the spawn builder adds `_Morning`/`_Evening`/`_Night` grass and surf tables for 34 outdoor areas (routes, ocean routes, towns, cities, Safari Zone, Mt. Pyre outside/summit). Caves, buildings, underwater, fishing and Rock Smash use the day table at every hour. Night-only / morning-only Pokémon (Oddish, Murkrow, Venonat, Hoothoot, Spinarak, Ledyba...) are also removed from the day table so "night only" is true; every other day table is unchanged. Pokédex area map falls back to the day table per encounter type like the game does. Emulator: Route 102 and Mt. Pyre switch tables with the clock (Hoothoot/Spinarak at night, Ledyba in the morning, Murkrow only at night); Granite Cave keeps its day table at night. |
| 2026-10-26 | Shiny overworld Pokémon should look shiny and sparkle/sound when they appear (Legends: Arceus style) | Overworld spawns already used the shiny palette. Turned on `WE_OWE_SHINY_SPARKLE`: a shiny spawn shows the shiny star sparkle and plays the shiny sound. Verified with a test build that forces shiny spawns. Shinies still despawn like any other spawn when off-screen (`WE_OWE_PREVENT_SHINY_DESPAWN` left off). |
| 2026-10-26 | DexNav as a found/not-found checklist only (option B): no tracking or searching, so rare Pokémon stay rare | DexNav on; appears in the Start menu once you have the Pokédex. Lists what can be found on the current map at the current time of day: grass (L/R pages when there are more than 12), and a water row that SELECT cycles through Surf / Old Rod / Good Rod / Super Rod / Rock Smash. Unseen Pokémon show "?" and give no info. The old Hidden row is now RARE: "x of y found" for that map's rare visitors, never naming them. Info panel: Species, Type, Status (Seen/Caught), Hidden Ability (after you catch it), Seen Here (x of y on this map). Removed: A to search, R to register, the overworld R search, the hidden-Pokémon detector, search levels and chains (those code paths return immediately). Background relabelled (graphics/dexnav). Flags 0x3B/0x3C and vars 0x40BB/0x40E5 renamed for the DexNav config (never set). Emulator: Route 119 night list (13 grass, 2 pages) and day list (10, 1 page), all five water lists, rare counter, cursor wrap. |
| 2026-10-26 | HGSS Pokédex shows the learnset with levels; egg moves are level-up moves in this hack so no separate egg list | `POKEDEX_PLUS_HGSS` on; the egg-move list is hidden. Emulator: Grovyle's Stats page steps through its moves with the level for each (former egg moves show at Lv 1, then Mega Drain Lv 9, Bullet Seed Lv 10, Detect Lv 12, Quick Guard Lv 15...). The Area page cycles morning/day/evening/night and uses the day table where an area has no table for that time. |
| 2026-10-26 | You can't run from a wild shiny Pokémon | In a wild battle where an opposing Pokémon is shiny: Run says "It's a shiny POKéMON! You can't bring yourself to run away!" (owner picked this line), Run Away / Smoke Ball / escape items (Poké Doll etc.) don't work, and Roar / Whirlwind / Teleport fail (same path as the expansion's no-running flag). Trainer battles unchanged. Emulator: forced-shiny Ledyba, Run gives "You can't escape!" twice in a row. |
| 2026-10-26 | Audit locations again now that slot limits are gone; apply if it makes things better | `tools/wally_nocap_pass.py`, applied at the end of `tools/wally_spawn_redesign.py`. Rule: above 1% = normal table entry (shown in the DexNav list and area map); 1% or less = hidden rare visitor (DexNav RARE count, area map after a catch). 39 hidden 2-5% visitors moved into their tables at the same chance (Trubbish, Orthworm, Capsakid, Litleo, Foongus, Hawlucha, Scyther...). 65 special 1% table entries (starters, pseudo-legendary lines, fossils, babies, Spiritomb/Rotom/Mimikyu/Polteageist, Kecleon, Eevee, Riolu...) became hidden visitors at the same chance. 42 ordinary Pokémon that only filled the old two 1% tail slots got 2-4% (Kangaskhan in the Safari Zone 4%, as the design notes always said). 15 evolved entries that never appeared (below evolution level) now name the pre-evolution that really appears; 17 duplicates (slot-level workarounds and form aliases) merged. Sea and fishing tables follow vanilla Hoenn and were left alone. Checks updated to understand form aliases and visitors; all pass, obtainability 1044/1044. Emulator: 10,000-roll samples of Route 110, Petalburg Woods and Safari Zone Southeast match the data. Day/night scaling leaves 4 ordinary Pokémon at 0.6-0.9% at one hour (e.g. Pidgey at night); left visible on purpose. |
| 2026-10-26 | Finish the Mega Stone sparkle polish | Each unclaimed stone now twinkles on its own beat (phase from its hidden-item id) instead of every stone on screen flashing on the same frame; each beat is a quick double twinkle (9 frames apart) every 80 frames (~1.3 s, was a single twinkle every 1.6 s); nothing sparkles during a screen fade. Emulator, Route 104 at night with the Mega Bracelet: Meganiumite and Staraptite twinkle at different moments, both repeat every 80 frames. |
| 2026-10-26 | Wally must not pop into view and pop out again; every arrival and exit should make sense | Route rival battles (111, 112, 118, Lilycove, Mossdeep) start the moment you enter the map, so there is no fixed path: `WallyJourney_PlanWallyApproach` (src/wally_journey.c) searches for the nearest walkable tile just off-screen but still inside the area where objects stay loaded, connected by land to a free tile next to the player (in front if possible); Wally walks in along it after a "!" over the player, the player turns to him, and after the battle he walks back out the same way and is removed off-screen. Boxed-in spots fall back to the old short approach. Sootopolis: the Gym is on an island, so Wally surfs up the lake from below the screen on the same surf blob the player uses, hops ashore, walks up; afterwards he walks back, hops on and surfs off-screen. Mt. Pyre summit: he walks up the path from below; if you cancel he says his line and walks back down; if you win he stays put guarding the way up (as he says) and is gone next time the map loads (was a fade-out). Checked unchanged: Victory Road (walks in from off-screen right), Mauville (walks 13 tiles left off-screen), Petalburg Gym (leaves through the door). Emulator: Route 111, Route 112, Sootopolis and Mt. Pyre (including the cancel path) recorded frame by frame. |
| 2026-10-26 | Move Wally's battle after Wattson from Route 111 to the end of the Fiery Path; team scaled and still hard; game continues win or lose; he talks first | Route 111 map script removed; Fiery Path gets the trigger at the north end (19-21,7) once `VAR_WALLY_RIVAL_PENDING` is 3, and Wally walks in through the far exit (26,4) and back out after. Team unchanged and kept hard per owner (Mawile 28, Lombre 28, Trapinch 28, Kirlia 29, all perfect). Win or loss both continue. Owner-approved lines: intro "You made it through! I came in from the other side…", win "Next time, I'll be even stronger!", Wanda's house "We battled in the FIERY PATH, didn't we?". Emulator: walk-in and walk-out verified. |
| 2026-10-26 | Wally has perfect natures, EVs and IVs in every fight | Audit of every Wally trainer and partner entry: all 31 IVs and fitting natures were already there except Victory Road 1 and Sootopolis (no EVs: added 252/252/4 spreads per mon) and the Mauville Ralts (Calm, no EVs → Modest 252 HP/252 SpA/4 SpD). Partner Wally natures confirmed in the generated data. |
| 2026-10-26 | Check every place Wally walks up and away; no popping in | Emulator pass over every real way into the maps with route battles. Found and fixed: (1) **softlock leaving the Mossdeep Gym** (since 2026-10-17): the battle's on-frame script ended itself while the player stood on the door tile, and an on-frame script that runs every frame eats the player's input, so the player could not step off (confirmed in the emulator on the old build: 240 frames of Down/Left, no movement). (2) Route 118 from Mauville on the bottom row: the tile in front of the player was a dead end, so Wally popped in two tiles away. Now `WallyJourney_HoldOnFrameScript` (src/script.c → src/wally_journey.c) holds the Route 112/118/Lilycove/Mossdeep battles back without taking control while the player is surfing, standing on the Mossdeep Gym door tile, or anywhere Wally has no path in from off-screen; it starts once he does (search cached per tile). The planner now tries every side of the player instead of only the first free one. Emulator: Route 118 entered on every land row from Mauville (5 rows) and Lilycove from Route 121 (2 rows), all walk in from off-screen; Mossdeep Gym exit waits for the first step, then Wally walks in from below; surfing on Route 118 the player moves freely and Wally waits; Route 112, Sootopolis, Mt. Pyre and Fiery Path re-checked. Victory Road (hidden until he walks 10 tiles in from off-screen), Mauville (13 tiles off-screen) and Petalburg Gym (door) are unchanged original scenes, checked in the scripts. |
| 2026-10-27 | Start menu runs off the bottom of the screen | With DEXNAV the menu has 9 entries and the window (2 tiles each + border) only fits 8. EXIT is left off when the menu is full; B or START still closes it (src/start_menu.c). Emulator: the full menu fits with its border. |
| 2026-10-27 | Fishing chain on | `I_FISHING_CHAIN TRUE` (expansion's XY-style chain): each hook in a row adds 2 shiny rolls, up to 40 at a 20-hook streak; it resets on "Not even a nibble", "It got away", leaving the map or hooking a shiny. Emulator sample: streak 20 gave about 1 shiny per 100 (expected 41/4096); no streak about 1 per 4,000. |
| 2026-10-27 | The more of a species you catch in total, the better its wild ones: shiny odds, IVs, encounter rate and Hidden Ability | Uses the per-species total catch count (never resets; same count the Hidden Ability odds already used: 5% + 1% per catch). 11-20 caught: +3 shiny rolls, 2 perfect IVs, table weight x1.25; 21-30: +7, 3 IVs, x1.5; 31+: +11, 4 IVs, x2; 6-10: 1 perfect IV. Shiny rolls and IV tiers are Let's Go's catch-combo numbers. The weight boost only applies in tables (not rare visitors). Emulator 10,000-encounter samples on Route 110 with Plusle at 31/11/8/0 caught: Plusle 18.4%/11.9%/10%/10% of encounters (expected 18.2/12.2/10/10), every Plusle had at least 4/2/1 perfect IVs. |
| 2026-10-27 | DexNav: rare Pokémon not shown after you see them; seen counts look off | The Pokédex only records the national number, so a rare Alolan Meowth/Grimer/Rattata counted as "found" once normal Meowth/Grimer/Rattata were seen (Route 110 said 3 of 4 found with none of them met). New save field `wjFormSeen` records the exact form when it's seen in battle or caught; base forms still go by the Pokédex. The RARE box now shows each rare visitor's icon once seen and "?" until then, three at a time, turning every 2 seconds when there are more. SEEN HERE now counts the rare visitors too, and the checklist icons use the same form-aware rule. Forms seen before this update show "?" until seen again. Emulator: Route 110 with Alolan Meowth seen shows it in RARE, the other three as "?", SEEN HERE 18 of 26. |
| 2026-10-27 | After Norman: no trip to Wally's house; Steven comes to the Gym, says he saw the battle, gives the Mega Bracelet, leaves | Removed Wally's dad walking in and taking the player to his house (his "I'd like you to have this" gave nothing; Norman already gives Surf with the badge). After Norman's talk Steven enters through the room door, walks up beside the player (same three approach paths the old scene used, by which side of Norman the player stands on), says the owner-approved new opening ("I caught the end of your battle with NORMAN. That was impressive…"), then the existing bracelet/stone/sparkle lines, gives the Mega Bracelet and the starter's stone, and walks back out the door. The Bag has no size limit, so there's no full-bag branch. Steven in Wally's house now only appears for saves where he was already waiting there. Emulator: all three sides recorded, Steven walks in and out through the door; the right stone was given each time (Swampertite/Sceptilite/Blazikenite). |
| 2026-10-27 | Wally after Flannery comes out of the Jagged Pass entrance | Route 112 rival battle now starts Wally on the Jagged Pass entrance tile (6,46) and he walks back into it afterwards. Emulator: entering from Lavaridge at two different rows, he walks out of the cave entrance and back in. |
| 2026-10-27 | Mega Stone by the Route 112 cable car sat inside a tree | Charizardite Y moved from (27,34), a tree-top tile, to open ground at (25,32). Emulator: picked up ("found one Charizardite Y!"). |
| 2026-10-27 | Wally on Route 118 is too friendly | Owner-approved new lines: intro "{PLAYER}. Finally. I heard you beat NORMAN. Took you long enough…I'm done being that kid. Let's battle.", loss "Tch… That was luck. Nothing more.", post "Don't look so pleased. I'm already a badge ahead of you…", win "See? I'm not the one who needs help anymore, looks like you are. Remember that next time." (owner's wording). True whenever read: the battle fires entering Route 118 right after Norman, before Fortree can be reached. |
| 2026-10-27 | Wally starts being arrogant from the battle after Flannery | Owner-approved Route 112 lines: intro "Oh. {PLAYER}. I just came down from JAGGED PASS…You beat FLANNERY? So did I. It wasn't hard…Let's find out if they're right.", loss "Hmph. Fine. You got lucky.", post "Don't get used to winning. My team gets stronger every day. Yours had better keep up.", win "Ha! Did you think I'd go easy on you? Maybe you're the one who needs to catch up now." (the old "I won again!" was false if the player won at the Fiery Path). The Fiery Path battle before it stays eager. |
| 2026-10-27 | Bottle Caps usable from the Bag like Mints, no Hyper Trainer | Bottle Cap and Gold Bottle Cap now have a Bag USE (`ItemUseOutOfBattle_BottleCap`, src/item_use.c): the Bag closes, the player picks a Pokémon, then a stat (Bottle Cap) or confirms (Gold). Same effect as the Lilycove Hyper Trainer (`hypertrain`), no level requirement; the trainer stays as an alternative. Owner-approved messages: "Which stat should X max out?", "Max out every stat of X?", "X's STAT was maxed out!", "All of X's stats were maxed out!", "That stat is already maxed out.", "X's stats are already all maxed out." Eggs and cancel do nothing and keep the cap. Emulator: Bottle Cap on Marshtomp (HP) and Gold Bottle Cap both used from the Bag. |
| 2026-10-27 | Seasons the same for everyone (owner and friends, same time zone and PC clock); autumn now | Seasons and the regional weather now run on the real date/hour from the clock (hours since 1 Jan 2000), not the save's own in-game clock that starts when each save is made, so every save on a PC with the same time is in the same season with the same weather. Still 48 hours per season, 8-day cycle; lined up so autumn begins at midnight 27 Oct 2026 (autumn 27-28 Oct, winter 29-30, spring 31 Oct-1 Nov, summer 2-3 Nov, ...). Day/night is unchanged. Emulator: the owner's save loaded on 27 Oct shows "Autumn has arrived"; the game read 26/28/31 Oct and 2 Nov as summer/autumn/spring/summer as planned. |
| 2026-10-27 | Catching more of a species also makes it easier to catch | `WallyJourney_AdjustCatchRate`: catch rate x1.1 at 6-10 caught, x1.25 at 11-20, x1.5 at 21-30, x2 at 31+ (cap 255), from the same total per-species catch count. Legendaries/Mythicals (still capped at 3), Ultra Beasts and Safari Zone throws are unaffected. Emulator check: Sandile (180) gives 180/198/225/255/255 at 0/6/11/21/31 caught; Beldum (3) 3/3/3/4/6; Mewtwo stays 3. |
| 2026-10-27 | Rewrite Wally's battle dialogue line by line: eager at Fiery Path with a hint of ego if he wins, arrogant from Route 112, getting nastier every fight, cruellest at Victory Road and the Champion intro, then a real reform after losing the title | All lines owner-approved one fight at a time (Fiery Path Wally-win, Route 112, Route 118, Lilycove, Mossdeep, Mt. Pyre team-up, Sootopolis crisis NPC, Sootopolis battle, Victory Road, Champion intro/defeat/apology). Checked true whenever read: he stays exactly one badge ahead (beats Norman before Route 112, Winona before 118, Tate & Liza before Lilycove, all eight by Mossdeep); Sootopolis explains the delayed title match (Wallace was in Sootopolis during the storm); "no Mega" claims match the teams (Sootopolis and Victory Road teams have no Mega, the Champion team has Gardevoirite). He insults the player but never lies about events. Fiery Path's other lines, the post-game rematches and title defenses are unchanged. Lint clean; emulator: Route 112, 118, Lilycove, Mossdeep, Sootopolis, Victory Road and the Mt. Pyre arrival played through and every message box checked on screen. |
| 2026-10-27 | Make Throat Spray obtainable somewhere that makes sense | A singer (Beauty, new NPC at 12,6) in the Lilycove Contest Hall lobby gives one Throat Spray once (`FLAG_RECEIVED_THROAT_SPRAY`, was FLAG_UNUSED_0x03D). Owner-approved gift lines: "I sing on that stage every night. A spritz of this before each show keeps my voice strong. Here, take one. A POKéMON with a big voice will love it." Repeat-talk line: "A strong voice carries all the way to the back row. Break a leg!" Held items used up in battle return afterwards (B_RESTORE_HELD_BATTLE_ITEMS), so one is enough. Emulator: talked to her, "Obtained the Throat Spray". Note: Life Orb, Choice Specs, Assault Vest, Expert Belt and the type plates are still not obtainable anywhere. |
| 2026-10-27 | Put the Metagrossite on the table in Steven's house where Beldum was in the original Emerald | Moved from a hidden spot in Meteor Falls (Steven's Cave, needed Waterfall / 8 badges) to a visible item ball on Steven's table in Mossdeep (7,3), there from the first visit (owner's choice); the post-Hall-of-Fame Beldum ball stays at (4,3). Reuses FLAG_HIDDEN_ITEM_WJ_METAGROSSITE so saves that already found it don't get a second. Ledger and placement tool updated. Emulator: "found one Metagrossite!". |
| 2026-10-28 | Vito on Victory Road is the Winstrates' son (their "son"/"grandson" taking the League challenge), says so directly, and is very strong, but not stronger than Wally | Owner-approved lines: intro "If you came through ROUTE 111, you might've met my family. The WINSTRATES. / I'm VITO. VICTOR and VICTORIA are my parents, VIVI's my little sister, and Grandma VICKY taught me everything I know. / Grandma always said I'd be CHAMPION someday. / Every POKéMON on my team carries something from home. / Let's see how you handle the whole WINSTRATE family at once!", loss "No way… The pride of the WINSTRATES, beaten.", after "I'm not going home until I've beaten the LEAGUE. / If you pass through ROUTE 111, tell Grandma I'm still training. / …And don't tell her I lost." ("might've met" because the Winstrate house is optional). Team: the grown-up versions of his family's Pokémon holding their items: Medicham (Black Belt, Pure Power) 48, Swellow (Sharp Beak, Guts), Exploud (Silk Scarf, Scrappy), Roserade (Miracle Seed, Technician), Azumarill (Sitrus, Huge Power) 47, Camerupt (Charcoal, Solid Rock) 46; perfect IVs, full EVs, smart AI, no Mega. Below Wally's Victory Road team (50-53) and the Elite Four (51+). Replaced the old "five siblings" lines. |
| 2026-10-29 | Choose how many drinks to buy from the Lilycove Dept. Store rooftop vending machine | After picking a drink, a quantity window (like the Mart: Up/Down ±1, Left/Right ±10, A buy, B cancel) shows the amount and total price, up to 99 or what you can afford / carry (`src/wally_vending.c`, specials `WallyJourney_VendingChooseQuantity` / `WallyJourney_VendingBuy`). Prices unchanged (200 / 300 / 350); the 1-in-64 bonus can still drop once per purchase. Build-passed, not emulator-checked. |
| 2026-10-29 | Don't need the Linking Cord item | Removed from the Lilycove Dept. Store 2F stock; it's now sold/given nowhere (supersedes the 2026-10-17 renewable-items line). The Lv 38 replacements for Linking Cord evolutions stay. |
| 2026-10-29 | Don't need the Hyper Trainer NPC | Removed from the Lilycove Pokémon Center (last object, no scripts referred to it). Bottle Caps keep their Bag USE (2026-10-27); the old `WallyJourney_EventScript_HyperTrainer` script is now unused. |
| 2026-10-29 | The Flame/Toxic Orb ash researcher in Fallarbor "pops into place" as you walk into town | He stood at (17,10), 3 tiles from the Route 113 border; a town's people load only once you step into it, so he appeared on screen from Route 113. Moved to (11,10), off screen from both connections. |
| 2026-10-29 | Itemfinder says it's "shaking wildly" with nothing there, mostly in tall grass | Bug: `ItemfinderCheckForHiddenItems` also read the result from the player's field effect sprite (meant for the ORAS Dowsing Machine, which is off). In tall grass that sprite is the grass rustle, whose data looked like "found at distance 0". Now reads only the result for the active mode. Build-passed. |
| 2026-10-29 | Capture bonuses never cap out (they stopped growing at 31 caught) | Every 10 more caught keeps adding at the 21-30 → 31 pace: +4 shiny rolls, +x0.5 table weight, +1 perfect IV (max 6). 41: 15 rolls / 5 IVs / x2.5; 51: 19 / 6 / x3; 100: 35 / 6 / x5. The per-species count is still stored up to 255 (x13, 99 rolls). |
| 2026-10-29 | Winter: snow on every route (it "disappeared" on most routes) | Owner choice: all outdoor maps get snow-covered ground and frosted foliage in winter, and winter rain/fog falls as snow (supersedes "snow only where geography fits" in Living Hoenn for winter). The desert stays dry (snowy ground, no snowfall). |
| 2026-10-29 | DexNav: can't find the 3rd rare on Route 112 | Checked: Route 112's rare visitors are Chimchar 1%, Charmander 1% and Hisuian Growlithe 0.5%; all three roll correctly. The missing one is almost certainly Hisuian Growlithe (about 1 in 200 grass encounters). Emulator-verified: real Route 112 grass encounters on all three time-of-day tables gave Hisuian Growlithe at ~0.5% (62 in 12,500 across runs), Chimchar and Charmander ~1% (`test/wally_route112_rares.c`). No change to the odds. |
| 2026-10-29 | Trainer card back: total wild encounters instead of the signature, shiny encounters, and which shinies you've met | Own card (not link cards): the top band shows WILD ENCOUNTERS (game stat WILD_BATTLES), row 2 SHINY ENCOUNTERS (new game stat 53, `GAME_STAT_WJ_SHINY_ENCOUNTERS`), and below it icons of every shiny species met (new save field `wjShinySeen`, by National Dex number), 6 at a time, turning every 2 seconds when there are more. Link-trade / Pokéblock rows are hidden on your own card to make room. Counted from this update on. Build-passed. |
| 2026-10-29 | Can't knock out a shiny, but it can knock itself out | Wild battles only: attacks from anything but the shiny itself (OHKO moves included) and end-of-turn damage (poison, burn, weather, Leech Seed, binding, Curse, Salt Cure, Perish Song…) leave it at 1 HP. Its own recoil, Explosion, Life Orb, confusion hits and Struggle can still faint it. Emulator tests: `test/battle/wally_shiny_protection.c` (5 pass). Note: with no-run + no-KO, a player with no Poké Balls can only end the battle by the shiny fainting itself or losing. |
| 2026-10-29 | Nuzlocke option in Options | NUZLOCKE ON/OFF (default OFF, `FLAG_WALLY_NUZLOCKE`). Owner picked: first encounter only (per region map section, so a cave's floors are one area; only random wild battles count, scripted/static/legendary battles are free), dupes clause (species already caught in the Pokédex can't be caught and don't use up the area), fainted = gone (stays at 0 HP: Pokémon Center, PC, Revive, Max Revive, Revival Herb and Sacred Ash don't work on it; implemented as "never healed" rather than a locked box so the party can never be emptied), forced nicknames (naming screen opens after every catch). Added: shiny clause (shinies always catchable, never use up an area). A whole-party faint ends the run: the option switches itself OFF and the normal heal happens. Save field `wjNuzlockeAreas`. Tests: `test/wally_options.c`. |
| 2026-10-29 | Level cap option in Options | LEVEL CAP ON/OFF (default OFF, `FLAG_WALLY_LEVEL_CAP`). Owner picked: cap = the next Gym Leader's ace, no EXP at or over the cap. Uses the engine's hard cap (`B_EXP_CAP_TYPE EXP_CAP_HARD`, `src/caps.c`): Roxanne 15, Brawly 19, Wattson 25, Flannery 32, Norman 33, Winona 38, Tate & Liza 45, Juan 46, then Sidney 53, Phoebe 54, Glacia 55, Drake 56, Champion Wally 65, none after the Hall of Fame. Rare Candies / EXP Candies also stop at the cap. OFF = no cap. Tests: `test/wally_options.c`, level-cap battle tests. |
| 2026-10-29 | Vito (the Winstrates' son) as a champion title-defense challenger whose team scales | Added to the random pool from the 5th defense on (now 16 challengers). Same trainer as Victory Road (`TRAINER_VITO`); in the Champion's Room only, his team is raised so his ace matches the player's highest-level party Pokémon (never below 48), keeping the gaps in his team. His Victory Road battle and its beaten status are unchanged. Intro / loss / after lines owner-approved 2026-10-29. Build-passed, not emulator-checked. |
| 2026-10-29 | With no Poké Balls left you can run from a wild shiny | `WallyJourney_NoRunFromShiny` returns FALSE when the Poké Ball pocket is empty, so Run, escape items and Roar/Whirlwind/Teleport work again. Fixes the stuck battle (no catch, no run, no knock out). Test: `test/wally_options.c`. |
| 2026-10-29 | Make Hisuian Growlithe on Route 112 as common as Chimchar and Charmander | Rare visitor raised from 0.5% to 1% (`src/data/wally_rare_visitors.h` and `tools/wally_spawn_redesign.py`). Emulator: 40 Hisuian Growlithe, 44 Chimchar, 55 Charmander in 4,500 Route 112 grass encounters. Encounter, elusive-species and obtainability validators pass. |
| 2026-10-30 | Mt. Pyre team-up: two Aqua grunts stand side by side, talking to them brings Wally over; fix "pick 3" not being used and the party getting a cloned Pokémon after | Grunts 1 and 2 now stand at (23,17)/(24,17) facing down (no sight); talking to either (or stepping into the gap at 22,17, where a grunt spots you) plays their existing intro line, then Wally walks up. The y=22 walk-in triggers are gone. Root cause of the party bug: `AreMultiPartiesFullTeams` read `gBattleTypeFlags` before the multi battle had set them, so it said "full teams", the party was never cut to the 3 picked, and the after-battle restore wrote slot 1 over a picked slot. Fixed the check (uses the stored trainer IDs; wild multi still counts as full), and both grunts are `Multi Party: Half`. Same fix applies to Steven's Space Center multi battle. Wally's line "There are two of them up ahead." now reads "And look, two of them, right in front of us." (owner-approved). Emulator: picked Zigzagoon/Pikachu/Mudkip, the battle sent Zigzagoon and showed those three; after winning the party was all six in the original order, Zigzagoon's damage kept, no clone. Cancel path and the gap trigger also checked. |
| 2026-10-30 | Make Wally harder from Fiery Path to the Champion battle (a buddy nearly beat him on Route 112) | Fiery Path, Route 112, Route 118, Lilycove, Mossdeep, Sootopolis, Victory Road (4-mon) and the Champion battle: every Pokémon +2 levels; AI now also Omniscient, Ace Pokémon, Predict Switch / Incoming Mon / Move, Weigh Ability Prediction; more healing items (Fiery Path 2 Hyper Potions, Route 112 3 Hyper Potions, 118 2 Full Restores, Lilycove and Mossdeep 3, Victory Road 2, Champion 4). Fiery Path gains Corphish (Eviolite, Adaptability) and Route 112 gains Crawdaunt (Scope Lens, Adaptability), so both are 5 Pokémon. Lombre gets Swift Swim for its Rain Dance. Victory Road stays 4 Pokémon to match "Four POKéMON. Half my strength." Mt. Pyre partner Wally unchanged. Emulator: Route 112 battle starts with the new team, AI runs. |
| 2026-10-30 | Add CAMERON to the title-defense pool: Umbreon (ace), Gliscor @ Toxic Orb, Primarina, shiny Arcanine, Copperajah (Sheer Force), Dragapult | `TRAINER_CAMERON_CHALLENGER` (866), Pkmn Trainer class, Cooltrainer pic/overworld; random draw is now 0-16 with 16 = Cameron (15 is Vito). Lv75-77, perfect IVs/EVs: Arcanine (shiny, Choice Band, Intimidate), Gliscor (Toxic Orb, Poison Heal), Primarina (Throat Spray, Liquid Voice), Copperajah (Life Orb, Sheer Force), Dragapult (Focus Sash), Umbreon ace (Leftovers). No Mega. Intro/defeat/after lines owner-approved. |
| 2026-10-30 | Treston's championship team: shiny Cofagrigus instead of Dusknoir | First Treston team (the only one with Dusknoir): Cofagrigus Lv74, shiny, Mummy, Bold, Leftovers, Shadow Ball / Body Press / Will-O-Wisp / Iron Defense. |
| 2026-10-30 | No debug menu in game; buddy was editing his Pokémon's stats | All debug menus (overworld R+Start, battle Select, summary sprite viewer) set to FALSE in every build, not just release. Checked the 0.8.5 release ROM: R+Start opens the normal menu and the battle Select handler has no debug branch, so the menu he saw is not in 0.8.x release builds (likely an older test build). On Continue, every party Pokémon's stats are recomputed from species, level, nature, IVs and EVs (IVs capped 31, EVs 252/510, bad move IDs cleared), which undoes any HP/stat edits; legit Pokémon come out unchanged. Moves or held items swapped by such a menu can't be told apart from legit ones without his save. |
| 2026-10-30 | Title-defense challengers: TRESTON first, then CAMERON | New `FLAG_WALLY_BEAT_CAMERON` (0x40, was unused). After TRESTON's first title defense, the next one is always CAMERON; like TRESTON, that first win doesn't move the Wally/Wallace/Steven ladder on. After that he's #16 in the random draw with a second intro line ("Back again, CHAMPION. I've been training since last time. Let's go!", pending owner OK). Emulator: with TRESTON beaten, entering the Champion's room brought CAMERON with the shiny Arcanine lead. |
| 2026-10-30 | Outfit menu: change protagonist and colours whenever you want (owner wants to be the Gen 5 guy) | New key item OUTFIT CASE (ITEM 875; given at new game and on Continue for old saves; usable from the Bag or Select). Menu on the overworld with your own sprite as the live preview: 20 protagonists (Brendan, May, Red, Leaf, Ethan, Lyra, Lucas, Dawn, Hilbert, Hilda, Nate, Rosa, Calem, Serena, Elio, Selene, Victor, Gloria, Florian, Juliana), skin tone (6), colour 1 / colour 2 (23 each, recolouring the outfit's layers the way Emerald Rogue does). Changes the overworld sprite in every state but diving, the battle back sprite and the trainer card; save data in SaveBlock3 (5 bytes). Sprites/palettes from Emerald Rogue (Pokabbie and artists), credited in docs/WALLY_OUTFITS.md; missing Emerald actions are built from Brendan/May frames with the outfit's head. 8 outfits have no back sprite in Rogue and use Brendan's/May's in battle. Treston's title-defense sprite now uses the rival Brendan sprite so a male player's outfit doesn't change him. Emulator: menu opens from the Bag, Hilbert + orange/cyan shows live on the map, on the Acro Bike in all directions, in battle (back sprite) and on the trainer card. Not yet checked in-game: surfing and fishing frames (checked as images only). |
| 2026-10-30 | Outfits: check everything not yet checked, and no patchwork sprites | Owner picked: keep only outfits with real sprites for every action, and Claude hand-makes Hilbert's missing sheets with owner approval one at a time. Outfits are now Brendan, May, Red, Leaf, Hilbert (the 15 with walking-only art in Emerald Rogue are removed). Approved: Hilbert running (his walking frames leaned 1px), surfing (his seated art + standing frame for hop on/off), bikes (his seated art on the bike, legs in his trousers), fishing / field move / watering / decorating (his standing art holding the rod / Poke Ball / Wailmer Pail / decoration); Red and Leaf watering and decorating made the same way. 0.8.7 saves keep Brendan/May/Red/Leaf/Hilbert; any other choice goes back to the gender default. Emulator, all in game: menu cycles the 5; Hilbert surfing in 4 directions, fishing from the water, Acro Bike in 4 directions + wheelie, Surf field-move pose, watering a Cheri, decorating (placing a doll from the bedroom PC), battle back, trainer card; Red and Leaf surfing, fishing, Mach Bike, trainer card, battle back. |
| **Admins Tabitha ×3 and Matt are important trainers, below Maxie/Archie** | build-passed | Owner: "hard too but not as hard as Maxie or Archie". All four now use Smart Mon Choices AI and their ace holds a Sitrus Berry (Zangoose for Tabitha, Huntail for Matt); each Tabitha fight carries a Super Potion (Matt already had one). They stay below the bosses: one healing item instead of two, no PP Stall Prevention, and fewer and lower-level Pokémon than the matching Maxie/Archie fight. Teams, perfect IVs and spreads are unchanged |
| 2026-11-02 | Important trainers scale at the first encounter, then lock; minimum teams from the expected full-clear level | `tools/important_trainer_levels.py` simulates beating every reachable trainer in story order plus 4 wild battles per map (EXP ALL, real EXP formula) and writes `src/data/wj_trainer_scaling.h`. At the first battle the team's ace becomes max(minimum, player's highest party level + margin) and is saved in SaveBlock3 (`wjScaleLock`), so retries after a loss use the same levels. Margins (owner): Gyms +2, May/Brendan +1, admins Tabitha/Matt/Shelly +1, Elite Four +3, Wally +4, Winstrates +2, Vito (Victory Road) +2; Maxie/Archie +2 (not given by owner; kept above admins). Minimum = expected highest level + margin. Teams only go up, keep their level gaps, and evolve at their evolution level (single stone/trade/friendship evolutions at the 20/36 stand-ins used by rematches). Wally's Mauville fight is not scaled (beginner Ralts story beat). Gym rematch growth (`sLeaderAce`) now uses the new first-fight minimums. Emulator: Roxanne vs a Lv10 player = 16/15/18 (min 18); vs Lv40 = Armaldo 40 / Lileep 39 / Probopass 42; Vito vs Lv95 = ace 97; lock byte saved (18). Also fixed `exp_curve_sim.py` counting Gym rematch tiers as first fights |
| 2026-11-02 | Maxie and Archie Mega Evolve when appropriate | Camerupt @ Cameruptite (Maxie, Magma Hideout and Space Center), Sharpedo @ Sharpedonite (Archie, Seafloor Cavern). They may Mega Evolve only once the player has the Mega Bracelet (after Norman); Maxie at Mt. Chimney has no stone |
| 2026-11-02 | Catch bonus shiny, IV and Hidden Ability odds slightly lower | Extra shiny rolls per 10 caught now 2/5/8/11/14/17… (+3 per tier; were 3/7/11/15/19, +4). Perfect IVs: 6-20 caught 1, 21-30 2, 31-40 3, 41-50 4, 51-60 5, 61+ 6 (were one more per tier, 6 at 51). Hidden Ability: 5% + 1% per two caught (was +1% per catch). Encounter weight unchanged. 100 caught: 26 rolls (was 35) |
| 2026-11-02 | A way to check the catch bonus counter | Pokédex STATS page shows CAUGHT: N under GROW (the per-species count every catch bonus grows with); window made one row taller. Emulator: Treecko with 23 caught shows CAUGHT: 23; second STATS page unaffected |
| 2026-11-02 | L runs from battle | On the battle action menu, L does what choosing RUN does (trainer battles still refuse). Not in the L=A button mode. R is still the last-used Ball. Emulator: wild Cutiefly, L → run attempt |
| 2026-11-02 | Ability Patches around the region instead of Ability Capsules; the patch picks any ability | Using an Ability Patch now lists the Pokémon's other abilities (regular and Hidden, no duplicates, current one left out) and sets the one chosen; B cancels without using it. Bag text: "Lets a Pokémon switch to any of its Abilities." The 8 hidden capsules (Granite Cave B2F, Fiery Path, Abandoned Ship, New Mauville, Mt. Pyre 5F, Shoal Cave, Seafloor Cavern, Victory Road 1F), the Birch aide's 50-caught reward and the Master-rank contest prize are now Ability Patches (flag names unchanged). Capsules already in the Bag still work as before. Emulator: Shroomish (Effect Spore) → list Poison Heal / Quick Feet → Quick Feet, one patch used. Frontier Training Goods shop still sells the capsule (pending owner) |
| 2026-11-02 | Steven gives all three starter Mega Stones; saves past that get them | Both gift scenes (Petalburg Gym and Wally's house) give Sceptilite, Blazikenite and Swampertite, skipping any already in the Bag. Owner-approved lines: "I found three, one for each POKéMON / a HOENN TRAINER can start with. / Take them all." and "Have your first partner hold its stone once it's fully evolved." `FLAG_WALLY_ALL_STARTER_STONES` (0x41) set by the scenes; on loading a save that already has the Mega Bracelet and not the flag, the missing stones (not in the Bag and not held by a party Pokémon) are added once, silently. Emulator: Wally's house scene shows the new lines and gives all three |
| 2026-11-02 | Z-Moves not busted | Review: Z-Moves already matched the official games (once per battle, matching crystal held, Z-Power Ring after badge 6, no trainer holds a crystal, a Mega-Evolved Pokémon can't use one, Options toggle). Owner picked weaker Z-Moves: damaging Z-Move power is now 3/4 (180 → 135, 200 → 150; also the "Power:" shown in battle). Status Z-Moves unchanged |
| 2026-11-02 | Frontier Training Goods sells Ability Patches | The postgame shop sells the Ability Patch (₽250,000, Gen 9 price) instead of the Ability Capsule; owner-approved line "Mints, patches, caps…" |
| 2026-11-02 | Outfits without real battle backs stay hidden | Nate, Rosa, Elio, Selene, Victor, Gloria, Florian and Juliana are skipped by the Outfit Case (12 offered: Brendan, May, Red, Leaf, Hilbert, Ethan, Lyra, Lucas, Dawn, Hilda, Calem, Serena); a save wearing one goes back to Brendan/May on load. Emulator: cycling the case shows the 12 in a loop. Release 0.8.9 |
| 2026-11-02 | Catch bonus perfect IVs slower still | Owner: still too many too fast. Now 0 below 11 caught, then 1 at 11-30, 2 at 31-50, 3 at 51-70, 4 at 71-90, 5 at 91-110, all 6 at 111+ (was 1 at 6-20 and +1 per 10). Shiny rolls, Hidden Ability odds and encounter weight unchanged from the earlier pass. Release 0.8.10 |
| 2026-11-03 | Wally's whole team at +4, not just his ace | Owner: a buddy with a ~Lv39 team out-levelled Wally on Route 118. Every scaled Wally fight (Fiery Path → Champion; not Mauville) now applies the minimum and the +4 margin to his LOWEST Pokémon, so his whole team is at least the player's highest level + 4 and his ace keeps its lead. Minimums recomputed the same way (`byLowest` in `src/data/wj_trainer_scaling.h`). Emulator, Route 118: Lv39 player → 43/43/43/44/46; Lv50 → 54/54/54/55/57; Lv20 → 42/42/42/43/45 (was 40/40/40/41/43 for Lv39). Locks saved by 0.8.9/0.8.10 for Wally are read as his lowest level (slightly harder). New `tools/check_scaling_save.py` reads a .sav and lists each important fight's locked level (or says the save never ran scaling, e.g. 0.8.8); checked against a save written in game. Release 0.8.11 |
| 2026-11-03 | Party screen like Emerald Imperium's, in Emerald green | Imperium's source isn't public; its credits name Archie's Gen 5-style party menu, which is TeamAquasHideout/pokeemerald branch `gen5ish_party_menu` (TheXaman's party menu with a Gen 5 reskin, commits 52c9b48 + 3d55a9c). Its bg.bin and palette match Imperium's ROM byte for byte. Ported to the expansion party menu: six equal boxes in two columns, grid cursor (up/down by two, left/right in a row), new window/sprite positions, slide-out switch animation, item icon moved off the level. Only the normal (single) layout changes; doubles/multi keep their layout with the new tiles. Recolour: the blue box and button colours are hue-shifted to Emerald green (palette only, no redrawn tiles); the male ♂ stays blue. Emulator: field party screen, cursor in all four directions, switching two Pokémon (slide animation), Bag from the party menu. Credit: Archie (TeamAquasHideout), TheXaman |
| 2026-11-03 | Summary screen like Emerald Imperium's, in Emerald green | Imperium's summary is RavePossum's Gen 5 (Black/White) summary screen (their credits; the same code is in Imperium's public source, ei-showdown/emerald-imperium `release`, `src/bw_summary_screen.c`). Ported from RavePossum's upstream branch `bw_summary_screen_expansion` (expansion 1.14), only the feature diff: new `src/bw_summary_screen.c`, `include/bw_summary_screen.h`, `graphics/summary_screen/bw/`, `graphics/types_bw/`, its font entry in `src/text.c`, shadow-anim hook in `src/pokemon.c`. Instead of editing every caller, `ShowPokemonSummaryScreen` / `ShowSelectMovePokemonSummaryScreen` hand over to the BW screen. Fixed for our newer expansion (stat data names, PP colour helper, Pokérus cured icon, ball sprites, move relearner check uses all relearn lists like our old screen). Settings: owner's stat colours kept (stat a nature raises green with ↑, lowered stat red with ↓, same green as the old screen), all-caps text like the rest of the game, IVs/EVs shown as numbers (A on the Skills page, like before), START opens the move relearner on move pages, Rename from the Info page. Recolour: teal accents and the dark grey panels/grid are Emerald greens (palette only); text colours, ♂/♀ blue/red and nature red/blue unchanged. Emulator: field party → summary, all pages, IV/EV toggle, next Pokémon, nature colours/arrows on six Pokémon, PC (Deposit → Summary, next Pokémon, back to the box), wild battle (Pokémon → Summary → back), START → relearner → forget-a-move screen → move replaced. Not checked: an Egg's page. Credit: RavePossum. Party menu + summary screen go out in release 0.8.12 |
| 2026-11-03 | Black/White battle screen in Emerald green + dynamic move descriptions (big update, part 1) | Owner picked mudskip's BW Battle UI (feature/bwBattleUI, synced to expansion master of 2026-05-15) and Flash1Lucky's dynamic move descriptions. BW UI ported as its feature diff only (new `src/bw_battle_ui.c`, `include/bw_battle_ui.h`, `include/config/bw_battle_ui.h`, `graphics/battle_interface/bw/`, fonts); hand-merged where our battle code differs (move-selection D-pad blocks, effectiveness symbol helper uses our `DamageContext`, healthbox gfx copy, healthbox loader hook, `AddTextPrinterParameterized6` added to menu.c). Owner-approved colours: text box and button bar dark Emerald green, cursor green; FIGHT/BAG/POKéMON/RUN colours and move type colours unchanged. Dynamic descriptions merged into our move-info box (L): real power/accuracy after ability/item/stat stages, green when raised, grey when lowered (Knock Off, Brine, Low Kick keep base power). Emulator: wild battle intro, action menu, move menu, L info, party from battle; Wartortle + Mystic Water shows Aqua Tail 90 → 108 in green. Not yet checked: doubles, trainer battles, Mega/Z triggers, Safari. Test framework: test parties now get their level-up moves |
| 2026-11-03 | Sword/Shield message box (big update, part 2) | montmoguri `swsh_message_box` (expansion 1.17.0, ours 1.17.2) ported as its feature diff: rounded white dialogue box, name tag, new down arrow, menu frame tweaks. Name tag recoloured dark Emerald green. Emulator: Winona's dialogue with name tag, start menu, gym battle start (battle text box is the BW one, unaffected) |
| 2026-11-03 | Sword/Shield PC storage (big update, part 3) | montmoguri `swsh_storage_system` (expansion 1.17.0) ported as its feature diff (new `src/swsh_storage_system.c`, shared `swsh_utils`/`comfy_anim`/`swsh_graphics`, art under `graphics/pokemon_storage/swsh`). Lime accents shifted to Emerald green (Bug wallpaper keeps its own green). Summary from the PC opens our BW summary and returns to the box. Emulator: Oldale PC → Deposit → Summary → back |
| 2026-11-03 | Sword/Shield bag (big update, part 4) | montmoguri `swsh_bag_menu` (expansion 1.17.0) ported as its feature diff; old bag code kept behind `#if !SWSH_BAG_MENU`. Hooked into our unlimited bag: list buffers, Wally/Old Man tutorial bag and battle pockets use `gWJBag`/WJ pocket sizes; item counts, list positions, swap sentinel, scroll thumb and battle-pocket refs widened to 16 bits (Items pocket holds 600 stacks, the branch assumed ≤255). Yellow/orange recoloured Emerald green. Emulator with the 0.8.8 save: Items list scroll, Poké Balls (113 in one stack), TMs with party icons dimmed for mons that can't learn, Use/Give menu, back to the start menu. Not yet checked: a pocket past 255 stacks, bag in battle, Battle Pyramid bag |
| 2026-11-03 | Better day/night and seasons, battle backgrounds follow the time (big update, part 5) | Owner preferred ShinyDragonHunter's DayNight and BelialClover's seasons. Both are vanilla-pokeemerald branches, so their data/ideas were ported onto our expansion system instead of swapping engines. Day/night: `UpdateTimeOfDay` now uses their 24 hourly tints (sunrise, sunset orange, dusk purple, night blue) blended minute by minute; 10:00–16:59 use the season's daytime look; night swap palettes follow the tint. Lit windows from their night override palettes 20:00–04:59: General palette 5 (gym/large windows) and Petalburg palettes 6/8 (house windows); General palette 1 left out because it also colours ponds and the sea, which their palette turned yellow. Seasons: their hand-made General palettes (slots 1/2/3/5) for summer, autumn and winter; spring and every other tileset keep our SeasonalColor formula; our real-clock season calendar unchanged (theirs had no calendar). Battle backgrounds take the same tint on outdoor maps (Kasen's battle-dns, background only; Pokémon/trainer sprites keep normal colours). Emulator: Petalburg at 05/07/09/12/17/18/19/21 h, four seasons at noon and night, Petalburg houses and gym lit at night with water unlit, Route 102 battle at noon/18 h/22 h |
| 2026-11-03 | All text decapitalized (Emerald Overhaul) | Owner approved the style from a sample. `tools/decap_text.py` rewrote 20,275 text lines in 741 files (`.string` lines in data/, `_()`/`COMPOUND_STRING()` in src/, trainer `Name:` lines): ALL-CAPS words become normal capitals (Pokémon, Pokédex, PokéNav, DexNav, Prof. Birch, Gym Leader, Wally:), words never change, `{placeholders}` untouched, HP/PP/TM/HM/PC/TV/EXP/IV/EV/OK stay caps. BW summary and HGSS Pokédex switched to their decapped modes. Dialogue lint now compares against decapitalized vanilla (10 remaining width warnings are vanilla lines whose wording didn't change; lower case is narrower than caps). Emulator: Winona's dialogue + name tag, gym battle text, party, summary, bag. Labels drawn inside images (summary NAME/TYPE, etc.) stay caps |
| 2026-11-03 | Fixes before 0.9.0 | Decap pass 2: words right after a line break (`\n`) and contractions (DON'T → Don't) are handled; BW battle buttons (FIGHT!/BAG/POKéMON/RUN) stay caps because their font has only capitals; "DON'T TURN OFF THE POWER." → "Don't turn off the power."; NCL/NES/GBA stay caps. Sword/Shield bag in battle ran out of memory with a big bag (21 KB name buffer for 600-stack Items pocket): the name buffer is now sized to the pocket on screen and battle-pocket refs packed in 16 bits. Emulator: Bag in battle with a stuffed Items pocket, Poké Ball catch, save Yes/No |
| 2026-11-03 | Smaller ports in Emerald Overhaul (credited late) | Unique 4×/¼× hit sounds (SolemnStormcloud); pond/puddle ripples on maps without their own step callback (OriginalGRE); rayrobdod's battle transition library, Regirock/Regice/Registeel use the ORAS ones; mid-battle evolution (shachar700/Zetraphes) keeps stat stages and effects, B cancels for the rest of that battle. All checked in the emulator before 0.9.0. These were in 0.9.0 but were missing from CREDITS.md until now |
| 2026-11-04 | New start menu (Vol's, HGSS-style) with DexNav | Owner picked Vol's menu and said DexNav must stay. No DexNav icon art exists, so the Pokédex icon now asks "Pokédex / DexNav" (DexNav refuses with a buzz on maps without wild Pokémon, same rule as before). The Battle Pike, Battle Pyramid, link rooms and the multi partner room keep the old menu because they need its Retire / Pyramid Bag / link entries. Menu bars recoloured Emerald green (owner picked option A from a mockup). Fixed a crash: the weekday on the clock indexed outside its table when the system clock was earlier than the save's start date. Emulator: owner's 0.8.8 save (Pokédex opens and returns, DexNav refuses in Fortree Gym), Route 102 test (DexNav opens and returns) |
| 2026-11-04 | Stat Points (EV allocator) | Owner approved: Pokémon no longer get EVs from battles. Each level is worth 10 points (max 510, reached at Lv51) to spend in Party → Stat Points; the screen is recoloured green and titled "Stat Points". Approved lines: "{name} grew to Lv. X! / It also gained some EVs!" and Rare Candy "{name} was elevated to Lv. X and got some EVs." Owner chose that these only show when points were really gained (up to Lv51); past that the normal level-up lines show. Fixes to the port: "-10" also ran "+1" (missing break); a Pokémon already holding more EVs than its level allows showed ~65,000 free points. Existing EVs are kept and count as spent; vitamins still work and use up points. Emulator: points screen spend + save, battle level-up line at Lv40→41 |
| 2026-11-04 | 0.9.1 sent; 3D battle backgrounds started | Owner asked for the newest build while the 3D backgrounds are unfinished. 0.9.1 = 0.9.0 + Vol's start menu with DexNav + Stat Points. 3D backgrounds: game-side hook and converter are in but no backdrops yet (table empty, so every battle uses the stock backgrounds) |
| 2026-11-04 | One-time EV reset for Stat Points | Owner: every Pokémon the player already has goes back to 0 EVs and spends its level's points instead. `WallyJourney_ResetEVsForStatPoints()` runs once on Continue (party, all PC boxes, Day Care), guarded by `FLAG_WALLY_EVS_RESET` (0x42); new games set the flag so vitamins used later are never wiped. Emulator: owner's 0.8.8 save, Lv33 Yamask shows 0 EVs and 330 unspent points |
| 2026-11-04 | "The save menu when saving is kinda glitched" | Reproduced (Start → Save in the Vol start menu): the save info box and the Yes/No box had broken frames (striped sides, thick black bottom). Cause: `Vol_SelectedFunc_Save` loaded the window frame for `sVol_StartMenu->windowIdSaveInfo` right after `Vol_StartMenu_ExitAndClearTilemap` had freed `sVol_StartMenu`, so a garbage window was used. Fix: the exit function now calls `LoadMessageBoxAndBorderGfx()` (also restores BG palettes 14/15 that the menu replaced, for Safari Retire and any box shown right after closing the menu). Emulator-checked before/after; released in 0.9.4. Owner also decided: BW battle buttons stay as they are (no lighter fill). |
| 2026-11-04 | 3D battle backgrounds: first route for owner review (Route 104) | On branch `wip/3d-backdrops` until the owner approves; `wally-journey-development` unchanged. Captured in Emerald 3DS v0.5.0's 3D battle (Azahar core 2126.2, OpenGL via Mesa: the software renderer crashes in `Pica::Texture::LookupTexelInTile`), Pokémon/healthbox pictures blanked (padded to original size), the port's own health boxes and the foe's shadow painted out by copying the same rows from clear ground, converted with `tools/wj3d_backdrop.py` (418 tiles, 3 palettes). Emulator-checked in our ROM: Route 104 wild battles at noon, at night, and in all four seasons; the send-out and battle screens look right. Credit added to CREDITS.md. Waiting for owner approval before more maps. |
| 2026-11-04 | 3D battle backgrounds: Routes 101-104 (owner said "continue" after seeing Route 104) | Merged to `wally-journey-development`, released in 0.9.5. Improved capture: the 3DS port's own health boxes are switched off at the source (renamed `battle/hud.bin` in a copy of the program, GBA boxes/fonts blanked), so only three blank text bars and the foe's shadow are painted out (`tools/wj3d/autoclean.py`). Emulator-checked in our ROM: a wild battle on each of the four routes at summer noon, plus autumn/winter. |
| 2026-11-04 | "Continue the bgs until completion" (owner); also asked to put the clean ROM in the repo | Declined to commit the clean Emerald ROM: the repo is public, so it would publish Nintendo's game; the owner attaches it per session instead (documented). 3D battle backgrounds now on all 27 outdoor maps with wild grass/desert battles (Routes 101-104, 110-121, 123, Petalburg Woods, Jagged Pass, Mt. Pyre outside + summit, all six Safari Zone areas); Route 111's is desert-only. Emulator-checked in our ROM on a sample (Routes 104, 111 desert, 113, 119, Petalburg Woods, Jagged Pass, Safari Zone North; Mt. Pyre summit shows Misty Terrain's background first, by engine design). Released as 0.10.0. |
| 2026-11-04 | 3D battle backgrounds: caves and indoor wild-battle places | 50 maps (all caves with wild battles, Mt. Pyre's inside, New Mauville, Mirage Tower 1F-3F, Sky Pillar). The game's backdrop lookup now also allows the CAVE and BUILDING environments, still only on maps with a captured backdrop. Not covered (stock background): Granite Cave Steven's room, Mirage Tower 4F, Seafloor Cavern rooms 2 and 8. Emulator-checked in our ROM: wild battles in Fiery Path, Granite Cave, Meteor Falls, Mt. Pyre 1F, New Mauville, Shoal Cave ice room, Sky Pillar, Victory Road. Released as 0.11.0. |
| 2026-11-04 | 3D battle backgrounds: surf battles | 50 maps get a water backdrop (`<map>__water` folders, WATER/POND rows). Captured on water spots in both vanilla and our maps; retried Routes 123/128 (no encounter) and Ever Grande (void at the map edge) from interior spots. Skipped the Abandoned Ship hidden-floor corridors (white water in the 3DS port). Tested surf battles on 13 maps in the emulator. Also: the lookup now accepts Gym/Leader/E4/Champion/hideout environments (no rows yet). Released in 0.12.0 |
| 2026-11-04 | 3D battle backgrounds: Gyms, Elite Four, Champion | All 8 Gyms (Lavaridge/Sootopolis basements reuse the 1F backdrop), Sidney, Glacia, Drake and the Champion room, captured by talking to each Leader/E4 member in Emerald 3DS. The lookup accepts the Gym/Leader/E4/Champion environments for maps with a backdrop. Tested in the emulator: Roxanne, a Rustboro Gym trainer, Norman, Tate & Liza (double), Sidney, Champion. Phoebe skipped (the 3DS port freezes in her room). Released in 0.13.0 |
| 2026-11-04 | Found while testing: Norman's battle stopped on an "illegal ability Vital Spirit for Slaking" assertion | Level scaling evolved his Vigoroth and tried to keep Vital Spirit. Now the ability is kept only when the evolution can have it. Released in 0.13.0 |
| 2026-11-04 | "Move on" (after the 3D backgrounds) | Green Pokédex mockup made and sent (branch `wip/dex-green`, not merged until the owner approves). Ditto face sprites (AsparagusEduardo) finished: rebased onto current dev, Cleffa entry already present, art switched to the INCGFX build rule, and limited to real Ditto (other Transform users keep the normal sprite). Tested in the emulator both ways. Released in 0.14.0 |
| 2026-11-04 | "Perfect looks good, add the green Pokédex as it is in the mockup" | Merged `wip/dex-green` unchanged (the 8 HGSS Pokédex palettes). Released in 0.14.1 |
| 2026-11-04 | "Work through those" (the remaining checks) | All checked in the emulator: double battle with the right Pokémon evolving mid-battle, Mega Evolution and Z-Move in a trainer battle, Safari Zone, Bag in battle (and back), Battle Pyramid bag, Items pocket with 300 stacks, Egg summary, Regi transition with/without R, PC menu text. Found and fixed: after a mid-battle evolution the game ran out of memory going back to the battle (the battle anim buffers were never freed). Test framework: scenarios can now run custom setup code ("extra"). Released in 0.14.2 |
| 2026-11-04 | Reports: outfits and Gacha. Owner: "Keep ours, add face icons"; Gacha "Add all 4 as they are" | Outfits: Mudskip's `feature/outfits-system-rhh` is an unlock/shop framework with 2 outfits; ours stays, and the outfit's face will be added to the Town Map, Frontier Pass and Hall of Fame (to do). Gacha (agsmgmaster64): 4 Lottery Machines placed on the Mauville Game Corner's top wall (replacing the 3 plants) with a lady who explains them; Master machine keeps its legendaries. Emulator: Basic and Master machines from the map, bet, ball drop, prize, nickname. Released in 0.15.0 |
| 2026-11-04 | Outfit face icons (owner picked "Keep ours, add face icons") | Town Map (PokéNav and Fly map) and Frontier Pass map show the outfit's head in its chosen colours, cut from its walking sprite; the Hall of Fame shows the outfit's front picture. Emulator: Hilbert with red/blue on both maps. Link battles unchanged (the other player would need our outfit data). Released in 0.15.1 |
| 2026-11-04 | New main menu with mugshot (from the to-do list; owner: "Go ahead") | Archie & Mudskip's main menu ported and recoloured Emerald green: Continue panel with the player's portrait, location, play time, Pokédex count, badges and party icons; New Game and Option buttons. Emulator: Continue, New Game (Birch intro) and Option all work. Portrait is Brendan/May even with an outfit (asked the owner). Released in 0.16.0 |
| 2026-11-04 | Main menu portrait with an outfit: owner picked "Zoomed" | The Continue panel shows the outfit's trainer picture zoomed 2x on head and shoulders, in the outfit's colours; without an outfit the Brendan/May portrait stays. Emulator: Red, Hilbert (two colour sets), Dawn, no outfit. Released in 0.16.1 |
| 2026-11-05 | Fixes from play: shiny Stat Points picture, pixelated 3D grass, black boxes when surfing, "on/off in the options to go back to old graphics" (owner: "Make it all toggle-able"), grass rustle should follow the seasons | Shiny picture, surf black boxes and seasonal grass rustle fixed. Options now has New/Classic for each new graphic (11 rows, see overhaul row 34), all checked in the emulator. 3D tall grass: owner will pick between 3 versions at the end (current one kept for now). Also 19 more 3D backdrops (trainer-only maps). Released in 0.17.0 |
| 2026-11-05 | "Go ahead and start the problem rooms" (owner still deciding on tall grass) | 14 problem maps now have 3D backdrops (overhaul row 35); Mauville City, Space Center 2F and Shoal Cave water keep Emerald's. Before/after PNGs sent. Released in 0.17.1 |
| 2026-11-05 | Tall grass background: "an overlook over the tall grass", seasons must change; owner chose B | Route 119 now uses overlook B (river + Weather Institute); checked spring/summer/autumn/winter in battle. Found and fixed: foggy days turned 3D backdrops into the pink Misty Terrain picture. Released in 0.17.2 |
| 2026-11-05 | "I don't want the old tall grass background to be used at all" | Route 120 (also tall grass, also a zoomed capture) now has its own overlook; Faraway Island tall grass (and Mew) uses the Route 119 overlook. Released in 0.17.3 |
| 2026-11-05 | "Do it in that order" (borrowed backdrops, check untested ones, PokéNav skip + overflow storage, Frontier review) | See overhaul row 38. Released in 0.17.4. Frontier review: findings sent to the owner for a decision |
| 2026-11-05 | Frontier review: owner picked "Modern items + replace vitamins" | Training goods replace vitamins at the BP counter, 6 modern hold items added, vitamin streak prizes replaced. Released in 0.17.5 |
| 2026-11-05 | Bug: learning a move from the Move Relearner / tutor froze | The pick-a-Pokémon PC screen started on an empty box slot (A did nothing); it now starts on the party. Released in 0.17.6 |
| 2026-11-05 | Wally TV scene: "Steven takes you to the TV after Sootopolis after beating Juan" | Already built that way; played through in the emulator (Steven at the Gym door → Juan's house → broadcast → Juan and Steven's lines). Fixed Steven being off-screen at the door. Released in 0.17.8 |
| 2026-11-06 | Party and PC icons should show shiny colours; Pokédex switch between normal and shiny | Both done (overhaul row 42). Pokédex: press Select on an entry. Released in 0.18.0 |
| 2026-11-08 | "Rares are supposed to be included in the encounter bonus you get from catching more" | Rare visitors' chance now scales with the catch bonus like normal encounters (overhaul row 43). Released in 0.18.1 |
| 2026-11-08 | Bug report: game froze when Mudkip learned Rock Throw at Lv9 (in battle) | Not reproduced on 0.18.1. Tried: Mudkip Lv8→9 as the lead (replace a move, decline with B in the move list, then a new battle using Rock Throw); Mudkip leveling from Exp. All while another Pokémon battles; Treecko learning two moves then evolving mid-battle against Roxanne; summary Relearn. All fine. Then the owner sent the player's 0.18.1 save and details: it froze in the move-learn list when moving the cursor down from Tackle to Growl; moving a move to another slot on the summary screen also freezes for them. With that save in mGBA (harness): summary → moves → cursor down through every move, select + swap Tackle/Growl, back out: no freeze. Same code path in battle with a test Mudkip: cursor down onto Growl, no freeze. Player uses mGBA too and the music stops. **Found:** it only happens in the release build (test builds are laid out differently). The BW summary's physical/special/status icon table was indexed 0-2 but expansion's categories are NONE=0, PHYSICAL=1, SPECIAL=2, STATUS=3, so a status move (Growl) read past the table and the sprite animator looped forever (also physical moves showed the special icon, special showed status). Fixed by indexing the table by DAMAGE_CATEGORY_*. Checked on the release build with the player's save: cursor to Growl, swap Tackle/Growl, exit, all fine; icons now right. Released in 0.18.2. Lesson: test freezes on `make release`, not only the test build Test scenarios: `tools/wj_testfw/scenarios/mudkip*.json`, `learn.json`, `evo2.json` |
| 2026-11-08 | Crash "src/sprite.c:453: Out of sprite slots" starting the Twins Gina & Mia double battle (Route 104 bridge below Rustboro) | Cause: in a double battle the ball-opening sparkles (created with the "unchecked" sprite call) took every free slot of the 64; the next health box / party-ball bar uses the checked call and crashed. Reproduced on Route 104 with 6 Pokémon: 64/64 slots used at the send-out. Fix: sparkles are skipped while 16 or fewer slots are free (`CreateBallParticleSprite`, `CountFreeSprites`); peak is now 48. Battle start screenshots unchanged. Released in 0.18.3. Test scenario `tools/wj_testfw/scenarios/twins.json`; the harness has an `spr ADDR` command that prints sprites in use |
| 2026-11-08 | Shiny Pokémon icons in the bag (party panel beside the item list) | The bag copies each icon palette into its own per-slot palette (for dimming), so it skipped the shiny palette. `WJ_BuildShinyIconPalette` (pokemon_icon.c) now builds the shiny icon colours into a buffer; `BagMenu_LoadPanelMonIconPalette` uses it for shiny, non-egg party members (dimming still applies). Released in 0.18.4 |
| 2026-11-08 | Z-Move button showed over "grew to Lv. X!" after levelling up in battle; level-up banner (bench Pokémon levelling with Exp. Share) didn't show shiny colours | Z button: in the Gen 5 battle UI the tucked-away trigger sits behind the text box, and the level-up stats window changes layer order so it peeked through. `SpriteCB_GimmickTrigger` (bw_battle_ui.c) now makes it invisible once tucked away; it still slides up while picking a move. Banner: `PutMonIconOnLvlUpBanner` uses `WJ_BuildShinyIconPalette` for shiny Pokémon. Tested: Lv 8 Mudkip with Waterium Z + shiny Torchic, Exp. Share on, Granite Cave. Released in 0.18.5 |
| 2026-11-08 | Catching a shiny: the Pokédex page shown after the catch used normal colours | The caught-Pokémon Pokédex page (HGSS and classic) always loaded the normal palette; it now uses the shiny one when the catch is shiny. The nickname screen's icon is shiny too (it finds the matching Pokémon by species + personality in the enemy/player party). Tested with a forced-shiny test build: Master Ball on a wild Zubat in Granite Cave. Released in 0.18.6 |
| 2026-11-08 | 3D backgrounds: blocky "pixelation" when the screen flashes (ball opening on a catch) | Cause: the ball-open white flash fades the background with a fixed palette mask of 1-3 (`LaunchBallFadeMonTask(..., 14, ...)` in pokeball.c / battle_anim_throw.c); 3D backdrops also use BG palette 4, so those tiles stayed in colour while the rest went white. Fix: `LaunchBallFadeMonTask` adds palette 4 when `WJ3D_IsBackdropShown()`. Emulator: Route 102 catch before/after, flash is now even. Released in 0.18.7. Test fw: `"almost"` scenarios also get 20 Poké Balls; `ball.json` uses it |
| 2026-11-08 | Gabby & Ty were farmed for money and EXP; owner wants them scaled, rebattlable, and less rewarding | `WallyJourney_ScaleReporterParty` (wally_journey.c, called from `CreateNPCTrainerParty`): party level = the player's top level (+0), evolves to match, 31 IVs, set natures/EVs/abilities/moves (Magnemite line: Thunderbolt/Flash Cannon/Volt Switch/Protect, Modest, Sturdy; Whismur line: Hyper Voice/Fire Blast/Focus Blast/Protect, Modest, Scrappy). EXP x1/4. Money = 20 x their level (half of 40 x level; Amulet Coin still doubles). After the 3rd route (battleNum >= 3) they stay on Route 111 for good and talking to them always starts a battle (`cleartrainerflag TRAINER_GABBY_AND_TY_6`). No post-battle interview any more (their TV show no longer gets new episodes); the party is silently healed after each battle. Owner-approved line changes: "Let's get this interview." -> "Let's get this on film.", "Okay, cue interview!" -> "Okay, roll camera!". Poké Ball price 200 -> 150. Emulator (rep.json): Lv60 Magnezone/Exploud vs Lv60 player, won ₽1200, HP 108/190 -> 190/190 after, immediate rematch. Released in 0.18.8 |
| 2026-11-08 | Check every kind of screen flash with 3D backgrounds | Audit: battle background flashes go through `GetBattlePalettesMask` (includes palette 4 when a 3D backdrop is shown) or the two patched spots (battle_anim_normal, ball-open fade); hardware brightness fades are whole-screen. Emulator runs of Flash, Haze, Hyper Beam, Draco Meteor, Trick Room, snow and the Poké Ball flash: no blocky tiles. No change needed. Scenarios fxA-D.json |
| 2026-11-08 | Mass release in the PC, like the newer games | SwSh PC (swsh_storage_system.c): pick up a group with the green multi-select cursor, then press Start. The group is put down where it is (must fit) and the PC asks "Release the selected Pokémon?" (default No). Yes releases them all except Eggs, the last Pokémon that knows a protected move (same list as single release: Surf, Dive; Strength/Rock Smash in the League) and any whose held item doesn't fit in the bag; held items go to the bag. Owner-approved lines: "Release the selected Pokémon?", "Released N Pokémon. Bye-bye!", "Some couldn't be released." Emulator (mrel.json, Oldale PC): 12 in Box 1 incl. an Egg and the only Surf Marill -> "Released 10", Egg and Marill stayed. Unlimited boxes: not possible (128 KB save chip is full: storage uses 33,744 of 35,712 bytes, one box = 2,400). Owner chose to keep 14 boxes rather than drop Hall of Fame / Trainer Hill / recorded battles for ~4 more. Released in 0.18.9 |
| 2026-11-08 | Battle menu: FIGHT! was red over green (the green came from recolouring the red line, palette index 2), owner thinks red and green clash | FIGHT! now bright green (index 11) over emerald (index 2); POKéMON now red (index 4, the old FIGHT! red, solid: a second red would need palette index 6, which is the battle prompt text). Owner picked B from three emulator mock-ups. Released in 0.18.10 |
| 2026-11-08 | Gabby & Ty tuning | Now 2 levels below the player's highest level (still never below their own team level), 28 IVs in every stat (was 31), Protect removed (3 moves each). Emulator: Lv58 Magnezone/Exploud against a Lv60 player. Released in 0.18.10 |
| 2026-11-08 | Gabby & Ty: give them a 4th move again, nothing that stalls | 4th slot is an attack: Magnezone line Tri Attack, Exploud line Ice Beam (both on their learnsets). Released in 0.18.11 |
| 2026-11-08 | Gabby & Ty: IVs 20, money back to 100% (still scales with level) | IVs 20 in every stat; money 40 x their level again. Emulator: Lv58 team paid ₽2,320 (40 x 58). Released in 0.18.12 |
| 2026-11-09 | Gacha machines: cover the player's sprite; can't be used (no price shown, wager stuck at 0000); want hold-to-scroll with Left/Right = 10 | Map: the machines' bottom metatiles (0x264-0x267, Mauville Game Corner tileset) are now COVERED layer, so the player's head draws over the machine base. Gacha screen (game_corner_gacha.c): the wager now starts at the machine's price (Basic 50, Great 250, Ultra 1000, Master 4500; or all your coins if fewer), Up/Down = +/-1 and Right/Left = +/-10, all repeating while held; capped at your coins / 9999. The old per-digit cursor is gone. Emulator (gacha.json): Basic opened at 0050, R R -> 0070, held Up -> 0079, L -> 0069, A pulled a Pokémon. Note: in test builds a magenta column shows at x=4 in the Game Corner; that is the truck's exit-light setmetatile from the test framework's new-game warp, not in the real game. Released in 0.18.13 |
| 2026-11-09 | POKéMON battle button was the only one without a gradient | Palette index 10 (POKéMON's old green, unused elsewhere in the battle UI) is now deep red; POKéMON = light red (4) over deep red (10). Emulator checked. Released in 0.18.13 |
| 2026-11-09 | Wild battles: L to run without pressing A first, and no button presses to finish running | `SetResultWithButtonPress` (text.c): in a wild battle (not trainer/link/recorded/first battle, not L=A mode) L also moves a waiting message on and sets `gWJQuickRun` = 1; the next action choice runs straight away (battle_controller_player.c) and sets it to 2, which makes every battle message move on by itself until the battle ends or the run fails (trapped, shiny rule), then it resets. Emulator (quick.json, Route 102): L on "You encountered a wild Nymble!" -> sent out, weather message, then ran and "You got away safely!" closed by itself, back on the route with no A/B. Note: the send-out and weather animation still play first. Released in 0.18.14 |
| 2026-11-09 | Option to skip the nickname and party questions when catching so the battle ends right away | Options: new "Quick Catch" On/Off row (FLAG_WALLY_QUICK_CATCH 0x43, copied to `gWJQuickCatchOn` at battle start). On: `BattleScript_WJQuickCatch` prints "Gotcha! X was caught!" without waiting for A, still gives catch EXP, fills in the Pokédex without the Pokédex page, no nickname question, no "send to party?" question (`Cmd_givecaughtmon`), no "sent to the PC" message; the Pokémon goes to the party or the PC. Emulator: full party, caught a wild Nymble, battle ended with no presses, the Pokémon was in Box 1. Released in 0.18.14 |
| 2026-11-09 | 3D battle backgrounds look pixelated; can we build them from our own game instead of the 3DS | Tested on Route 102 only (throw-away test builds): own map tilted into perspective, trees stood up, flat grass, soft shadow under each Pokémon, 4 colour sets. Owner asked for the plan to be saved: docs/PROJECT_NEW_3D_BGS.md (estimate 15-25 h; routes + water first). Not started in the real game |
| 2026-11-10 | Continue screen (title main menu) party icons didn't show shiny colours | `CreatePartyMonIcons` (ui_main_menu.c) now calls `WJ_SetIconShiny`; `DestroyMonIcons` releases the shiny palettes. Tested with a saved game holding 4 shiny party members. Released in 0.18.15 |
| 2026-11-11 | Gabby & Ty: scale only off the highest level in the party; give even less EXP (5%) | Removed the floor at the reporters' own team level (team 6 was never below Lv39): now always the player's highest party level minus 2, starting from the first evolution stage and evolving to fit (Magnemite/Magneton/Magnezone, Whismur/Loudred/Exploud). Boxed Pokémon never counted. EXP is 5% of normal (was 25%), at least 1. Emulator (replow.json): party Lv22/Lv18 met Lv20 Magnemite + Loudred (were Lv39 before). Released in 0.18.16 |
| 2026-11-11 | Owner: the minimum level is on purpose (so an under-levelled team can't skip ahead, same as gym leaders and scaling trainers) | Put the reporters' minimum back: highest party level minus 2, but never below their own team level (Lv39 once settled on Route 111). EXP stays at 5%. Emulator (replow.json): Lv22/Lv18 party met Lv39 Magnezone + Loudred. Gym leader / important-trainer scaling was never touched. Released in 0.18.17 |
| 2026-11-11 | Reporters' minimum should be the level a player would have after facing every trainer before them, plus a little wild training, plus the trainer's extra (like gyms +2) | Minimum is now `sWJExpectedTopAtBadge[badges] - 2` (wally_journey.c): the expected highest party level at the latest gym from tools/important_trainer_levels.py ("you top": 5,16,18,23,30,32,37,48,52 for 0-8 badges; the sim beats every trainer and does wild training), minus the reporters' own -2 (they sit 2 below the player). Replaces the fixed team-level floor (Lv39). Level = max(highest party level - 2, that minimum). Emulator (replow3.json): 3 badges, party Lv18/15 -> Lv21 Magnemite + Loudred. EXP stays 5%. Released in 0.18.18 |
| 2026-11-11 | Gym Leaders' lowest Pokémon should be the +2 (whole team at least the player's highest level + 2) | tools/important_trainer_levels.py: first Gym fights (TRAINER_*_1) now byLowest like Wally, regenerated src/data/wj_trainer_scaling.h. The +2 and the minimum apply to the lowest Pokémon; the others keep their lead (Roxanne at a Lv70 player: Lileep->Cradily 72, Anorith->Armaldo 73, Nosepass->Probopass 75). Stronger gyms give a bit more EXP in the sim, so a few later minimums went up by 1 (Route 110 rival 24, Victoria 29, Flannery 33, Shelly WI 38, Winona 40, Wally Lilycove 46, Maxie Hideout 46, Tabitha Space Center 48, Shelly Seafloor 52, ...). Reporter expected-level table synced (31/38/53 at 4/6/8 badges). Emulator (rox70.json): Lv70 Swampert met Lv73 Armaldo. Known gap: first-fight scaling keeps the early moves (Armaldo used Scratch). Released in 0.18.19 |
| 2026-11-12 | PC version: "we can change whatever we want as long as we can import our old GBA .savs"; "we are no longer bound to GBA limits" now that it is a native Windows program | The GBA ROM no longer has to stay byte-identical. Hard rule instead: old GBA/mGBA saves must still load. Visual and wording changes are still shown to the owner first. First use: Route 106 widened 80 -> 90 columns (real forest + cliff north-east of Dewford) on branch `dewford-corner`, waiting for the owner's OK |
| 2026-11-12 | Deluxe queue answers: DLX-1 Lavaridge gym looks good; DLX-2 shiny icons working; DLX-5/DLX-6 "you can choose the wording"; DLX-8 show an example before deciding to implement; DLX-14 "was supposed to be no limit on sprites color and graphics memory" | Recorded in docs/DELUXE_WORK_QUEUE.md. DLX-10 explained to the owner and asked; DLX-14 scope (PC only, GBA hardware has fixed limits) asked |
| 2026-11-12 | DLX-10: "Yes, jump to the move"; DLX-14: no limits on PC ("we have no limitations ... as long as the original .sav files are compatible") | DLX-10 done (both builds). DLX-14 done on PC: 64 sprite palettes, 4096 sprite tiles; GBA keeps hardware limits. Saves untouched |
| 2026-11-12 | DLX-5: 3D Battles "Starts on" | Default On (battle3d=1) kept |
| 2026-11-13 | "Wallysjourney + Project Aria is one game... now that it is a Windows game we are allowed to do whatever we want with no limitations as long as we can import our old saves"; "no need to ever care about any GBA limitations ever again" (also 3DS limits) | No GBA or 3DS limits of any kind (save size, flags, VRAM, budgets...). Only hard rule: old GBA saves import into the PC game; writing GBA saves back is not needed. Recorded in AGENTS.md "NO LIMITS". |
| 2026-11-13 | "We are not making a GBA ROM anymore. The game is now a .exe game. The GitHub should explain that there are no more limitations. Focus on the .exe and not work on the GBA ROM anymore." | README, AGENTS.md, this file, PROJECT_PC_PORT.md and KANTO_TASKS.md say so. No ROM testing, no `.gba` files sent, no ROM-only code kept. `make release` only as the data-generation step of the PC build. Old GBA saves still import |
| 2026-11-13 | "Do not spoil the project aria storyline to me specifically; if you have story questions put them in the GitHub, my friend who is also working on the game will answer them." | AGENTS.md rule "No story spoilers in chat"; questions go to `docs/KANTO_STORY_QUESTIONS.md`, answered there by the story's writer |
| 2026-11-13 | "I noticed in Hoenn that you got lazy with the trainers... they would say a random sentence and then battle... no normal person is gonna say 'Roxanne teaches at the school, battle'... we need to go through every trainer and add different dialogue that makes sense for the world" | Every trainer (Hoenn and Kanto) needs their own believable lines that fit who they are; no fact-then-"battle!" filler. Longer dialogue is fine when it helps. Hoenn trainers = polish lane (owner's friend); Kanto = ARIA lane. |

- 2026-11-14 (owner): music tracks may be MP3 files (task ENG-MP3). Sprites have no colour limit, but keep the same sizes as FireRed/Emerald so they don't stick out (task ENG-SPRITES).

## Brennan's answers to the overnight questions (Project Polish, 2026-11-20 12:27, session 014PwRDj)
Questions are in docs/OVERNIGHT_2026-11-20.md. His words:
- Q2 Route 121 pier stairs: "C, Leave it."
- Q3 Route 121 northern woods: "Round leafy trees".
- Q4 Fortree ferns / Route 120 shrubs: "A, Same style as the current 3D trees: flat cutouts of the original art,
  leaning like the trees."
- Q5 Route 119 walkways lower with posts (rebuild those building models): "Ok to do that".
- Q6 Ever Grande mountain sides: "A, Rebuild the slopes as smooth steps down to the sea, area by area, like the Mt
  Pyre corner."
- Q7 Mossdeep trees in the shallows: "A, Keep it".
- Q8 Route 126 crater floor / red waterline: "no , keep it".
- Q9 Route 108 sea line: "(a) Make Route 108's sea flat, at Route 109's level."
- Q10 Route 121 east (picture docs/brennan/2026-11-20_1227_route121_fence_coast.png): "one of the fences knocked
  over, this needs to be upright. also try fixing the big red box, it shows the ground underneath dirt not covered up
  by sea water and also blue sky showing through."
- Q11 Berry seeds: "make sure the seeds are 3D models sitting in the middle of the dirt as if they would be planted
  naturally."
- Brennan 12:30, on the three extra items: Mt Pyre summit green square on a wall top: "make it rock". Mt Pyre outside
  sea colour (0x0A1, lighter): "its fine". Wider background reach (BELT_RADIUS 64) speed: "i will let you know if it
  slows down or not." Next: "work on route 122 and slateport after fixing the above questions from last night."
- Brennan 2026-11-20 16:11 (Route 120 shrubs picture `docs/brennan/2026-11-20_1611_route120_shrubs.png`): the two red
  boxes are the wide shrubs to make 3D. Route 119 walkways (Q5) = "long thin grey/white rails over the river".
- Brennan 2026-11-20 16:19: railing (Q10 fence) "looks good, close"; Route 108 "good, close"; summit square "looks better,
  close"; Ever Grande east "looks good", west still needs fixing (`docs/brennan/2026-11-20_1619_evergrande_west.png`, red
  box: the notch by the flower ledge); Fortree palms "much better, close"; Route 121 north woods "still has many
  overlapping trees ... they should be standalone trees making up a forest"; berries "much better, just make sure this
  rule applies to all other berries in the region"; Route 121/Lilycove coast (`docs/brennan/2026-11-20_1619_lilycove_coast.png`):
  "still blue sky showing and the black squares on the bottom of rocks, as well as 2 random tops of trees that need to be
  removed".
- Brennan 16:11: Route 120 shrubs picture `docs/brennan/2026-11-20_1611_route120_shrubs.png` (two red boxes: the wide
  flat shrubs, Fortree tileset 281-283 over 270-272). Route 119 walkways (Q5) = "long thin grey/white rails over the
  river" (the Acro Bike rails).
- Brennan 16:22 review: railing "looks good we can close that one out"; Route 108 "good, we can close that"; summit
  square "looks better, can close this out"; Ever Grande "east side looks good just need to fix the west side of the
  mountain" (`docs/brennan/2026-11-20_1622_evergrande_west.png`, red box: the stepped block at the west slope's top by
  the flower ledge); Route 121 north woods "still has many overlapping trees fix this as they should be standalone
  trees making up a forrest"; berries "look much better, just make sure this rule applies to all other berries in the
  region"; Route 121/Lilycove coast (`docs/brennan/2026-11-20_1622_route121_coast.png`): "there is still blue sky
  showing and the black squares on the bottom of rocks, as well as 2 random tops of trees that need to be removed".
- Brennan 16:23: "Foretree palms look much better, i would raise the 3 in the red box as the trunk of the palm tree
  still hides behind the forest trees" (`docs/brennan/2026-11-20_1623_fortree_short_palms.png`: the three short palms,
  spec fortree_palm_short).
- Brennan 17:01 (`docs/brennan/2026-11-20_1701_woods_coast.png`, `..._1701_rails.png`):
  Route 121 north woods still "squished, overlapped, and bunched together" - "Space out and rebuild those forest trees
  using the full, unclipped 3D tree model (matching the clean, individual 3D trees used in standard Hoenn forests)".
  Coast: "Seal that corner vertex completely so zero blue sky shows through, and extend the bottom of the brown rock
  cliff flush into the water/shore so those black base boxes disappear."
  Route 119 rails: remove the "long, thin black lines/bars" beside the rails; "Flatten all river water tiles underneath
  and around the Acro Bike rails to the exact same uniform water elevation"; rail ends must "connect flush with the
  top grass bank ... or terminate cleanly on a support post - never stabbing sideways through the brown cliff rock".
- Brennan 17:15: "send me the most recent Zip file of the build whenever the recent fixes get pushed."
- Brennan 17:50 (`docs/brennan/2026-11-20_1750_coast.png`): sky triangle gone; still "two cut-off, half-rendered green
  tree canopies floating over the blue water ... Completely remove those"; and "pitch-black rectangular boxes/gaps
  running along the bottom base of every brown rock cliff wall where it meets the green grass" - weld the cliff base
  to the grass across the whole formation.
- Brennan 17:53 (`docs/brennan/2026-11-20_1753_rails_v2.png`): raised water squares by the east bank, a black pole,
  chopped hop-rails, rail ends into the cliff. Answers: rail ends -> "Build real 3D rail models" (thin rails with
  posts, level with the grass banks, like a bridge); hop rails -> "Keep separate, tidy them" (same clean look and
  posts as the long rails).
- Brennan 17:59 (`docs/brennan/2026-11-20_1759_woods_edge.png`): woods "look great now"; along the wood/sea diagonal "a jagged staircase row of flat 2D tree tops/sprites sticking out behind the back row of 3D trees" - remove them.
- Brennan 18:0x: cliff-base dark strips -> "Lighter cliff shadows" (keep shadows, lighter/softer so they do not read as black boxes). NOTE: WJPC_3D_NOSHADOW only hides character shadows; the cause is being re-tested (clouds off / Gamma lighting off).
- Brennan 18:33 (`docs/brennan/2026-11-20_1833_river.png`): river step lines by the east bank and at the left vertical rail foot; Route 119 4-wide shrub still flat; hop rails "chopped"; rail end into the cliff (top-centre) and a V notch where the vertical rail meets the upper-left bank.
- Brennan 19:0x: cliff-base dark patches = Gamma moving cloud shadows (gone with WJPC_3D_NOCLOUDS); decision: "Keep them as they are" (lighting untouched). Closed.
- Brennan 18:57: 3D rails "look great now - every water ledge and seam issue is completely fixed"; posts must be dark grey (like the drawing), not white.
- Brennan 19:31: Route 119 3D rails + dark posts and the 3D wide shrub "look great". Roll out region-wide: (1) the 3D
  rail + dark post model on "every other Acro Bike rail section across the entire region"; (2) the 3D wide shrub on
  "every flat 2D wide shrub/bush tile across the entire region"; (3) overworld item Poke Balls as "a proper 3D
  voxel/spherical Poke Ball model sitting cleanly on the ground" everywhere.
- Brennan 19:48 (`docs/brennan/2026-11-20_1948_woods_edge.png`): remove the diagonal green grass blocks over the sea behind the woods - "only the blue sea water renders behind the back row of 3D trees".
- Brennan 20:00 (`docs/brennan/2026-11-20_2000_woods_edge.png`): "ZERO green ground/grass visible behind or sticking out around the back row of standing trees" - put the sea under that whole back row.
- Brennan 20:15 (stall log from build 20b): stutter/freezes biking, entering/leaving towns, crossing map borders; `belt` 150-1680 ms a frame. Asked: remove the synchronous belt stalls, keep belt work under ~1.5 ms a frame (worker thread if needed), dedupe buildings.bin (53 MB), pre-warm neighbour maps, verify under 1-2 ms biking. Work and numbers: `docs/polish_reports/PERF_BELT_2026-11-20.md`.
- Brennan 2026-11-20 23:18 (Route 121, picture `docs/brennan/2026-11-20_2318_route121_three_boxes.png`): upright fences and east forest-to-sea edge "look much cleaner". Three fixes: (1) no flat bright-green squares inside the north woods ("fill in the missing 3D trees (or replace the exposed bright-green square ground tiles ...)"); (2) seal the light-blue sky sliver on the west border ("zero blue sky shows through"); (3) "Convert ALL Berry growth stages (seeds, sprouts, blooming plants, and full-grown Berry trees) across the entire Hoenn region into true 3D voxel models ... centered cleanly in the dirt patches". Done: (1) the belt's steps inside a wood use the tree's drawing again (sea-side woods keep the grass, 17:59); (2) every inner wood cell has a shaded floor (the sky showed between tree columns); (3) taller/flowering/berry stages are voxel models of their own drawing (seeds/sprouts stay their mounds, Q11). Pictures: `docs/polish_reports/R121_WOODS_*`, `BERRY_PLANTS_3D_before_after.png`.
- Brennan 2026-11-21 01:23: berry trees "look good, we can close that"; "good job on the blue sky line" (closed). Still: a diagonal row of 5 trees in Route 121's north woods each had "a dark green square tile/box sticking out" behind its crown - remove so "zero dark green square corners". Done: a wood cell's north wall reaches only its own ground when the cell north of it is wood too (it stood two courses higher, above the crowns). Picture `docs/polish_reports/R121_WOODS_dark_squares_before_after.png`.
- Brennan 2026-11-21 01:56 (log + report + 9 pictures + video in `docs/brennan/2026-11-21_0156/`): belt stalls fixed ("belt dropped from 1,680 ms down to 0-3 ms"). Target: a locked 240 fps (<= 4.16 ms a frame) at 4K. Asked to research and audit the rendering/streaming first and report before coding: the `frame` 11-14 ms baseline, the `maps` / `GL waits` spikes, `meshes`/`pages` growth. Audit: `docs/polish_reports/PERF_AUDIT_2026-11-21.md`. Also reported (queued): auto-run from battle slow; NPCs vanishing across borders (Route 110/Mauville, Fortree); Lavaridge/Route 112 sky flash and shifting props; Route 121 black seams at tree/fence bases and berries north of centre; Route 120 shadow flicker, tall-grass black lines, pond water holes and sky leaks, under-bridge artifact; Route 112 stretched spikes.
  - 2026-11-21 (session 014PwRDj): steps 1-5 of the audit done (zip 21c). From the list: quick run from a wild battle skips the "Got away safely!" box (`QUICK_RUN_no_message.png`); 3D berry plants now stand at the soil patch's centre (z 0.75 of the cell, the same as the seed mound; was 0.5 = north of centre), picture `docs/polish_reports/BERRY_PLANTS_centred_before_after.png`, switch `WJPC_BERRY_PLANT_Z`.
  - Route 112 stretched spikes (image 7): the skirt that closes a map's south edge onto the land belt south of it rose straight up from the edge to the belt's height (6-11 levels south of Route 112), drawn with the edge cell's trees/rock. Its top now meets the belt where the belt is drawn (as far south as it is high). Picture `docs/polish_reports/R112_SPIKES_before_after.png`; switch `WJPC_SOUTH_SKIRT_Z_OLD`. Route 120 south and Safari Zone south-east unchanged (pixel-identical).
  - NPCs at the Mauville / Route 110 border (images 8-9; his save sent 2026-11-21 09:34 - not in the repo, `.sav` files are git-ignored; Brennan has it): the people that vanished are townsfolk who go home at night (and in the evening or rain: `WallyJourney_IsNpcAway`, a Wally's Journey feature). The real people leave them out; the 3D stand-ins drawn for a neighbouring map did not, so from Route 110 they showed and on crossing they were gone. Stand-ins now leave them out too (picture `docs/polish_reports/MAUVILLE_NPCS_night_before_after.png`, switch `WJPC_STANDIN_AWAY_OFF`). Also: after Continue, people in the unsaved slots (17+) only came back on the first step; they load at once now (switch `WJPC_SPAWN_AFTER_LOAD_OFF`).
  - Brennan 09:34: the Route 121 base lines **flicker**; there is no anti-aliasing option in the settings menu (the cfg has `antialias=`, off above 1440p).
- **Brennan 2026-11-21 10:11** (build 21e, stall log/picture/video in `docs/brennan/2026-11-21_1011/`): performance "rock-solid" - no STALL/LAGGY lines, loops 3-8 ms. Two bugs left: (1) thin black horizontal lines at 1080p, locked in place, between the autumn trees and the white fence on Route 110 (`fence_lines_1080p.png`); (2) the tree shadows / bright patches under the trees flash and strobe while the camera moves (`tree_shadow_strobe.mov`, same spot). Neither shows on the test machine (software GL, same spot, same save, 1280x720, frame-by-frame brightness smooth). Build 21f carries five launchers (`Test A`-`E`, `TESTS_README.txt`), each switching one effect off: cloud shadows (WJPC_3D_NOCLOUDS), bloom (WJPC_3D_NOBLOOM), anti-aliasing (WJPC_MSAA=0), 3D every refresh (WJPC_3D_EVERY_REFRESH_OFF), depth blur (WJPC_3D_NODOF); his answer says which one to fix.
- **Brennan 2026-11-21 10:34**: asked for (a) test pictures at 1920x1080 with 4x MSAA, 24-bit depth, as a real GPU; (b) checks for coplanar ground/shadow passes without a depth offset and for atlases sampled LINEAR/mipmapped without an inset; (c) GL_VENDOR / GL_RENDERER / GL_VERSION in the stall log; (d) the fixes, "or put toggles on F1-F4 if you want me to verify each one live on Route 110". Done: (a) the test harness renders 1080p now (WJPC_WINDOW opens the window at that size; the anti-aliasing and the 24-bit depth target are the game's own); (b) the atlases are already GL_NEAREST, no mipmaps, CLAMP_TO_EDGE, uv 1/32 texel in; a coplanar-overlap scan of Route 110's ground (`tools/voxel3ds/coplanar_check.py`) finds none by the white fence; there is no tree-shadow layer (shadows are drawn into the ground's own light, the moving patches are Gamma's cloud shadows); (c) the stall log's first lines; (d) F1 cloud shadows, F2 glow, F3 anti-aliasing, F4 3D every refresh, F5 depth blur, F6 crack fill - each off / on again, written to the stall log and the window title. Neither bug shows at 1080p on the test machine, so the fix waits for which key changes it.
- **Brennan 2026-11-21 11:01** (21g on his RTX 3080, NVIDIA 621.24, OpenGL 4.6; cfg resolution=4 = the scene drawn at 3840x2160 into a 1280x720 window): every second LAGGY, frame 28 ms (21c: 3-8 ms). F2-F6 changed neither the black lines nor the flashing (F1 not tried). Cause of the lag: 21e's stand-in check (WallyJourney_IsNpcAway for every neighbouring person, every frame), each reading the clock. Fixed in 21h: the answer is remembered 10 s per person, the PC clock is read at most every 100 ms, and the clock's debug print is gone (test machine: 3D 170 ms -> 2 ms a frame, the same as with the check off).
  - Found while checking it: WallyJourney_IsNpcAway picks who goes home from a hash of the script's *address* (`WeatherHash((u32)script ^ day)`, src/wally_journey.c - ARIA's claim, not changed), so each new build sends a different set of townsfolk home on the same night. Live people and stand-ins still agree within a build. For Treston to decide whether it should hash something stable (map + local id).
- **Brennan 2026-11-21 12:15** (video `docs/brennan/2026-11-21_1215/forest_blocks_strobe.mov`): the flashing is "entire rectangular blocks of dark shadow and bright yellow ground lighting underneath the tree sprites ... strobing/popping on and off" as the camera moves - not the cloud shadows - and a recent regression; the black lines are always there. Found: since step 4 (21c) the worker thread and the main thread lit scenery with one shared set of lighting caches (voxel_lighting.c) - each overwrote the other's. 21i: every lighting cache per thread, resets reach each thread by an epoch. F7 added: the 3D background magenta, so a gap in the ground shows magenta instead of black (with F6 off the crack fill does not cover it).
- **Brennan 2026-11-21 15:33** (21i on his RTX 3080; `docs/brennan/2026-11-21_1533/` stall log and cfg): (1) still every second LAGGY, frame 28-32 ms while game 0-1, 2D 1, 3D 3-8, screen 1 - "Wally visibly skip[s] forward and backward when running"; "restore frame to <= 4 ms (240 FPS)". (2) F6 off + F7 on: "the black lines stayed 100% black—zero magenta" - drawn black pixels, not gaps; his leads: transparent texels with black RGB bleeding on alpha edges, or a flat ground-level piece of the tree/fence/grass models. (3) The blocks under the trees still strobe in 21i, F1-F7 change nothing; his leads: belt rebuilds while moving, or overlapping tree-base lighting pieces z-fighting.
  - Correction to the 21h note above: the stand-in check was not his 22 ms - his 21g and 21i logs show 3D at 3-8 ms, and the stand-ins run inside 3D. The 22 ms is in the picture's drawing outside the 2D picture and the 3D update. Not reproduced on the test machine: the 04:16 code (319c2fcf) and 21i draw in the same time there (8.8 / 9.7 ms, his save, Route 110, realtime).
  - 21j: one waste found in that part - under the 3D world, the 2D transition fade fit over an old 2D field picture ran and was uploaded every frame, unseen (older than his good build). Skipped (test machine: 9.7 -> 2.6 ms). Not shown to be his 22 ms. The stall log now splits the picture's drawing (before 2D, after 2D, 3D update, after 3D, people nearby) and counts maps laid, so his next log names the part. F8 ground, F9 trees, F10 models, F12 far ground ring: each left out live, to find which piece draws the lines and which strobes. Picture: `docs/polish_reports/F8_F12_LAYER_KEYS_route110.png`.
- **Brennan 2026-11-21 16:26** (21j, RTX 3080; `docs/brennan/2026-11-21_1626/`, stall log `docs/brennan/2026-11-21_1533/WallysJourney_stalls_21j.txt`): "the running lag / back-and-forth skipping is completely gone" (log: no LAGGY lines, ~180 loops a second) - so the 22 ms was the unseen 2D fade fit under the 3D world (21j). F10 (models off) removed "every single black line" by the Route 110 fence; F9 and F12 each stopped the flickering shadows under the far ring's trees; asks why the ring has trees "extending out over the sea". And on boot: "The internal battery has run dry. The game can be played." - "we should never see this error"; the clock must follow the PC's.
  - 21k fence lines: the fences' flat ground pieces (their drawn shadow, 1/32 tile up, a cell wide) were read just outside their own picture along their N/S edges on his GPU (the fence art's dark pixels next to it). Shown on the test machine by reading them 1/10 pixel outside (WJPC_MODEL_UV_INSET=-0.1): the same lines west of the posts. Ground-level flat model faces now read a quarter pixel in (WJPC_GROUND_DECAL_INSET), walls/roofs keep Emerald 3DS's 1/32. Picture `docs/polish_reports/R110_FENCE_LINES_before_after.png`.
  - 21k ring tree flicker: a ring tree laid its own ground (roots, shadow) at exactly the ring ground's height - 11498 coinciding points by Mauville; the depth test picked either. Now 1/64 tile over it (WJPC_BELT_TREE_GROUND_LEVEL=1: as before). Picture `docs/polish_reports/RING_TREES_ground_21j_21k.png`.
  - The trees beside the sea there are Route 110's own border (its 2D border tiles are trees); the sea is Route 110's edge water carried outward; the ring draws the two meeting on a diagonal. Not changed - asked Brennan whether that corner should be sea.
  - 21k battery message: the PC clock was set up after the game thread started (sdl2.c), so RtcInit could read status 0 / month 0 = an error; 21h's 100 ms clock reading kept a reading from before the reset, lengthening that window. Set up before the thread now. Also siirtc_pc.c: the PC SiiRtcReset never unlocked the clock (every later read failed). The stall log header now says what the game's clock check found at start.
- **Brennan 2026-11-21 16:59 / 17:25** (21k confirmed: fence lines gone, Route 110 ring flicker gone, clock check "ok", 9 minutes with no STALL/LAGGY; files in `docs/brennan/2026-11-21_1725/`, his list in `list.txt`, images 1-8):
  - 16:59: "change the corner west of route 110 to be all sea to reflect it being natural. send me a picture before you push it through". Picture `docs/polish_reports/R110_R117_SEA_approved.png`; 17:25 approved the whole south side of Route 117 as sea ("exactly as mocked up in `Route 117 with the sea`"). Done: relief.bin edge fill, layout 33 (Route 117) south edge, General 0x170 water (tools/voxel3ds/add_relief_edge.py relief.bin 33 S 0x170). Regenerating relief.bin must keep it.
  - Intro error line (every boot, all builds: "skipped: callback exe+198bf0 ... address 0000002c"): Task_HandleExpansionIntro -> IsCryPlaying -> IsPokemonCryPlaying(NULL) read ->tracks (offset 0x2c) when a key is pressed in the boot intro before any cry has played. src/m4a.c had the NULL check, but the PC build uses src/platform/m4a_pc.c, which had none. Added there (and m4aMPlayStop(NULL)). The guard's log lines now give the faulting instruction (at exe+...) and the build.
  - "Apply the Fence UV-Inset Fix to All Large 3D Trees" (image 1, Route 117 berry patch): tree ground squares are now read a quarter texel in (voxel_tree.c InsetGroundUV; WJPC_TREE_GROUND_INSET). Test machine, reading 1/10 texel outside gives the lines there; picture `docs/polish_reports/R117_TREE_GROUND_LINES_sim_0_fix.png` (outside / old / new).
  - "other tree variants around the region are still flickering": the 21k raise applies to every ring tree; on Route 117 the map's own trees share no height with its ground, models or each other (checked). Asked Brennan where.
  - Falling leaves with fast-forward: the leaves are src/wally_journey.c (ARIA's claim) - not edited; request written in docs/WORK_CLAIMS.md for Treston.
  - Still open from the list: Route 117 sky hole (NW rock mound), forest strip of raised grass in the NW woods, raised grass block (NE; the terrain overlaps itself at cells x32-37,y0-2 there); Trainer Hill door top z-fight; Route 112 south-border spikes and the stairs' sky gap; cable car and line in 3D; Fiery Path lines and 3D; Verdanturf flowers in 3D and the sky sliver by the Pokemon Center.
- **Brennan 2026-11-21 17:42**: "all of our standard/small overworld map trees ... have that exact same bottom shadow flickering/strobing when moving" - "Apply that exact same +epsilon ground/shadow height bias globally". Order: small trees, then the small POL fixes, then the big jobs (3D cable car + line, full 3D Fiery Path).
  - Checked: map trees' ground squares lie 1/16 tile over the ground on Routes 110 (6784 points), 112 (6284), 117 (2580) and Verdanturf (220); none share a height with ground, models or other trees - the ring-tree cause is not there, so the raise would change nothing.
  - Next suspect (not proven): his resolution=4 draws 3840x2160 into a 1280x720 window; the linear shrink reads 4 of 9 pixels, so thin dark edges come and go as the camera slides. 21m: shrunk more than 1.5x, the picture is averaged 2x2 (half-size mipmap) first. Slightly softer: `docs/polish_reports/RES4_SHRINK_plain_vs_averaged.png`. "Play (old shrink).bat" (WJPC_RES_PLAIN_SHRINK=1) to compare. Asked him to compare, and to try resolution = window size.
- **Brennan 2026-11-21 17:54** (`docs/brennan/2026-11-21_1754/`): "i do not like the softer look, use old sharpness" - 21n: the 4K shrink is the plain linear one again (WJPC_RES_AVERAGE=1 for the averaged one). Route 111 by the sign at (7,84), three boxes: "the flat 2D sprite version of those trees is popping on and off directly behind the 3D tree models whenever the camera moves"; "ensure the underlying 2D flat tree graphic is completely stripped/replaced with plain ground".
  - Checked there: the 2D column is Mauville 0x21E (small crown top) over General 0x0C6 x2 and Mauville 0x226 (trunk); 0x0C6/0x226 become 3D trees. No tree surface shares a height with the ground or lies on a cliff wall (Route 111 dump). With F9 (trees hidden) what stays on the ground is the trees' baked shadow (tree-shaped, dark). Tried: 0x21E (and the Mauville set's other crown tops) laid as their plain ground (0x1D9 etc., found from metatiles.bin) - no visible change at the spot, so not kept. Frame-by-frame walk on the test machine: no 2D tree appears.
  - 21n: the stall log's minute line counts refreshes that showed the 2D field picture while 3D is on ("2D field shown") - one possible cause of a 2D tree flashing behind a 3D one at 240 fps. Test machine: 0. Waiting for his log.
- **Brennan 2026-11-21 18:14** (21n, `docs/brennan/2026-11-21_1814/`: Route 111, F9 on): with the trees hidden "the flat 2D circular dark shadow/base sheets on the ground ... kept strobing/flickering rapidly on and off by themselves"; "2D field shown 0". Asked for the +epsilon on every in-map tree.
  - Found: not the trees' squares (F9 hides those) but the terrain's safety floor (POL-51 EmitSafetyFloor: a plate under every cell, 1/16 under the lowest ground round it, in the cell's own drawing). Under a tree that drawing is the 2D tree - the flat trees in his picture - and the plate lay at exactly the height of other ground pieces (the run-on floors under tree steps, other plates): Route 111 had 333 cells laid twice at one height, Route 117 9, Route 112 95.
  - 21o: under a tree the plate is the tree's plain ground (VoxelTree_GroundMetatile; none where that is the tree's own drawing - the tree's ground square covers the cell), and it lies 5/512 tile lower (no other piece can take that height; 1/64 still landed on run-on floors). Now: Route 111 14 cells (the same 14 with the plates off - another cause, open), 117 0, 112 14 (open), 110 0; trees share no height with the ground anywhere checked. Normal view unchanged (400 px of 2M differ). WJPC_SAFETY_FLOOR_OLD=1: as before. Picture `docs/polish_reports/R111_SAFETY_FLOOR_before_after.png` (with F9 the cells under trees now show the clear colour - the tree's own square covers them in play).
- **Brennan 2026-11-21 18:27**: "it fixed the strobing problem on Route 111! nice job." (21o safety floor). Note: the stall log's build stamp comes from sdl2.c, which 21o did not rebuild - it reads 18:05:35 in 21n and 21o alike.
- **Brennan 2026-11-21 21:02**: "lets continue on the small fixes, then big ones, and the rest of the POL list. remember to ask questions and provide either small video or pictures when updates are made so we can keep track of fixes or to say yes or no to something."
  - 21p, Route 117 NE "raised/tilted green grass block" (17:25 list, images 1 & 7, top-right box): it is Route 111's, not Route 117's - the wall (EmitSeamSkirt, side/north edges) that closes Route 111's west edge south of its cliffs (world x 60, rows -1..-7 from Route 117's top) up to the ring beside it. That edge lies 1-2 levels under the ring and is drawn 1-2 rows north (its depth); the wall's foot was there but its top at the edge's own row, so it leant south over the ring's lower terraces, drawn in the edge's grass. Now: the top stands over the foot (upright), and the wall is the map's cliff face (VoxelRelief_FaceTile) instead of the cell's grass. Switches `WJPC_EDGE_WALL_TOP_OLD=1`, `WJPC_EDGE_WALL_OWN_DRAWING=1`. Picture `docs/polish_reports/R117_NE_SLAB_before_after.png`; an upright rock step stays where Route 111's grass meets the higher terrace - asked Brennan yes/no.
  - Tried and dropped: topping the wall where the ring cell is drawn (its BorderLevel shift) - right on Route 111, but beside Route 112's west edge the ring's shift is 2 rows past the map's own, giving a saw-tooth of leaning walls. Checked with the upright top: Route 112 (10,30), Rustboro, Route 117 west, Route 111 (5,130, weather off) pixel-identical to before; magenta gap test no new gaps.
  - Test aids: `WJPC_CULL_BOX="group*100+num x0 x1 z0 z1"` (voxel_gl.c) hides one map's triangles in a box of its cells - how the slab was traced to Route 111; `WJPC_EDGE_DUMP=1` now also prints each edge wall (EDGEWALL: foot, belt, level, shift, face).
- **Brennan 2026-11-21 21:31** (on 21p's picture): the sky gap is sealed, "but ... that steep upright rock slab sticking straight down into the grass looks unnatural ... Remove that steep upright rock slab sticking down into the grass. Instead, continue the horizontal stepped brown cliff tiers smoothly from left to right so that rock ledge blends naturally into the rest of the mountainside ... with flat green grass at the base behind the fence." Then: Route 117 sky hole by the NW rock mound, the NW raised grass strip (trees), the rest of the small fixes, then the big ones.
  - 21q: the edge walls (EmitSeamSkirt, north/west/east) are not drawn beside the ring's PLAIN LAND - its own ground closes those seams. Kept beside the sea (Ever Grande's east cliff opens a sliver without) and beside ring woods (Route 104's west edge, a level under its wood, opens a sliver without). Removes both the 21p rock step (Route 111's west edge) and Route 117's own north-east corner wall (cell 59,0: two levels up to the ring). Switch `WJPC_EDGE_LAND_WALLS=1` (as before). Picture `docs/polish_reports/R117_NE_CORNER_21o_21p_21q.png`.
- **Brennan 2026-11-21 21:53**: "Why not run your automated edge/skybox-gap test at 1920x1080 and 2560x1440 (and/or 3840x2160) instead of a lower test resolution? ... higher resolutions expose sub-pixel vertex seams, narrow skybox slivers, and thin cliff-edge gaps that get blurred or hidden at 720p." From now on gap tests run at 1920x1080 and 2560x1440. The scan (test machine, scratchpad cx/gapscan.sh + gapscan.py, now in tools/pc/gapscan/) runs the warps in batches of 20 (raw shots are 6-11 MB each), counts the F7 magenta pixels per shot at full size and keeps a 960-wide jpg.
  - 21r, Route 117 NW "raised bright-green grass strip" through the woods and the "light-blue skybox gap" behind the rock mound (17:25 list, images 1 & 7): one cause. The mound at the map's north edge (cells 33-35, tiles 235-237: the mound under the wood's crowns) raises the ring's field behind it into a ridge two cells wide running north; every ring wood cell either side straddled a step, and POL-46 stands no tree over a step (VoxelMesh_TreeOverDrop) - two lines of bare grass, and the mound's top corners open to the sky beside them. Now a wood cell deep in a wood (every ring cell round it is wood; map cells beside it don't count) carries its tree anyway, on the lower ledge (its level was already the lowest corner); at a wood's edge beside open terraces still none. Switch `WJPC_NO_TREES_ON_INNER_DROPS=1` (as before). Tried and dropped: the tree on the higher ledge (floats, shadows show, sky hole back). Checked: mound views 0 magenta pixels at 1920x1080 and 2560x1440 (before 24/13/8 and 15/4/12); Routes 104, 110, 121 pixel-identical; Route 119 a bare strip deep in its woods filled the same way; Route 120 trees behind the sign. Faint lighter edges of the ridge's ground still show between some tree rows behind the mound. Picture `docs/polish_reports/R117_NW_STRIP_MOUND_before_after.png`.
- **Brennan 2026-11-21 23:06** (on 21q/21r): (1) the flat rock patch at the foot of Route 117's north-east corner: "Make it grass". (2) behind the NW mound: "keep working on it, it should just be trees no green tiles on the tops of the tree". (3) then the rest of the fixes.
- **Brennan 2026-11-21 23:23**: "only send zip files whenever i ask for one so we dont get a bunch of branching of zip files or if there are huge major changes then can send one." Builds are still committed and pushed; pictures still go with every fix.
  - 21s (1) corner grass: a field cell lying flat and flush with the ground of a map beside it (BeltField corners equal, at VoxelRelief_LiftAt of the map cell) takes that map cell's drawing - not when the map cell is a tree or water (EmitFieldCell; WJPC_FIELD_FLUSH_ROCK=1: as before). Route 117's ring cell 59,-1 took Route 111's border rock (0x071); now Route 117's grass. Changed one other cell in the loaded world.
  - 21s (2) only trees behind the NW mound: (a) BeltFieldUncached: under a deep ring wood (the four cells round the point all ring woods) the field takes the LOWEST edge point within BELT_WOOD_EDGE_SPAN (3) cells along that map edge, and its way south; on the edge itself (its off-map cells all woods) the same, only for a bump of a whole level or more (the map's face closes the step down, EdgeOverBelt). The mound's profile no longer runs north as a ridge under the wood. WJPC_WOOD_FIELD_EDGE_OLD=1: as before. (b) a CUT slope (drawing with clear pixels) on a map's north row with a ring wood beyond it is drawn whole in the map's rock face, with no cut ground under it: Mauville's 0x235/0x237 (mound rock with the wood's crowns painted over it) were green wedges at the mound's back corners. Applies to 6 cells in the loaded world (Route 117 33,0 and 35,0; four on the map north of it). WJPC_EDGE_SLOPE_OWN_ART=1: as before.
  - 21s checks: mound views 0 magenta at 1920x1080 and 2560x1440; all outdoor maps' north edges (100 views) at 2560x1440 vs all four 21s switches off: no new gap (Verdanturf's corner the same, 25650 vs 25687 px; Mauville's west gap and Dewford's lessened); 20 views differ, all wood ground under the crowns - Route 119's bare middle strip and the open patch west of Mauville are trees now. Pictures `docs/polish_reports/R117_NE_CORNER_grass_21q_21s.png`, `docs/polish_reports/R117_NW_MOUND_only_trees_21q_21s.png`. No zip sent (23:23).
- **Brennan 2026-11-21 23:40**: "the forest fix looks good, good job keep it up" (21s: Route 117 corner grass, only trees behind the NW mound) - approved.
  - 21t (checked: all outdoor north edges, 100 views at 1920x1080, with and without - no new gap; Route 111 0 model faces flush after), Trainer Hill door z-fight (17:25 list, image 3: "the top middle edge of the door frame flickers/Z-fights with the surrounding wall. Give the door frame a clean depth offset"): the door model's front lay in the very plane of the cliff face behind it (z 116, x 30-33 of Route 111's drawing) and its frame's sides in the cliff's side planes. voxel_gl.c ModelsOffFlush (on the build thread, BuildPrepare): a model face lying flush on a terrain face (same plane either way round - faces are drawn from both sides - and overlapping) is moved 1/128 tile out - toward the camera (up/south), or for an east/west face away from the model's own body there - with every model corner on that plane within two cells, so the faces beside it stretch to meet it (no crack). Found on Route 111 and its neighbours: 9, 38, 150, 32 faces on other maps' models. 1-16 ms a map on the build thread. WJPC_MODEL_FLUSH_OLD=1: as before; WJPC_MODEL_FLUSH_DUMP=1 prints counts and time. Picture `docs/polish_reports/R111_TRAINER_HILL_DOOR_before_after.png`.
  - Test aid: `tools/pc/coplanany.py DUMPDIR x0 x1 z0 z1 [TOL]`: overlapping coplanar faces between a WJPC_DUMP_TERRAIN dump's pages, models, trees and statics, with a distance tolerance.
- **Brennan 2026-11-22 00:39**: "continue".
  - 21u, Route 112's south border (17:25 list, image 4 wide bottom box: "stretched walls of rock and trees are shooting straight up into the sky - level/clamp them flush with the surrounding terrain"): (a) BeltFieldUncached: in front of (south of) a map - not a drawn belt's, not under a wood - the field lies level at the LOWEST edge point within BELT_SOUTH_SPAN (8) cells along that edge, not at the edge point by point: Route 112's south rows are rock ledges three levels over its woods, and the land in front jumped with them (walls facing the camera). The ledges now end in their own rock face (EdgeOverBelt). WJPC_FIELD_SOUTH_EDGE=1: as before. (Under woods it is as before: levelled, a step ran through Route 120's woods.) (b) EmitSeamSkirt's south skirt is not drawn beside the field's plain land: it took its top from VoxelMesh_BorderLevel's edge-fill mountain (3-11 levels over Route 112's edge) and drew the edge's grass up to it - the long green slabs. Same switch as 21q: WJPC_EDGE_LAND_WALLS=1.
  - 21u, Route 112 stairs (image 4 small top box: "a light-blue skybox gap is peeking through the side of the steps"): the listed flight (voxel_relief.c sStairFlights: Route 112, x 20-21 rows 41-43) is laid half out of its face and half into it, and kept no profile, so EmitFlightSides never closed its sides - a sliver at every step. It keeps one now (LaidFlight.half, .face); its sides close up to the top behind where the face stood (as a recessed flight's) and down to the foot in front of it. WJPC_STAIRS_HALF_OPEN=1: as before. Magenta at the stairs: 171 and 11 px -> 0 and 0 (2560x1440).
  - Checked: all outdoor maps' south edges (100 views, 1920x1080) with and without: no new gap; 20 views changed (Route 106's bare stripes through its woods gone; Sootopolis's crater rock in front shows its cliff line in another place). Picture `docs/polish_reports/R112_SOUTH_STAIRS_before_after.png`.
- **Brennan 2026-11-22 01:12**: "smooth those ones too, they are too dark and dont match the surrounding, then onto the next" (the dark lines where the land in front of Route 112 met the land beside Route 111). 21v: the lowest-edge rule is fed into BeltFieldUncached's blend (the map's edge counts as its lowest point within 8 cells) instead of setting the height outright, so the land eases from one map's pull to the next - the long dark wall line toward the camera is gone. South-edge scan (100 views, 1920x1080): no new gap (Route 112's stairs 41 -> 0, Lavaridge 18 -> 0). Left as they are (real steps): Route 112's own woods on two levels (a rock wall, tile 07c, in the shade), and the field's stepped ledges by Route 111.
- **Brennan 2026-11-22 02:04** (on 21v): "The stretched sky-high rock spikes along the south border of Route 112 are completely gone now - great job" (approved). Two red boxes: the cliff faces where Route 112's ledges drop to the land in front were "a bright red-and-white striped rock texture that clashes sharply with the rest of the mountainside ... Replace [it] with the exact earthy tan/brown rocky cliff texture shown inside the blue box (and the surrounding Mt. Chimney rock slopes) so the entire southern mountainside shares one consistent, matching rock texture." 21w: EdgeOverBelt - a map's edge over the field's plain land drops to it in that land's own drawing (the field cell's top tile, BeltMetatileFor), not the map's or the drawn belt's (Lavaridge's) cliff face. WJPC_EDGE_FACE_OWN=1: as before. Picture `docs/polish_reports/R112_SOUTH_CLIFF_TEXTURE_before_after.png`.
- **Brennan 2026-11-22 02:10**: "The southern mountainside rock textures on Route 112 look great now - everything matches seamlessly!" (21w approved). Red box: "a small cluster of 3D trees sticking down onto the bare rocky mountainside below the grass forest line ... Remove those trees ... so the forest ends cleanly at the grass edge and only the bare rock mountainside remains below it", then Fiery Path. 21x: they were POL-46 ledge trees (VoxelMesh_LedgeTree, small trees on the field's ledges near a wood). None in front of a map now (a map cell within 4 rows north). Lavaridge's mountain and Route 119 views pixel-identical. WJPC_LEDGE_TREES_SOUTH=1: as before. Picture `docs/polish_reports/R112_SOUTH_LEDGE_TREES_before_after.png`.
  - 21x Fiery Path "horizontal black lines" (17:25 list, image 6): not reproduced - 1920x1080 and 2560x1440, standing and walking, his cfg: no dark lines across the screen (a scan of every frame's rows). His lines cross floor, walls and the black void alike, so it is a whole-picture effect on his GPU, not the map. Asked him (02:2x): do they stay still while walking; does F3, F5 or F6 remove them; only in Fiery Path?
  - 21y Verdanturf flowers (image 8: "convert them to 3D flower models (matching the 3D flowers used elsewhere)"): the Mauville tileset's flower (0x211-0x216, one drawing; Verdanturf, Mauville, Route 117) gets a card as the General's 0x004: trees.rgba5551 (48,112) 16x16 (tools/voxel3ds/add_mauville_flower_card.py, run on pc_data/voxel/trees.rgba5551), voxel_tree.c CARD_FLOWER_MAUVILLE; the ground under it plain grass 0x204 (VoxelTree_GroundMetatile), not the tile's own teal square. WJPC_MAUVILLE_FLOWERS_FLAT=1: as before. The red planter boxes (0x2b3) are 3D already. Picture `docs/polish_reports/VERDANTURF_FLOWERS_before_after.png`.
  - 21y Verdanturf "blue sky sliver right of the Pokémon Center": no sky right of it in 16 camera spots at 2560x1440 on 21o or now (one 3 px speck between the Mart's and P.C's roofs, on both). Found instead: 21s's wood field lowering opened a speck in Verdanturf's west woods - limited to north of a map (where it was needed: Route 117's mound) - 0 px now.
  - Note: the test machine's voxel data was older than pc_data (relief.bin without Route 117's sea edge, 17:30); Brennan's packages always had pc_data's. Updated; comparisons before were like for like.
- **Brennan 2026-11-22 02:38**: Fiery Path's black lines "move with the ground like they flutter when walking around in fiery path". "Work on the doubled ground spots next then the big jobs."
  - 21z doubled ground (Route 111 28-30,86-87 and 29-32,119-120; Route 112's 14 cells): EmitNorthFace's "ground behind" (a pixel under its north cell's edge; the comment said the cut fill lies two under) lay in one plane with a cut tile's ground run on under the same cell from beside it (EmitRunOn, foot - 1/16 .. 1.5/16). Now half a pixel under, over every fill. coplan2 after: 0 coinciding cells on Routes 111, 112, Mauville, 110, 117, Verdanturf. WJPC_NORTH_GROUND_OLD=1: as before. Found with a new test aid: WJPC_QUAD_TRACE="x z y" prints the return address of every quad laid over world point (x, z) at height y (map it with llvm-addr2line -f -e WallysJourney.exe <addr> on the unstripped exe). Gap scan (100 north edges, 1920x1080) on/off: no new gap.
  - 21z Fiery Path lines: Fiery Path is one flat layer (5320 flat triangles, nothing overlapping), and voxel_atlas.c already described this exact line ("a one-pixel line of another metatile's art right along the tile edge" while scrolling); its guard, the slot's UV 1/32 texel in from its edges, was not enough on his GPU, as for the fences (21k) and the trees' ground (21l: a quarter texel fixed those). The atlas inset is a quarter texel now, for all terrain. Not reproducible here; on this machine the change is invisible (single pixels shift a fraction). WJPC_ATLAS_EDGE_INSET=0.03125: as before.
- **Brennan 2026-11-22 ~02:50** (3D cable car, big job 1; the 3DS reference has no model - its VOXEL_STATUS lists "the cable car's cables are flat" as a fault - so design asked, picture `CABLE_CAR_now.png`): pylons "Match the 2D T posts" (blue/teal steel posts in the drawing's T shape and colour, upright, about 3 tiles tall, the cable on the T's crossbar); cable "Slight sag" (a thin dark-grey 3D cable from pylon top to pylon top, dipping a little between them); cabin "No, just pylons + cable" (as the original game: the cabin only in the ride scene). Route 112 and Mt. Chimney both.
  - 21aa cable car in 3D (voxel_mesh_builder.c kCableLines/EmitCableCell/EmitCablePylon/EmitCableSpan; voxel_atlas.c): the drawn line and posts (Lavaridge 0x250-0x255, 0x259-0x25D, 0x261, 0x264, 0x265 - drawn only on Route 112 and Mt. Chimney, checked over every Lavaridge-set layout) are composed in the 3D atlas as their exact plain rock (0x271/0x272/0x27B, matched pixel for pixel off the line), so tops, cut edges and cliff faces lose the line alike. Pylons at the drawn posts' feet (Route 112: 4,17; 12,21; 24,26 - Mt. Chimney: 28,35): a T 36 px tall (the drawing's foot-to-crossbar 36.5 px), foot 8 px, post 6 px, crossbar 14x5 px, the drawing's light blue 73BDEE with slate 414A6A bands (new solid colours). The cable: two crossed 1.5 px ribbons, dark grey, through the crossbars, sagging 3% of each span; level into the stations' walls (Route 112 x 27.1, Mt. Chimney x 20), on off the maps up/down the mountain at the drawing's half-row-a-column. WJPC_CABLE_CAR_FLAT=1: as drawn before. Gap test at the cable (5 views, 2560x1440): unchanged. Picture `docs/polish_reports/CABLE_CAR_3D_before_after.png`.
  - Noted, not part of this: tiny sky pinholes at some cliff corners on Route 112's mountain (there before the cable work), and a large gap in one Route 112 west view (27, 6,18: 9648 px, there before too) - to look at.
- **Brennan 2026-11-22 12:39** (on 22a's predecessor): "pylon and cable heights are good, send me a zip so i can find more discrepencies and check fiery path, continue on the next big job." Cable car approved. Zip `WallysJourney-Polish-2026-11-22a.zip` sent (whole folder, exe at deebba1a) - his check of the Fiery Path lines (atlas inset) pending.
- **Big job 2, Fiery Path in full 3D** ("cave walls, raised ledges and 3D boulders, matching the 3D overworld style"). The 3DS reference has none (VOXEL_STATUS: not started), and its drawn-relief solver cannot read the map (Fiery Path's cliffs are Lavaridge's cave tiles 0x268-0x313, none in its ROCK_TILES: tried with the cave let into its search, it found 0 rock cells). Carved the way the reference carved Rusturf Tunnel by hand: `tools/voxel3ds/fiery_path_relief.py pc_data/voxel/relief.bin` (run on the relief.bin without it; it replaces layout 293's cells). The floor stays level; every cell of cliff face drawn toward the floor is a slope 16 px a cell from the floor up (two cells of face, 32 px - a north face is then upright, as the overworld's); the rock top (rest of the blocked cells) is flat at its faces' tops, filled smoothly between them, 32 px at the map's edge where the belt (border) carries on at 32 px; a rim (rock with the floor north of it, its back) is left whole for the renderer to stand its back; floor beside a rock top to the east or west slopes over that cell (a drop in its outer quarter was a grey block); the boulders (0x30D) are mounds 10 px high. First pass, pictures `docs/polish_reports/FIERY_PATH_3D_a/c/d.png`. Gap test (66 floor views 1920x1080, 22 at 2560x1440, F7): no hole in the cave (magenta only past the world's edge, as before).
- **Brennan 2026-11-22 12:53/12:56** (battles at 240 fps): asked if battles run at 240. Answered from the code: the window draws up to the chosen rate in battles; the game runs at 60 steps; between steps sprites and background scroll that move 16 px or less keep their picture are slid (DLX-3), the rest steps at 60 (HP/EXP bars - background tiles; sprites that grow, shrink or rotate; picture changes; fades; frames with line effects); the 3D battle scenery is drawn once a step (it does not move). His answer: "yes you can add that and pokemon animations and move sprites at 240 fps" - to do: HP/EXP bars, scaled/rotated sprites, Pokémon animations and move sprites smoothed, each with a switch.
  - Brennan 2026-11-22 (on the first pass's pictures): wall height "Keep as is" (16 px a band of drawn face), boulders "Mounds are fine" (10 px), rock tops "Keep smooth". Fiery Path's 3D design is settled; faults he finds in play go here.
- **Brennan 2026-11-22 13:37** (new list, his words and 10 pictures in `docs/polish_reports/brennan_2026-11-22_1337/`, list.md):
  - B1 Rusturf Tunnel: the whole cave is tinted neon green - recolor to Emerald's brown cave palette; its floor rocks and Rock Smash boulders flat - make them 3D rocks.
  - B2 Verdanturf: grey/snow cliff blocks poke through the west woods' trees; a strip of bare dirt between the Mart/P.C. and the east tree/cliff line; a flat 2D tree lying on the ground south-east of the P.C. - remove.
  - B3 Pokémon Center interiors (Verdanturf's, then all): black seam lines on floor and walls even standing still (left wall/escalator, the cushions, right floor edge) - double surfaces or UV bleed; audit every P.C.
  - B4 Route 119: black lines round the south tall grass (north edge, left of the cyclist); trees flickering on the middle-west cliff terrace when moving - double ground / tree bases at one height; fix globally.
  - B5 Oldale: black ground-seam lines between Mart, house and sign, still and moving.
  - B6 Winter: house front walls, doors, windows keep their own colours in every season; only roofs snowy (Route 104 Briney's cottage, Petalburg's houses; all buildings).
  - B7 Route 104 west: remove the floating cliff and trees over the water at the west edge - open sea (as Routes 110/117); sea rocks: spikes / dark slivers off their north sides.
- **Brennan 2026-11-22 13:38** (second list, pictures and his words in `docs/polish_reports/brennan_2026-11-22_1338/`):
  - C1 Route 103: thin black/dirt seam line on the ground south of the north cliff/trees.
  - C2 Cycling Road gatehouse (Route 110 / Slateport side): whole building washed white in winter - walls keep their colours, snow on the roof only (same rule as B6, for gatehouses and special buildings).
  - C3 Dewford north-east: a diagonal wedge of forest and shore in the sea - remove, open sea.
  - C4 Rustboro east woods: sky hole between the big trees - seal.
  - C5 Pretty Petal flower shop: three wooden stools and the tall back-wall potted plant flat - 3D stools, 3D plant matching the others.
  - C6 Shiny Toxtricity: Low Key form (Modest) shows the Amped shiny sprite - each form its own shiny sprite. (Not a 3D job: sprite data; check form tables before touching.)
  - C7 Route 113 / Fallarbor: background canopy flat 2D tree tops with grid lines - 3D trees; Route 113 north-west: vertical sky gap and cliff cut beside the tree row; bare raised dirt plateau north of Fallarbor - "populate/blend it naturally" (design question); the four rocks left of the Contest Hall flat - 3D rocks.
  - C8 Route 114 west third: flat 2D trees, river water at different heights with white/sky gaps, jagged cliff - water one height, 3D trees, terrain like the east side.
  - C9 Meteor Falls: spiked/jagged ledges, broken corners and void holes (incl. under the bridge's right side), two thin upright wall panels above the bottom-left stairs, floor rocks and craters flat - 3D rocks and craters.
- **Brennan 2026-11-22 13:39** (north Route 119, picture `docs/polish_reports/brennan_2026-11-22_1339/image1.png`):
  - D1 Weather Institute: its east (right) side wall is see-through, with a black seam line on the ground beside it - make it solid.
  - D2 the row of trees on the brown cliff terrace south of Fortree flickers when moving (same as B4's Route 119 trees) - keep them solid.
- **Brennan 2026-11-22 13:42** (stall log, 52 minutes, `docs/polish_reports/brennan_2026-11-22_1342/WallysJourney_stalls.txt`; its build line says Nov 21 18:05 = 21n, older than 22a - no belt work since, so the stalls stand): smooth (180-240 fps) but 8 stalls of 180-325 ms, every one the belt inside "3D update" on the main thread: Verdanturf (0:14) x4, Littleroot (0:9) 308 ms, Oldale (0:10) x2, Petalburg Woods (24:11).
  - E1 build the belt off the main thread / time-sliced, so 3D update stays under 2-4 ms on entering those maps.
  - E2 meshes and pages grow over a session (14 -> 32 meshes, 39 pages): evict far unused maps so a long session keeps a constant cache.
  - 22b battles at 240 fps (sdl2.c DLX-3 in-between pictures; sprite.c gPcOamOwner/gPcOamGen): a sprite's OAM piece is matched to the same sprite's piece the frame before (not to whatever held its OAM slot; a new sprite in a freed slot is not matched), so it slides even while its picture animates, up to 32 px a frame; affine sprites (growing out of the ball, turning, squashing) are eased between their two matrices (jumps over 1.0 shown as they are); the healthboxes, where they stand still, show the HP/EXP bar's end moving across each refresh (a run of changed pixels that empties from its right or fills from its left is swept; colour changes and the numbers faded). Switches: WJPC_INTERP_SLOTS=1 (matched by slot and picture, 16 px, as before), WJPC_INTERP_NO_AFFINE=1, WJPC_INTERP_NO_BARS=1. Test aids: WJPC_INTERP_DUMP=DIR (each battle frame's in-betweens as PPM), WJPC_INTERP_LOG=1. Still at 60: picture changes themselves (a new animation frame), fades, frames with line effects. Picture `docs/polish_reports/BATTLE_240_inbetweens.png`.
  - 22b E1 belt after a warp (voxel_gl.c): built WJPC_BELT_WARP_MS (8) a frame, nearest the player first, what is built shown every third frame, instead of all in one frame. Test (4 warps, 1920x1080): the worst frame 337/232/42 ms -> 16/12/10 ms. Seen: while it fades in after a warp a far corner of sky can show for a moment before its belt piece arrives. WJPC_BELT_FULL_ON_WARP=1: as before.
  - E2 answer: "meshes" is capped at 32 by design (DLX-18: a map's mesh kept until its slot is needed, so walking back finds it built) and cannot grow past 32; "pages" are the building textures, one per map visited, loaded once (season change reloads them in place); free memory in his log stays 1000-1034 MB for 52 minutes - no leak. Not changed; asked him whether he still wants pages dropped.
- **Brennan 2026-11-22 (answers)**: Rusturf's green (byte-for-byte the original Emerald's palette, checked against pret/pokeemerald): "Tone it down" - keep green, less bright/neon in 3D. Cache pages: "Leave it". Belt after a warp (sky corner for a moment while fading in): "Yes, no freeze is better" - 22b's way approved.
  - 22b B1 Rusturf tone: its 3D atlas drawn 45% of the way to grey and 88% bright (voxel_gl.c CaveToneDown, only gTileset_RusturfTunnel; the 2D picture unchanged). WJPC_RUSTURF_NEON=1: as before. Picture `docs/polish_reports/RUSTURF_TONE_before_after.png`.
  - 22b B1 Rusturf rocks: the floor's olive rocks (0x203/0x204) and the rock tops' grey ones (0x205/0x206) stand as 3D mounds of their own drawing (voxel_tree.c EmitRockMound: a height field over the drawn pixels, each corner 0.7 of its distance inside the rock, at most 5 px, every point as far south as it is high - at 45 degrees each texel where it is drawn, outline on the ground; lit by facing). Cards: `tools/voxel3ds/add_rock_cards.py pc_data/voxel/trees.rgba5551` (64-127,112; toned as the atlas). Ground under them the plain floor 0x202 / rock top 0x211 (VoxelTree_GroundMetatile). WJPC_FLAT_FLOOR_ROCKS=1: flat, as before. The Rock Smash rocks were mounds already (POL-22). Tried first: domes in relief.bin (a darker square round each rock, faceted; dropped). Picture `docs/polish_reports/RUSTURF_ROCKS_before_after.png`.
  - Brennan (answer): today's pictures (13:37-13:39 lists, the black lines in the P.C., Oldale, Route 119) were taken on 22a - the lines are still there with the quarter-texel atlas inset. (The stall log's build line said 21n: that log is an older session's.)
- **Brennan 2026-11-22 14:55** (on RUSTURF_ROCKS_before_after.png): "these rocks still look 2D not 3D in this picture?" - right: every point stood as far south as it was high, so at the camera's angle each texel landed where drawn and only the shading showed. Options B pointed / C rounded tall / D rounded lower (`docs/polish_reports/RUSTURF_ROCK_OPTIONS.png`); his pick **"D: rounded, lower"**: a dome rising steeply at the outline to 6 px, 3 px in, each point 0.4 of its height south (voxel_tree.c EmitRockMound; WJPC_ROCK_ROUND / WJPC_ROCK_CAP / WJPC_ROCK_SOUTH). The same look for the rocks by Fallarbor's Contest Hall (C7) and Meteor Falls (C9).
- **Brennan 2026-11-22 15:12** (black-lines test, pictures `docs/polish_reports/brennan_2026-11-22_1512/`): "F8 pressed, F10 pressed, black lines seem to be on the objects themselves" - F8 (ground off) kept them, F10 (models off) removed them; boxes on Verdanturf P.C.'s walls, escalator, the nurse, the cushions; and a dark smear on Route 102's snow (image 4).
  - 22b: as the fence lines (21j), his GPU reads model faces' texels a little outside their own picture. The test machine draws the same lines in the same places when faces are read 0.1 px out (WJPC_UV_SIM_ERROR=0.1, a new test aid). Every model face now read 1/8 px in (was 1/32; ground pieces stay 1/4); with the 0.1 px error the lines are gone, and Oldale's houses look the same. WJPC_MODEL_UV_INSET=0.03125: as before. Picture `docs/polish_reports/PC_LINES_before_after.png`. Checked: the P.C.'s floor pieces are 22-26/256 tile over the floor (not coplanar). His check on his PC pending.
- **Brennan 2026-11-22 15:22**: "route 102 is black lines again and around base of trees" (22a). The line across the dirt patch west of Route 102's woods is the terrain atlas read past its slot (the test machine draws it there with faces 0.1 texel out); the quarter-texel inset (22a) is not enough on his GPU. 22b: every texture edge read 0.45 texel in - terrain atlas (voxel_atlas.c), trees' ground squares (voxel_tree.c), model ground pieces (voxel_building.c); model walls 1/8 (above). Nearest sampling reads the same edge texel anywhere inside it, so the art does not move (checked: Route 102 the same to the eye). Picture `docs/polish_reports/R102_LINES_before_after.png`. Switches: WJPC_ATLAS_EDGE_INSET / WJPC_TREE_GROUND_INSET / WJPC_GROUND_DECAL_INSET = 0.25 (22a).
  - 22b B2 Verdanturf west woods ("grey/snow-covered cliff blocks are jutting straight through the middle of the 3D trees"): the belt's woods west of Verdanturf climb north-west (32 -> 78 px) and where Route 116's large trees meet Verdanturf's small ones on a diagonal: (1) the large trees cut in half by the seam were left out - they stand as small trees now (voxel_tree.c, WJPC_CUT_TREES_BARE=1: as before); (2) the large-tree wood stood each cell on its own flat block with step faces, and the field under the small trees stood ledges - both are one smooth floor now through the trees' own levels (each corner the mean of the trees round it; at a wood's edge the field's height, so it meets the ground beside), in the crowns' shade (voxel_mesh_builder.c; WJPC_WOOD_BLOCKS=1, WJPC_WOOD_FIELD_LEDGES=1: as before). Gap scan, 34 north + 38 south edge views 1920x1080, before -> after: big drops (Route 110 11310 -> 0, Route 109 4504 -> 67, Fallarbor 4888 -> 1430, Fallarbor south 873 -> 0, Route 110 south 3773 -> 482); small new: Route 103 north woods a 159 px speck far up, Route 111 +57, Littleroot south 560 at the horizon's top edge. Picture `docs/polish_reports/VERDANTURF_WEST_WOODS_before_after.png`. The south gap-scan body was lost and remade (tools/pc/gapscan/body_ss.txt, 114 views: two per map, 4 rows from the south edge; body_nn.txt saved there too).
  - 22b B2 Verdanturf flat tree: Mauville's 2C9 (a small trunk on its grass, Verdanturf 19,4 and 0,8, under a 2C1/0C7 crown) was laid flat as ground - it stands as the General's small tree now (voxel_tree.c SmallTrunkGround; WJPC_FLAT_2C9=1: flat). The east strip (B2 middle box): with the woods on one floor the strip between the rock and the woods is now a thin edge only (picture `docs/polish_reports/VERDANTURF_EAST_before_after.png`). Not done: thin diagonal lanes of snow between the tree rows north-east of Verdanturf (there on 22a too; not the floor changed here).
  - 22b B6/C2 winter walls: a building page is uploaded three ways - as drawn (walls, doors, windows: every upright face), seasoned (model pieces lying on the ground) and seasoned with snow over it in winter (roofs and tops) - and every model's faces split by facing (voxel_gl.c FaceKind; WJPC_WINTER_WALLS_OLD=1: one seasoned page, as before). Mr. Briney's cottage keeps its yellow walls; Petalburg's red roofs get snow. How white: WJPC_ROOF_SNOW (0.6 now). Options picture `docs/polish_reports/WINTER_ROOFS_options.png` (A light 0.6 / B heavy 0.85) - asked Brennan.
  - Brennan (answer): roof snow "B: heavy (white)" - WJPC_ROOF_SNOW default 0.85.
- **Brennan 2026-11-22 16:35** (on VERDANTURF_WEST_WOODS_before_after.png, his picture `docs/polish_reports/brennan_2026-11-22_1635.png`; he called it "northwest of the Fallarbor Contest Hall" - it is Verdanturf's): "sharp, jagged grey/white ground shards overlapping unevenly around and between the bases of the 3D trees ... Replace that patchy grey ground with a clean, flat, continuous ground surface". 22b: the belt trees' own ground squares (each at its tree's level, over the new floor) are not laid inside a wood any more - only at its edge (sea, field, a map beside: there they closed the seam, a line of sky through the water on Route 104 without them) (voxel_tree.c sBeltNoGround; WJPC_BELT_TREE_SQUARES=1: as before); the wood's floor darker (0.35, WJPC_WOOD_FLOOR_SHADE). Gap scan vs before 22b (34 north + 38 south views): Route 110 11310 -> 0, Route 109 4504 -> 69, Fallarbor 4888 -> 1430, Route 110 south 3773 -> 482; new small: Route 103 north woods 482 px far up, two 560-616 px slivers at the horizon's top edge (Littleroot, Route 101 south). Picture `docs/polish_reports/VERDANTURF_WEST_WOODS_2.png`.
  - 22b B7 Route 104 west: edge fill W rows 40-79 water 0x170 (`add_relief_edge.py pc_data/voxel/relief.bin 20 W 0x170 40 79`) - open sea past the map's west sea, as Route 117. Rock spikes: looking.
  - 22b B7 Route 104 sea rocks: the slivers were the sea stack's optional corner (General tile 69 in palette 0 - the water's outline drawn over a shallow, Emerald 3DS voxel_props.py "sea_stack") modelled as a thin upright piece off the stack's north-east. Left out of the model now (3ds_port/scripts/voxel_props.py; WJ_SEA_STACK_CORNER=1 keeps it). Donor buildings.bin generated in full (5 min) and the 25 layouts with sea stacks spliced whole into pc_data/voxel/buildings.bin (`splice_buildings.py --layout` for 6 7 9 16 19 20 21 22 23 24 25 31 38 40 42 43 44 45 46 47 48 49 50 263 319; each checked first: the donor's placements of it at the same places as ours). Picture `docs/polish_reports/R104_SEA_ROCKS_before_after.png`. Whoever regenerates buildings.bin keeps this (the spec change is in 3ds_port).
- **Brennan 2026-11-22 17:01** (picture `docs/polish_reports/brennan_2026-11-22_1701.png`, Verdanturf's west woods after the floor): "There shouldn't be open grass/snow blocks sitting in the middle of that forest corner ... half-buried tree tops poking out of that open grass patch ... Fill that entire red-box area with full-height 3D trees (matching the dense forest immediately to the left)".
  - 22b: a belt tree stands on the wood's floor under it now (the mean of the floor's corners over its cells), not at its own cell's level - no tree sinks into the floor where the wood climbs (voxel_tree.c; WJPC_BELT_TREE_OWN_LEVEL=1: as before). Picture `docs/polish_reports/VERDANTURF_WEST_WOODS_3.png`. Left: some floor shows between the small trees by the rock, top right of the box.
- **Brennan 2026-11-22 17:14** (repeat of 17:01, same picture): fill the red box with full-height trees, no open grass/snow blocks or half-buried tops. Also: "keep snow on small sea rocks i like that idea"; "please provide me a picture of each fix that you fix so i can keep tabs on whats being completed".
  - 22b: the wood's floor is laid in the wood's own drawing (the cell's border metatile: crowns), not its grass, so between the trees it is forest (voxel_mesh_builder.c WoodFloorTile; WJPC_WOOD_FLOOR_GRASS=1: grass); the trees keep their own level (standing them on the floor, 17:01's change, opened the sky at the horizon south of Littleroot/Route 101 - off now, WJPC_BELT_TREE_ON_FLOOR=1 to try). Gap scan vs before 22b: no new gap past the two small ones noted (Route 103 499 px far up, Littleroot south 560 at the top edge). Picture `docs/polish_reports/VERDANTURF_WEST_WOODS_4.png`.
  - 22b D2/B4 Route 119 flickering tree rows: the belt trees' ground squares lay 1/64 tile over the forest floor (the test machine: 68 overlapping flat faces in the row south of Fortree) and fought with it in the depth buffer far from the camera. Raised to 1/16 now (by the water still 1/64 - raised more they left slits of sky along Route 104's woods) (voxel_tree.c; WJPC_BELT_TREE_RAISE). Overlaps within 1/8: 0. Gap scan: unchanged. Picture `docs/polish_reports/R119_TREE_FLICKER_before_after.png` (a still can't show flicker: it counts the fighting faces). Littleroot south view's top-right corner gap (560-6812 px) varies run to run - not this change; to look at.
  - D1 Weather Institute east wall: not reproduced (the test machine draws it solid from his spot, 1920 and 2560 wide) - asked him.
- **Brennan 2026-11-22 18:28** (D1 close picture `docs/polish_reports/brennan_2026-11-22_1828_institute.png`): the Weather Institute's east end - a glass panel standing out past the wall. Reproduced on the 22a zip (its exe and voxel data, zoom 0, camera pitch 55 via WJPC_TEST_3D_PITCH, 1784x1330); the current build draws the end solid and rounded from the same spots. Not pinned down which change since 22a removed it (layout 35's placements, geometry and page texels are byte-identical in both buildings.bin; with 22a's buildings.bin the current exe shows it again). Asked him to check on the next zip. Picture `docs/polish_reports/WEATHER_INSTITUTE_22a_vs_now.png`.
  - 22b C3 Dewford north-east wedge: the diagonal of woods and shore was the belt past Route 106's east edge (Route 106 ends 10 cells east of Dewford, Route 107 has no map north). Edge fills, water 0x170: Route 106 E (layout 22) and Route 107 N (layout 23) (`add_relief_edge.py pc_data/voxel/relief.bin 22 E 0x170`, `... 23 N 0x170`). Picture `docs/polish_reports/DEWFORD_NE_SEA_before_after.png` (from Route 107 by Dewford).
  - C1 Route 103 line: not reproduced at 1920x1080 winter, zoom 7 and 0, standing near his spot (the cliff's diagonal step above it draws normally). Asked him for a closer shot.
  - 22b C5 flower shop: the three wooden stools turned models (round="lathe", as the Mart's jars) and the tall plant by the shelf a standing card (3ds_port voxel_building_specs.py flower_shop_room; in tools/voxel3ds/wj_2026-11-22.patch); room layout 117 spliced whole from a full donor. At the game's camera they look as drawn (the models are fitted to the drawing); they stand up when the camera turns. Pictures `docs/polish_reports/FLOWER_SHOP_STOOLS_before_after.png`, `FLOWER_SHOP_STOOLS_3d_view.png`.
  - C4 Rustboro sky hole: not reproduced (35 camera spots round the east woods, 1920x1080, current build and 22a: no hole inside the picture).
- **2026-11-22 19:20**: zip `WallysJourney-Polish-2026-11-22b.zip` sent (whole folder; exe and pc_data/voxel at ad75a690). Everything since 22a above is in it.

- 2026-11-22 19:31 (Brennan, zip 22b): "every single building across the entire game has suddenly reverted to flat 2D".
  Cause: the sea-stack splice (9aab9889, 17:04) and the flower-shop splice (ad75a690) copied the donor file's
  ground-patch start number on placements with no ground patches; that number was past our file's vertices, so the
  game's loader turned the whole buildings.bin down and every building fell back to its flat drawing. Fixed:
  splice_buildings.py writes 0 there (as dedupe_buildings.py already does), the 1777 bad numbers in buildings.bin set
  to 0, and the file deduplicated again (48.3 -> 43.7 MB, dedupe --verify passed). Before/after:
  docs/polish_reports/2026-11-22_buildings_restored_*.png.
- 2026-11-22 19:27 (Brennan): Settings - "remove ... Integer scaling, bilinear filter, interframe blend" (removed from
  the menu and forced off when the settings file is read) and "move 3D battles, 3D World, Gamma lighting into a
  folder named 'Looks'" (new Looks section after Video).
- **2026-11-22 19:45**: zip `WallysJourney-Polish-2026-11-22c.zip` sent (whole folder; exe and pc_data/voxel at b40e7869): 3D buildings back, Settings Looks section. Asked about the checkerboard blocks (19:34 report) - waiting on his answer.
- 2026-11-22 19:55 (Brennan): quick run (L) "pauses ... either makes it not auto run because of the shiny sprite or if
  something is intimidated". Cause: L only counted during a message or at the action choice, so an L pressed while a
  shiny sparkle or an ability pop-up (Intimidate) played was dropped. Now L pressed any time outside the action choice
  queues the run, and the messages before the choice move on by themselves once it is queued (battle_main.c,
  text.c). Picture: docs/polish_reports/2026-11-22_quickrun_shiny_intimidate.png. (The ~2 s hold after "Go! X!" is
  the same with or without a shiny: not changed.)
- 2026-11-22 19:55 (Brennan): Fiery Path "this back wall flickers when walking". Cause: the wall the renderer stands
  along a map's north edge (EdgeOverBelt, down to the far ground) stood in exactly the plane of Fiery Path's upright
  back cliff (two cells of face), so the two z-fought as the camera moved. The north edge wall now stands half a pixel
  behind the edge (voxel_mesh_builder.c; WJPC_EDGE_NORTH_IN_PLANE=1 restores). Gap test, every outdoor map's north
  edge (34 views) at 1920x1080 and 2560x1440: no new gaps (identical, one 2560 view 5119 -> 0). Picture:
  docs/polish_reports/2026-11-22_fierypath_backwall_flicker.png.
- 2026-11-22 20:50 (Brennan): checkerboard blocks "have stopped ... we can close that for now" (closed, no change).
  "Speed & Looks" renamed "Speed" ("yes it can be changed"). Picture: docs/polish_reports/2026-11-22_settings_speed_renamed.png.
- 2026-11-22 C6 (Brennan 13:38 and 20:59, summary picture: shiny Modest Toxtricity No. 0849 shows Amped; "he is
  modest and should reflect low key form shiny"): the sprites were right - it really was the Amped form. Cause: Low
  Key Toxtricity (and its Gigantamax) had the Amped form-change table, so the end of every battle turned a Low Key
  into Amped (gen_8_families.h; no other species has a table of another form - checked). Saves are corrected on
  loading: every Toxtricity in the party and boxes takes its nature's form (pokemon.c WJ_FixToxtricityForms, from
  CB2_ContinueSavedGame). (A first guess, that the shown nature differed from the one evolution uses, was wrong and
  undone.) Checked on his save: Low Key after loading and after a battle. Test aids: partyspecies, partynature,
  partylevel, evocheck, dumptox, fixtox. Picture: docs/polish_reports/2026-11-22_toxtricity_form.png.- 2026-11-22 21:17 (Brennan, C7): Fallarbor plateau "c, woods" (ideas picture fallarbor_plateau_ideas.png: A grove /
  B rocky / C woods / D mixed). Done: Fallarbor's north edge fill is its own soil wood (0x26B/26C/273/274, top 32 px,
  relief.bin via add_relief_edge.py). C7 background canopy: Fallarbor-tileset woods (Fallarbor, Route 113, Route 114
  borders) were flat 2D (22a) / a mat of small crowns (22b) - their cells are lower-row tree parts only (trunks
  with the next crown), never a whole 4-cell tree; they now stand cell by cell as inside a map (voxel_tree.c
  ownWood; WJPC_BELT_OWN_TREES_SMALL=1 restores 22b). A slit of sky down the new wood's floor: wood floor corners'
  way south was not over the cell's base where two maps' belts meet (bases 0 and 2) - fixed (voxel_mesh_builder.c;
  WJPC_WOOD_Z_OLD=1 restores). Gap test 1920x1080, 34 north + 38 south views: Fallarbor 1430 -> 1383, Route 113
  217 -> 156, Route 113 south 494 -> 37; worse: Route 115 north 69 -> 379 px (a speck at the very top corner of the
  screen, the far horizon). Picture: docs/polish_reports/2026-11-22_fallarbor_woods.png.
- **2026-11-22 21:47**: zip `WallysJourney-Polish-2026-11-22d.zip` sent (whole folder; exe and pc_data/voxel at c561716b): quick run with shiny/Intimidate, Fiery Path back wall, Settings "Speed", Toxtricity Low Key form, Fallarbor woods and 3D background forest. Checked the zipped exe starts with 3D buildings.
- 2026-11-22 21:54 (Brennan, Fallarbor north red box): "Raise the entire section ... level and flush with the top of
  the surrounding mountain plateau" and "Thin out & scatter the northern trees naturally ... small open patches".
  Done: Fallarbor's north fill top 32 -> 64 px (the cliff top's own height) and flagged flat (level for 10 rows, then
  rounded off as before) and sparse; Route 113's north fill sparse too. Edge-fill flags 8 (flat) and 4 (sparse) are
  new (voxel_relief.h/.c, add_relief_edge.py --flat --sparse). A sparse wood leaves out about half its trees by
  place, 6x3-cell clearings and single trees, never in the first rows by the map (voxel_mesh_builder.c
  VoxelMesh_WoodGap; WJPC_WOOD_DENSE=1: all); the clearings' floor is the wood's own soil/ash in the light
  (VoxelTree_OwnWoodGround). Gap test 34 north views 1920x1080: identical. Picture:
  docs/polish_reports/2026-11-22_N01_fallarbor_north_woods.png.
- 2026-11-22 22:03 (Brennan): overnight - work through every remaining fix; for each a BEFORE/AFTER picture and a
  short explanation; hold questions in a numbered list until he says "I am awake". Log: docs/polish_reports/
  OVERNIGHT_2026-11-22.md.
- 2026-11-22 21:56 (Brennan, Route 114 west, three red boxes: diagonal stretched cliff ribbons, a drop into open
  water, a sky gap; "Extend the snowy mountain plateau and scattered mountain trees smoothly outward to the west at
  matching elevations"). C8 too. Cause: Route 114's west border was its own border block (Fallarbor's wood) with no
  edge fill - the belt's rounded mountain blended Route 114's 32-128 px edge with Route 115's sea level (Route 115's
  border is the sea): long stretched slopes down into the water. Change: Route 114 west fills (relief.bin) - rows
  0-9 its wood, rows 10-34 the mountain ground 0x241, both 56 px, rows 35-79 0x241 at 128 px, all flat; Route 115's
  north edge (cols 16-39) 0x241 at 112 px; a field point under a flat fill stands at its top (voxel_mesh_builder.c
  FlatFillPoint, WJPC_FLAT_FILL_FIELD_OFF=1: as before); flat fills level for 24 rows (was 10). Gap test 34 north +
  38 south views 1920x1080: Route 114/115 unchanged; Fallarbor and Littleroot vary run to run (checked: same with
  and without). Picture docs/polish_reports/2026-11-22_N02_route114_west.png.
- 2026-11-22 C7 rest: the four rocks by Fallarbor's Contest Hall (Fallarbor 0x223, at 5,6 5,7 11,6 11,7) are rock
  mounds as Rusturf's (his pick D), card at (0,32) of trees.rgba5551 (add_rock_cards.py --only-new), soil 0x279
  under them (voxel_tree.c; WJPC_FLAT_FLOOR_ROCKS=1: flat). The "Route 113 north-west sky gap and cliff cut" of his
  picture 7 is Fallarbor's north edge on 22b - closed by 22d's wood floor fix and N01. Picture
  docs/polish_reports/2026-11-22_N03_fallarbor_contest_rocks.png.
- 2026-11-22 C9 Meteor Falls (1F 1R, his picture 10): spikes - each cell of a diagonal ledge was its own east-west
  ramp and the next row's ramp started a cell further west, so their shared edges differed by 2-8 px and the renderer
  stood a thin triangle in each seam; welded: a lattice point shared by cells within 8 px takes the highest, only
  round the ledge tiles (tools/voxel3ds/weld_relief_seams.py --tiles 212,213,21a,232,23f,23e,216,22a,215,228;
  unrestricted it stood new fins at the south-west drips). Floor rocks (0x20E, 0x20F, 0x21F) are rock mounds (cards
  16,32 and 0,48). Craters (0x282/283/28A/28B) have their rim raised round the bowl (voxel_mesh_builder.c
  EmitCraterRim; WJPC_FLAT_CRATERS=1: flat). Not yet: the void under the bridge's east end, the dark upright panels
  by the south-west drips. Picture docs/polish_reports/2026-11-22_N04_meteor_falls.png.
- **2026-11-23 06:30**: zip `WallysJourney-Polish-2026-11-23a.zip` sent (whole folder; exe and pc_data/voxel at 62ba7667): the overnight fixes N01-N04.
- **Brennan 2026-11-23 06:28** (on the overnight pictures): (1) Route 114 west plateau: "Scatter some trees, let me see what it looks like." (2) Meteor Falls rocks: brighten them, to a darker grey (lighter than now, still grey); "the stairs are shooting upright. These need to be fixed to be actual stairs." (3) Meteor Falls dark diagonal rock pieces: "Try redrawing them to plain lighter rock." (4) "Take over the falling leaves speeding up from Project Aria. This will be the only thing we take over from Project Aria." (5) Fallarbor, red arrow (the ground behind the town's north-east cliff): raise it level with the top of the front cliff wall, no drop behind the ridge, flat and seamless, and thin its forest as the circled (already thinned) area.
- 2026-11-23 N05 falling leaves under fast-forward (taken over from ARIA, only this - WORK_CLAIMS): the leaves moved
  one step per game frame, so fast-forward ran them 2-20x as fast, and its batches (as many game frames per picture
  as the PC manages) made that speed jump about. They now move by real time: each game frame 1/speed of a normal
  frame's fall, sway and breeze, a new one every 16 normal frames of real time (wally_journey.c, leaves only;
  Platform_GameSpeedQ8 in sdl2.c measures the game frames per real 60th over a quarter second;
  WJPC_LEAVES_GAME_SPEED=1: as before). Measured (test "leaflog"): fall per real frame 0.62 px at 1x, 0.62 at 4x,
  0.61 at 10x (before: 0.62 / 2.49 / 6.22); six leaves on screen throughout. Picture
  docs/polish_reports/2026-11-23_N05_falling_leaves_ff.png.
- 2026-11-23 N06 Fallarbor north-east (06:28 red arrow): the ground behind the ridge was Route 113's north fill
  (its ash wood at 32 px, level 0) behind Route 113's west plateau (48 px) - a drop of three levels; Fallarbor's own
  north fill stood a level under its cliff top (64 for 80: top = (cliff + 2 courses) x 16). Now Fallarbor N 80 px
  and Route 113 N cols 0-12 (its plateau) Fallarbor's soil wood at 80 px, flat and thinned (relief.bin). Edge fills
  are taken first match first: add_relief_edge.py now puts ranged fills before whole-edge ones. Gap test 34 north
  views 2560x1440: 4758 -> 4759 (Fallarbor's run-to-run speck). Picture
  docs/polish_reports/2026-11-23_N06_fallarbor_ne_level.png.
- 2026-11-23 N07 Meteor Falls (06:28 answers 2 and 3): stairs - its one-wide rock stairs (0x202, 10 flights in 1F 1R)
  were not known as stairs, so each stood as a steep upright slab; now found as flights (voxel3d_pc.c
  Port_LayoutSecondaryStair) and stood out in front of their face (Port_LayoutStairsOut: recessed, each was a dark
  pit in the narrow rock). Dark diagonal rock by the bridge's east end (8 cells, 0x215/0x228/0x218) drawn as the plain
  rock 0x23C (voxel_mesh_builder.c kArtSwap). Floor rocks' cards 1.3x brighter (add_rock_cards.py BRIGHT, --redo).
  Picture docs/polish_reports/2026-11-23_N07_meteor_falls_stairs_rock.png.
- 2026-11-23 06:59 (Brennan, south-west of Fallarbor: "looks like trees are spiked"; there in 22d too): Route 114's
  staggered wood of Fallarbor's own trees is marked cliff/shelf in its regions though the relief is level, so its
  trees leant steep ("against rock") while Fallarbor's beside them stood normally - the crowns crossed and showed
  straight cut lines along the map seam. An own tree with a tree behind it now leans steep only for relief that
  climbs (voxel_tree.c AgainstRock; WJPC_OWN_TREE_ROLES=1: as before). Picture
  docs/polish_reports/2026-11-23_N08_fallarbor_sw_trees.png.
- 2026-11-23 07:00 (Brennan): "Add a little bit more falling leaves" - 6 -> 10 on screen (wally_journey.c
  FALLING_LEAF_COUNT, POLISH's leaves); measured 9.5 on screen at 4x fast-forward.
- 2026-11-23 06:28 item 1 (Brennan, Route 114 west plateau: "Scatter some trees, let me see what it looks like"):
  small trees (the General's 0C7, as the ledge trees - snowy conifers in winter) stand in loose groups on the plateau
  (4x3-cell patches, about two in five wooded, a third of their cells a tree), only where the ground is flat, never
  within two cells of another map's belt or a fill of another height. Edge-fill flag 1 (scatter) on a plain ground
  fill now means this (voxel_mesh_builder.c VoxelMesh_LedgeTree; WJPC_NO_PLATEAU_TREES=1: none). relief.bin: Route
  114 W rows 10-79 and Route 115 N cols 16-39 flagged. The ground is untouched (a first try that turned the fill into
  a wood made the ground rise in a ridge with stretched trees at the Route 114/115 seam). Picture
  docs/polish_reports/2026-11-23_N10_route114_plateau_trees.png.
- 2026-11-23 C9 rest (Brennan 2026-11-22, Meteor Falls lower-left box: "two thin upright vertical wall panels are
  sticking out sideways from the cliff - remove/align them flush with the rock wall"): the yellow drips on the cliff
  by the south-west stairs (1F 1R cols 1-3 and 8-9, rows 23-26) had their wall face one row late - the drip's top row
  flat, its pool row the face's bottom - so each stood a row out from the wall beside it, its dark sides the panels.
  Every other drip in the cave starts its face on its first row. Those five columns take the next row's heights
  (tools/voxel3ds/raise_relief_run.py, relief.bin): now flush, the pool lying on the floor. The jog left of col 3 and
  right of col 9 stays - the 2D map draws the cliff edge a row further south there. Picture
  docs/polish_reports/2026-11-23_N11_meteor_falls_drips.png.
- 2026-11-23 07:39 (Brennan on N10: "match the trees with the surrounding ones so it looks the same. I like the
  grouping"): the plateau's scattered trees are Fallarbor's own lone tree (20E-20F, two cells wide, as Route 114's
  own), same groups, on the plateau's ground (no soil square) - voxel_mesh_builder.c VoxelMesh_PlateauTree (left
  cells on even columns, flat over both cells), voxel_tree.c (WJPC_PLATEAU_TREES_SMALL=1: N10's small trees).
  Picture docs/polish_reports/2026-11-23_N12_route114_plateau_own_trees.png.
- 2026-11-23 07:39 (Brennan): 10 falling leaves - closed. Meteor Falls pale bridge rock - good. B3/B4/B5 marked off
  until he brings them up again. C1/C4/D1: try again as on his GPU; if not found he will look later.
- 2026-11-23 C1/C4/D1 re-checked "as on his GPU": his cfg (resolution=4 supersampling, 4x anti-aliasing), the crack
  fill off (WJPC_NO_CRACK_FILL=1, so any sub-pixel crack shows), model faces read 0.1 px out (WJPC_UV_SIM_ERROR=0.1),
  winter, 1920x1080 and 2560x1440, sky shown magenta (F7), from his own framings (found from his 13:38 pictures:
  Route 103 x 66-72 y 12; Rustboro 32,57 / 31,58 / 30,56; Route 119 institute 9-14,33-35): no sky pixel anywhere, no
  line on the snow under Route 103's cliff stairs, the institute's east end solid. Rustboro's pale strips between the
  crowns are the snow floor in the light. Left for him to bring up again with a closer shot.
- 2026-11-23 08:20 (Brennan, on N06's picture, circle south-west of Fallarbor: "The slope mountain doesn't look
  natural it looks like it's falling this needs to be horizontal just like the rest. There's also a few trees that
  weren't changed. Change these to the surrounding trees"): the woods south of Fallarbor are split on a diagonal
  between Fallarbor's belt (rounded off, falling to 1.5 levels under the town) and Route 114's (following its
  mountain edge up to 2.8 levels over) - the halves of trees on the diagonal stood at different heights, the cut
  lines. relief.bin: Fallarbor's south fill flat at the town's level (32 px, flags 8); a new Route 114 east fill (rows
  20-79, Fallarbor's wood, 64 px = the same height, flat). A flat fill lower than its map's edge (Route 114's
  mountain climbing to 4 levels) no longer takes the edge's way south (its trees stood stretched off their ground;
  the thinned woods keep it, voxel_mesh_builder.c VoxelMesh_BorderLevel, WJPC_FLAT_FILL_EDGE_SHIFT=1: as before).
  Every tree there now level and alike. Gap test (6 views, 1920x1080 and 2560x1440): no new gaps, two fewer.
  Picture docs/polish_reports/2026-11-23_N13_fallarbor_sw_level.png. Asked which "3 red boxes" (one circle came).
- 2026-11-23 08:20 (Brennan): C1, C4, D1 closed for now - he brings them up again if they come back.
- 2026-11-23 12:18 (Brennan, on N12's picture, 3 red boxes, Route 114's west: "The slope mountain doesn't look natural
  it looks like it's falling this needs to be horizontal just like the rest. There's also a few trees that weren't
  changed. Change these to the surrounding trees"):
  - the slope: west of Route 114 two maps' fills met on a diagonal - Route 115's north (9 levels) and Route 114's
    plateau (3.5) - a long ramp falling across it. Route 115's north fill is now the plateau's height (relief.bin
    31 N cols 16-39: 56 px) except its first rows by Route 115 (reach 4: 128 px = Route 114's mountain, 8; reach 5:
    112 px = 7), and Route 114's west fill row 35 at 7 (144 px): the plateau level to row 34, then two straight
    ledges up to the mountain in line with Route 114's own (row 35 at 7, 36 on at 8). New: an edge fill's top u16
    holds its reach in bits 10-14 (voxel_relief.c EdgeFillOut; add_relief_edge.py --reach).
  - where two flat fills of different heights meet each cell keeps its own top, a wall of rock up the step and the
    lower land's ground to its foot (voxel_mesh_builder.c FlatFillCell, FlatCellCorner; WJPC_FLAT_STEP_RAMP=1: the
    old one-cell ramp, a band of squeezed ledges). By a map's edge such a cell's corner takes the map's ground in its
    own row: the "spikes" by Route 114's west cliff (a sliver of ledges up to the higher of two map cells) gone.
  - the trees: the ledge trees by the plateau's woods (the General's small pine) are Fallarbor's own lone tree too
    (voxel_tree.c VoxelTree_OwnLoneLedge, as N12's plateau trees; not Route 113's ashen map).
  - left: the plateau's own drawn cliff corners by the river (Route 114's map, cols 0-6) are its own ledges.
  Picture docs/polish_reports/2026-11-23_N14_route114_west_level.png.
- 2026-11-23 13:00 (Brennan, on N14's picture, red box by the river at Route 114's north-west: "Looks to be some
  mountain overhang ... This needs fixed"): the plateau (3.5 levels) meets Route 114's west edge where the map
  stands at another height - its mountain corner (7, rows 0-14) and the river's bank (2, rows 15-19). The field's one
  cell between them was a steep ramp, top and foot each at their own way south, leaning out over the bank. Now a
  flat fill's cell stays level to the map's edge and a wall of rock stands there from the map's ground to the fill's,
  each end where it stands (as the map's own walls) - over the map by more than a quarter level, or under it by more
  than one (a half-level lip stays a gentle ramp). Judged by every map cell at a corner so the two cells sharing it
  agree; only beside a map's west or east edge (by Route 115's north edge, and on the woods' floor, walls opened sky -
  the gap test). voxel_mesh_builder.c FlatEdgeRise; WJPC_FLAT_EDGE_RAMP=1: the ramp, as before. Gap test (12 views at
  1920x1080 and 2560x1440, 34 north + 38 south edge views at 2560): no new gaps; the last 3-7 px at the new wall's
  foot closed 2026-11-23 16:22+ (the wall reaches an eighth of a level under the ground it meets). Picture docs/polish_reports/2026-11-23_N15_route114_overhang.png.
- 2026-11-23 16:44 (Brennan, "fix them yes", three small spots from the sea-route sweep):
  - Route 127 (relief 43, rock at x34-35): the rock's south tip rows 27-28 were laid falling the wrong way (under the
    sea, -16 px) against row 26's ridge - its walls stood as a dark green band. Rows 27-28 now carry row 26's ridge
    on and round it off into the sea.
  - Route 133 (relief 49, left rock): the rock was two levels (x12-20 at 32 px, x20-25 rows 7-9 at 16) and the
    corner cells between them were ramps facing the wrong ways - dark slanted faces and a green-topped box. The
    rock is one level now (the east part's heights doubled, cells (20,9)/(20,10) re-laid to meet both sides, cut
    (20,8) as its west neighbour's).
  - Route 106 (x41 row 17 notch under the cliff): the dark patch is the shadow of the tree right in front (the
    lighting's crown at x41 row 18; the only open rock its shadow lands on). Left as is; asked.
  Gap test (5 views, 1920x1080 and 2560x1440): no sky. Picture docs/polish_reports/2026-11-23_N17_sea_rocks.png.
- N18 2026-11-23 17:17 (Brennan, picture of 17_sea_rocks with two red boxes on Route 133's left rock: "fix these two
  things in the red boxes they still persist"):
  - Big box (dark band along the base of the rock's south face): the south row (relief 49, cells x15-19 row 10)
    stepped 32 -> 16 -> 0 and the walls of the 16 -> 0 step came out fully dark. That row now slopes straight from the
    rock top (32) into the sea (0); (20,10) re-laid to meet it. (Tested first: not the sea's reflection, not shadow.)
  - Small box (blue dashes along the rock's north edge under the round boulder): the north-edge cuts on row 8 (x15-20,
    variant 257) carry a strip of sea along their top, seen as a blue line where the boulder stands behind. Those
    cells are now plain block-wall cuts and draw the plain rock top (0x0DF, kArtSwap in voxel_mesh_builder.c); the
    rock's north-east corner moved one cell west to (19,7) (relief 32 + the old (20,7) cut, art 0x15E) and (20,7)
    takes the edge art 0x157 and (21,7)'s cut. WJPC_NO_ART_SWAP=1 shows the old art.
  - Left: a few pixels of light glint at the boulder's own lower-left foot (the boulder model meeting the sea). Raising
    row 7 under it made a large blue wedge instead, so not done; asked.
  Gap test (5 sea views + 4 views round the rock, 1920x1080 and 2560x1440): no new sky. One view from the rock's east
  (warp 48 26 9, after another warp) shows magenta in the screen's far top-right corner - the same with the old data,
  so not from this change. Picture docs/polish_reports/2026-11-23_N18_route133_boxes.png.
- N19 2026-11-23 17:55 (Brennan, the N18 "after" picture with two red boxes on Route 133: "fix these sections"):
  both are a single tile on a rock standing two levels (32 px) where the rest of the rock is one level (16 px) -
  from the first 3D data (the 0x0B4 tile at the rock's end), no later fix.
  - Middle rock's east tip (relief 49): (49,16) 32 -> 16; its east ramp (50,16) now 16 -> 0 with (51,17)'s cut;
    (49,17) and (49,18) re-laid to meet the west ledge (48,17)'s slope and the tip on every side (a dark wall triangle
    stood there once the tile was lowered).
  - Bottom rock's west end: (34..36,26) and (36,27) 32 -> 16, (33,26)'s ramp now 0 -> 16 - the raised flat box is gone.
  Gap test (5 sea views + 4 round the rock + 3 at these tips, 1920x1080 and 2560x1440): no new sky. The view from
  warp 48 46 20 shows the map's far edge as sky in its top-right corner (10836 px at 1920) - exactly the same with the
  old data. Picture docs/polish_reports/2026-11-23_N19_route133_tips.png.
- N20 2026-11-23 18:06 (Brennan, the N19 "after" picture, red box on the bottom rock's south side: "still a section
  left in red box"): the tile east of the lowered west end, (37,27) in relief 49, still started its east-falling ramp at
  the old 32 px, so a 16 px wall panel stood up beside (36,27) (16 now). The ramp is 16 -> 0 now, like the ramp on the
  north tile above it. Left: a hairline of shadow where the slope's foot meets the shallow water (there before too).
  Gap test (15 views, 1920x1080 and 2560x1440): no new sky. One view from warp 48 38 31 shows 89 px of sky (161 at
  2560) by the two small rocks in the shallows further east - exactly the same with the old data; asked.
  Brennan 18:18: "thats all on that one" - Route 133 closed; the small-rocks sliver and the hairline left as they are.
  Picture docs/polish_reports/2026-11-23_N20_route133_panel.png.
- 2026-11-23 18:34 (Brennan, region-wide audit request; his full list: terrain/sky gaps, player grounding, flicker /
  shadows / seams, 2D-to-3D, area transitions; plus a numbered list of every open item with a picture each).
  - N21 player grounding: "the player's feet sink into the ground while running and then pop back out when standing
    still. Keep the player's feet cleanly on top of the surface both in motion and while stationary." Cause: a card
    ended at the standing picture's feet for every frame; Brendan/May's walk and run strides draw the feet a row
    lower (pads walk 1,1,1,0,0,0,0,0,0, run 2,2,1,1,1,0,0,0,0), so a stride's feet were cut off, and the run's own
    standing pose stood a row up. Now each frame's own feet stand on the ground (voxel_entities.c FrameFootPad; only
    frames within a row of the standing pose; WJPC_FOOT_BOB=1: as before). Every walker (player, people) alike.
    Picture docs/polish_reports/2026-11-23_N21_feet_running.png.
  - Region audit, first results (report page "Hoenn 3D Audit" sent to Brennan; scratchpad report/build_items.py):
    sweep of all 518 Hoenn maps (body: tools/pc/gapscan + maps list; gapscan.py now also writes holes inside the scene,
    <name>.cnt.holes) at 1920x1080, outdoor again at 2560x1440. Holes found (not fixed yet): Ever Grande east cliff over
    the sea (seam with the terraces east of the map, x 38-40 rows 53-55; relief edits there do not reach it - renderer
    edge join), Route 131 rock-wall seam, Route 118 two slits at tree bases by a cliff edge, Route 112 diagonal slit
    (the 11-22 pinholes), Route 103 north woods wedge and south woods slit, Mauville tree-base slits, Pacifidlog sliver.
    Far screen corners show sky at his widest zoom (asked again; 11-18 he said test-only). Crossing 8 map edges: no
    empty-sky flash. Double-surface scan of every map (tools/voxel3ds/coplanar_all.py): room props' backs against walls
    (hidden), water layers (intended), a few rock-mound rims / tree squares at ground height. 2D-to-3D: rooms have
    furniture models (the 3DS "walls only" list is out of date for us); caves and underwater maps have no hand-made
    relief or models but their walls, ledges and trenches stand in 3D (built from their tiles - checked in the sweep
    pictures); still flat inside: detail (Mt. Pyre's gravestones, floor rocks, seaweed). No models at all: Oceanic
    Museum, Champion's room, Fossil Maniac's tunnel, Trainer Hill floors, Southern Island, Birth Island harbor. Asked. Old POLs 2/3/4/8/11/13/14/24/28/30/37/40/41/43/44/45 never ticked: asked to close.
  - N22 Route 118 (audit): two slits of sky by the tree bases on the grass terrace west of the river (south edge view
    20,16). Found with the new pick tool (tools/pc/gapscan/pick.py: which 3D faces lie round a pixel, from
    WJPC_DUMP_TERRAIN_ALL + WJPC_DUMP_MVP; the game now also writes <mvp>.origins, where each map is drawn): cells
    (4,13) and (6,14) are small relief bumps (0-6 px) under trees; a tree's ground square replaces the cell's ground and
    lies flat at the cell's centre height, so beside the flat neighbours it floated open. Both cells flat now
    (relief.bin layout 34). Gap test Route 118 (7 views, 1920x1080 and 2560x1440): 0 everywhere (was 276 and 187).
    Picture docs/polish_reports/2026-11-23_N22_route118_slits.png.
- 2026-11-23 21:03 (Brennan, answers on the "Hoenn 3D Audit" report, his words):
  - #19 Ever Grande east cliff hole: "fix this issue". #20 Route 131/Pacifidlog seam: "fix this issue, use the sea
    around it." #22 Route 112 west-edge slit: "fix this make it form naturally". #23 Route 103 north wedge + south
    slit: "fix both of these issues, making the forest look natural still."
  - #25 far screen corners: "build the background further out, so that no sky is shown."
  - #26 Verdanturf snow lanes: "if you cant spot it we can move past it." #27 flicker: he keeps an eye out.
  - #28 transitions: "sometimes when going from route to city the right or left side of the screen will be blue sky
    for a frame or two then the rest of the map loads, this needs to be seamless when running from area to area so
    there is no missing frames or skipping of any kind. what i was noticing the area running into was taking too long
    to load instead of instantly."
  - #29 caves: "make all detail inside caves 3D, hand tune all of them." #30 rooms: "just make sure any thing in a room
    or house is 3D." #31 underwater seaweed: "stand them up like tall grass."
  - Closed: #1-#12 (B3, B4, B5, C1, C4, D1, Meteor Falls stairs, POL-2, POL-3, POL-4, POL-8, POL-11/14) and #14-#18
    (POL-24/30/43, POL-28, POL-37, POL-41, POL-44) - "if it pops up again i will let you know". Open: #13
    (POL-13/40/45 background mountains) "keep this open for now".
  - "after these send me the newest zip file".
  - 21:05: "send me a zip file before you do #29, #30 on the list, make the bigger projects for last." 21:37: "you
    can send the zip file right now, then continue onto everything else as you have been." Sent
    WallysJourney-2026-11-23-audit.zip at 21:40 (build c14b19d6 + make_package fix: feet, Route 118, Route 133, #28).
  - #28 done (c14b19d6): not reproduced on walking crossings here (11 crossings pictured every frame). After a warp
    the maps not built yet were built in the order of the current map's connections, not by distance (Route 102's
    west end: Oldale built before Petalburg 7 tiles away). Now the map underfoot, then nearest the player first
    (WJPC_BUILD_ORDER_OLD=1: old order). WallysJourney_stalls.txt now writes "MAP HIDDEN" (a drawn map dropped for a
    frame, with the reason) and "MAP LATE" (a map within 16 tiles drawn late, frames and reason), so his log says
    what happens on his PC if he sees it again.
  - N23 / #25 done: the background (belt) is built 56 tiles out instead of 40 (Mt Pyre stays 64). Running east on
    Route 121 at 1920x1080 the top-right corner showed sky in 16 of 25 frames at 40, none at 56; Ever Grande's north
    corners gone (only the #19 hole is left). Corner views at 1920x1080 and 2560x1440: 0 everywhere except that hole.
    Cost: about twice the belt pieces, built a few a frame; the worst belt frame on the test box was not higher (23 ms
    vs 36 ms). Picture docs/polish_reports/2026-11-23_N23_background_further.png.
  - N24 / #31 done: the dive areas' seaweed stands up like the tall grass. Only two seaweed metatiles in the game:
    Underwater tileset 0x201 (Route 126) and 0x281 (Route 124, darker palette); each is a 16x16 card in
    trees.rgba5551 ((96,48) and (112,48), tools/voxel3ds/add_seaweed_cards.py: the drawing less the trench floor's
    colours) leant back at the tall grass's 50 degrees, one tile long, so a diver in it is covered to the waist from
    the front. The floor under it is the trench floor next to the patches (0x216 / 0x2A9). voxel_tree.c
    EmitSeaweedCard. WJPC_SEAWEED_FLAT=1: flat, as before. Picture docs/polish_reports/2026-11-23_N24_seaweed.png.
- 2026-11-23 21:46 (Brennan, new bug): at 4x fast forward "the player character skips/jitters rapidly back and forth
  instead of moving smoothly across tiles - it looks like the player model is chasing its own shadow ... at 1x, 2x,
  3x, or 4x gameplay speed, the player (and camera/shadow) must advance 100% smoothly and continuously forward at that
  exact speed multiplier - with zero backward snapping, rubber-banding, or shadow-chasing jitter."
  - N25 cause (sdl2.c main loop, voxel_gl.c Voxel3D_Redraw, voxel_entities.c InterpClose): fast forward draws only
    the last game frame of each batch (4 at 4x on a 60 Hz screen), and the refreshes ease between the last two drawn
    frames - but by how far into ONE game frame the clock is (accumulator / dt), so each refresh landed anywhere in
    the batch: uneven steps. And a person moving half a tile or more between drawn frames was not eased at all (taken
    for a warp) - running at 4x is exactly half a tile per 4 frames - while the camera was eased: the player lurched
    ahead of the view and back on each refresh.
  - Fix: sdl2.c counts the game frames between drawn frames (sDrawSpan); the refresh is eased
    (span - 1 + t) / span of the way, a steady one game frame behind the game at any speed (span 1, normal speed: as
    before). The camera's and the people's "jump, don't ease" limits grow with the span (voxel_gl.c
    Voxel3D_SetDrawSpan, voxel_entities.c VoxelEntities_SetDrawSpan). WJPC_FF_EASE_OLD=1: the old easing.
  - Not reproduced on the test machine (software 3D under Wine: too slow to run 4x with a high refresh rate). The
    loop was worked out refresh by refresh (60/144/240 Hz, 1x-4x): old steps 0.1-8 game frames a refresh at 60 Hz 4x
    and the player up to 8 px ahead of the view; new 3.9-4.1, player on the view. Test aids: WJPC_EASE_LOG=file
    (each refresh's game frame, span, easing), script "ff N" with WJPC_SCRIPT_REALTIME=1 (the real loop's fast forward).
    Picture docs/polish_reports/2026-11-23_N25_ff_smooth.png (the worked-out loop, not a screenshot).
- 2026-11-23 N26 / #20 done (Route 131 / Pacifidlog seam, "use the sea around it"): after Sky Pillar opens Route 131
  is drawn with LAYOUT_ROUTE131_SKY_PILLAR (relief.bin layout 319, Brennan's save has it). Its metatiles are Route
  131's everywhere but the Sky Pillar (x 23-51, rows 0-22), but its relief was generated apart: the rock shoal by
  Pacifidlog lay flat at sea level while Pacifidlog's half (and Route 131's own layout 47) rises in 16/32 px terraces -
  a cliff straight down the map seam, with sky through its side. Layout 47's relief cells and cut records copied to
  319 for the shoal (x 0-12 rows 30-37, x 0-17 rows 38-39, same metatiles only; tools/voxel3ds/
  relief_copy_same_cells.py). Not the whole map: 47's narrow sea inlet east of the shoal (x 13-15 rows 36-37,
  lowered water) drew dark slabs and holes, so 319 keeps its own there. Also: two pre-existing slivers at the shoal's
  south-east end (cells 16-18, 38-39) gone. Renderer: a west/east seam's walls now also close the stretch between two
  rows where the next row south is drawn a row further south (voxel_mesh_builder.c EmitSeamSkirt;
  WJPC_SEAM_ROW_GAP_OPEN=1: as before) - that alone closed the hole, the relief makes the shoal one piece.
  WJPC_SEAM_DUMP=1 (test aid) prints each seam cell's two edges. Gap test, 5 views round the shoal, 1920x1080 and
  2560x1440: 0. Picture docs/polish_reports/2026-11-23_N26_route131_seam.png.
- 2026-11-23 22:13 (Brennan, picture of Pacifidlog's rock shoal, red box round its south front over the sea): "this
  needs to be the same texture as the surrounding rock". N27: the front is the map's edge closed down to the sea
  (voxel_mesh_builder.c EdgeOverBelt) in the map's commonest cliff wall (VoxelRelief_FaceTile); Pacifidlog's is
  0x070, a slope's side with a green edge - tiled along the front, green stripes - while Route 131's part of the same
  rocks uses the plain cliff face 0x079. Pacifidlog's face is now 0x079 (voxel_relief.c, after the face tiles are
  counted; WJPC_PACIFIDLOG_FACE_OLD=1: as before). Picture docs/polish_reports/2026-11-23_N27_pacifidlog_rock_face.png.
- 2026-11-23 N28 / #19 done (Ever Grande east cliff, "fix this issue"): the hole is inside Ever Grande (relief.bin
  layout 9 - the earlier tries were on layout 8, Sootopolis, by a wrong index, and were not kept): cell (39,54) at
  the map's east edge slopes a level down to the east, the cell south of it (39,55) is flat; a sloped edge is drawn
  a row further north where it is lower, so a triangle opened between the two at the map edge, over the sea. (39,55)'s
  north rows now slope as (39,54)'s south row does (-176..-192, then -176..-184, then flat): the two meet. Also: Ever
  Grande's background radius 64 (as Mt Pyre's, voxel_gl.c): from (30,50) the far top-right corner still showed sky at
  56 (537 px at 1920x1080, 951 at 2560x1440). Gap test, 6 Ever Grande views, 1920x1080 and 2560x1440: 0, except a
  pinhole of 2-5 px by the right waterfall (cells 26-27, rows 66-68; a separate small one, open).
  Picture docs/polish_reports/2026-11-23_N28_evergrande_cliff.png.
- 2026-11-23 23:10 status of #22 / #23 (not fixed yet; notes for whoever picks them up):
  - #22 Route 112 west edge slit: world x=0 (Route 112's column 0), rows ~14-16.7, at the height of the edge (18
    levels). Confirmed by projecting the edge onto the picture (tools/pc/gapscan/pick.py's matrix). Beside it the
    field (EmitFieldCell) at 17.2-17.9 at the cells' middles (EDGELIP debug, removed). Tried, no effect: removing
    the cut records of (0,15)-(0,17); WJPC_EDGE_LAND_WALLS=1; a lip of the edge's ground run out under the field
    (EmitSeamSkirt, both windings, sloped to the field's level). Next: find what the field lays at x=-1..0 there
    (the belt dump holds only part of the belt; WJPC_QUAD_TRACE does not see belt quads).
  - #23 Route 103 north wedge: belt cells x 38-39, rows -17..-22 (Route 103 at origin). The belt dump shows a strip
    x 37-38 flat at level 0 and the cells x 38-39 rising from ~0 to 5.7 levels at x=38: a 5.7-level step with no wall
    at x=38. WJPC_BELT_TREE_STEPS=1 / WJPC_FIELD_SOUTH_OLD=1 shrink it (716 -> 421 / 320 px), others no change. A wall
    from an own-wood floor up to the field (WoodFieldWalls) had no effect: the flat strip is not an own-wood floor and
    EmitFieldCell's dump (WJPC_FIELD_DUMP) prints no cells there - what lays it is still to find.
- 2026-11-23 23:15 Brennan (asked: keep digging at #22/#23 or move on): "Move on, come back later" - #29 caves and
  #30 rooms now, #22/#23 afterwards.
- 2026-11-23 N29 / #29 Mt. Pyre inside: the gravestones (Facility tileset 0x2ED/0x2EE/0x326/0x3D7, 264 in 1F-6F)
  stand as stones 9 px tall - rounded top, engraved front - one model per stone (spec mt_pyre_grave,
  tools/voxel3ds/mt_pyre_grave_spec.py; buildings.bin layouts 137-142 spliced). The back walls already stand. Left
  flat on purpose: the red warp mats and the dark floor hole on 2F (both are floor). Picture
  docs/polish_reports/2026-11-23_N29_mtpyre_graves.png.
- 2026-11-23 23:04 Brennan: "all caves should be 3D models, the mt pyre still looks to be 2D" - asked which parts:
  "Back wall painted" (from my picture). 2F test sent; his pick: "Yes, do all floors".
  - N30: Mt. Pyre 1F-6F walls as relief (spec mt_pyre_wall / MT_PYRE_ROOMS, tools/voxel3ds/mt_pyre_grave_spec.py):
    pillars and doorway frames stand at the wall's face, the lattice panels 4 px back, doorway openings recessed
    12 px, stairway alcoves 16 px (steps drawn on the alcove's back). Also the inner walls of 4F/5F/6F (the raised
    floors' fronts, the corridor wall on 1F). The wide flights through the 4F/5F/6F walls stay drawn on the face (real
    steps: a follow-up if wanted). Picture docs/polish_reports/2026-11-24_N30_mtpyre_walls.png.
- 2026-11-24 N31 / #29 the Cave tileset's floor detail: rocks and boulders (spec cave_rock) and Cave of Origin's red
  crystals (spec cave_crystal) stand as models in the 14 caves that had none (Granite Cave, Victory Road 1F/B1F,
  Desert Underpass, Cave of Origin, Seafloor Cavern Room 2, Shoal Cave stairs room, Artisan, Terra, Altering Cave):
  tools/voxel3ds/cave_detail_spec.py. A cave's models are not lit by the sun's facing (voxel_building.c UnlitCave:
  they came out black). Known: the models read a
  little paler than the same rock painted on the floor (Victory Road, Desert Underpass) - the floor's colour is not
  coming from the season (caves have none) nor the light (checked: the same shade); still to find.
- 2026-11-24 07:15 Brennan: "Can you show me what 3D stairs would look like Mt pyre?" - test made on 4F's wide flight
  (mt_pyre_steps: 4 slabs, 3 px rise / 5 px tread, so the 45-degree view is the drawing row for row); pictures sent,
  not committed until he says.
- 2026-11-24 07:36 Brennan: "Caves shouldn't be turning white in winter. Only stuff outside should be as caves are
  inside. Only thing that should maybe be white with snow would be around the entrances of caves." Found in winter
  (season 3) tests: the winter roof snow (voxel_gl.c, B6 split) whitened the tops of models in caves (the new rocks)
  AND indoors (Brendan's house: table, chairs, sink, TV). Now the split is only for maps under the sky
  (WJPC_INSIDE_MODELS_SPLIT=1: as before). Cave floors were already right (the 2D game gives inside maps no season).
  Cave entrances are on the outside maps, which keep their winter.
  - 07:42: "Check the pokemon centers for white tops. Any place inside should not have white tops when it's winter."
    Checked in winter: Oldale and Lavaridge Pokemon Centers (counter, seats, table), Petalburg Mart, Birch's lab and
    Rustboro Gym (maze walls) all had white tops before N32 and none after. The rule is now "only maps under the sky"
    (town, city, route, ocean route - the types the 2D game gives seasons), so underwater maps are covered too. An
    outside city (Slateport) in winter is pixel-for-pixel the same as before: its roofs keep their snow.
- Brennan 2026-11-24 07:36: "Yes do the 3D stairs for all" (Mt. Pyre's flights drawn on wall faces).
  - N33: done for the three flights drawn on wall faces - 4F front (wide), 5F front and 6F front (narrow): each 4
    real steps (tools/voxel3ds/mt_pyre_grave_spec.py, mt_pyre_steps). Pictures sent.
  - N33b: and the stairways up to the next floor (the alcoves on 1F-5F): 4 real steps each, rising to the alcove's
    back wall (3 px rise, 2 px tread: the alcove's 20 drawn rows). Mt. Pyre has no other drawn stairs.
- 2026-11-24 N34 / #29 batch 2: Artisan Cave's stalagmites, the leaning ladders, the Ancient Tomb / Desert Ruins /
  Island Cave boulders and Shoal Cave's mossy rocks are models (tools/voxel3ds/cave_detail_spec.py). And the
  "models paler than the floor" issue found and fixed: the cave floor's colours are graded twice in the renderer, the
  models' once - now a cave's models match (same yellow as the painted rock). Also gone: the dark smear beside cave
  models (they cast a sun shadow in a cave) and a thin grey-green line on their sides (lit by facing).
  - 09:21 Brennan: "Why are pictures so low quality it is hard for me to see detail in them." I had shrunk them to
    half size (and some as JPG). From now on: full-size PNGs, before above after, close-ups at 2-3x.
- 2026-11-24 10:50 Brennan: "Stairs, ladders, pokeballs in caves should be 3D".
  - N35: item Poke Balls are a real sphere (voxel_entities.c EmitBall), as wide as the drawn ball, resting on the
    ground, the drawing's red top / band / button / white underside where the drawing has them. Everywhere (the same
    object outside), not only in caves. WJPC_ITEM_BALL_MOUND=1: the half-height mound from 2026-11-20.
  - Caves were flat (no relief: cliffs, stairs and ladders painted on the floor). Asked how to make stairs/ladders 3D,
    Brennan: "Raise the cliffs" (start with one cave, show him). Test: tools/voxel3ds/cave_relief.py on Victory
    Road B1F (layout 285) - rock raised 16 px over the floor (faces upright at the floor's edge), the bridges at the
    rock's height, the stairs (elevation 0) a climb between. Not in relief.bin yet: pictures sent for his OK.
  - 12:39 Brennan: "Do all caves this way, but fix the dark shadows that show and keep the textures the same".
    N36: every cave raised (tools/voxel3ds/cave_relief.py lists them: the Cave tileset's 43 layouts, Meteor Falls,
    Navel Rock, Seafloor Cavern 6-7, Magma Hideout). In a cave the ground is lit as its floor whatever way it faces
    (WJPC_CAVE_TERRAIN_NORMAL_LIT=1: by facing) and nothing casts the sun's shadow (WJPC_CAVE_SHADOWS=1: as before),
    so the walls show the drawing's own colours, no dark patches. The maps' west/east/south edges come down to the
    floor at the edge (no tall stretched cut face around the map).
    N36b: the dark patches that were left: a dark blur where a rock top sloped down beside a face (its ground
    vertices saw no sun: under Gamma lighting a cave's ground is now all in the light), and small holes / dark
    stretched steps where two rock cells met at different heights (cave_relief.py: they share their edge now). Upper
    floors (Shoal Cave's elevations 4 and 5) stand a rock's height up each.
- 2026-11-24 13:14 Brennan (Shoal Cave picture): "The stairs inside of shoal cave don't look 3D. It also looks like there
  is no pathing to go up or down them? Check and make sure stairs are 3D and that they are accessible to go up and down
  them." Found: (1) Shoal Cave's elevation numbers are not in height order (stairs join floor 3 to floor 3, 4 to 4), so
  N36 put floors at heights its stairs did not climb between - a cliff where the path went on. cave_relief.py now
  sets every floor's height from its stairs (each flight one rock's height per cell of it; checked: no flight in any
  cave disagrees). (2) A one-cell flight laid as relief is an upright wall with the steps drawn on it. N37: the Cave
  tileset's stairs (0x204, icy 0x363) are real steps in the renderer (voxel_mesh_builder.c EmitCaveStairs; 4 steps a
  rock's height, the foot running half a cell over the floor below; WJPC_CAVE_STAIRS_FLAT=1: as before). Walk test:
  the player climbs from floor to floor (Shoal Cave, Victory Road B1F). Open: 9 flights (8 in Shoal Cave, 1 Artisan?)
  end in solid rock in the game's own walking data - asked Brennan. (Rechecked 2026-11-26: 8 flights, all in Shoal
  Cave low tide - entrance room x8 r18, x12 r6, x25 r8; inner room x7 r13, x16 r17, x27 r23, x36 r23, x37 r12 - the
  cell under the bottom step is rock face 0x219/0x21B/0x20D, collision 1. None in Artisan Cave.)
- 2026-11-24 13:34 Brennan: "Continue onto the rest". N38: the other caves' stairs the same way - Meteor Falls (0x202)
  and Navel Rock (0x204, 0x37B) set their floors' heights from their stairs and are drawn as real steps (cave_relief.py
  STAIRS_BY_SET, voxel_mesh_builder.c CaveStairCell). Checked every flight: each joins its two floors. Magma Hideout
  has no stairs of this kind (its floors join by ladders and warps); Fiery Path and Rusturf Tunnel keep their own relief.
- 2026-11-24 #30 ("just make sure any thing in a room or house is 3D"): checked all 134 Hoenn rooms and houses in
  3D (screenshots sent, rooms_01-17.png). Furniture, machines, counters, shelves, plants, beds, tables, stools, cases
  and statues already stand as models in every room checked. Left flat on purpose: rugs and door mats, floor
  patterns (Mossdeep Gym's spin tiles), and pictures, windows and posters on walls. Asked Brennan to point at
  anything he still sees as flat.
- 2026-11-24 14:28 Brennan's list ("All should be 3D"): Navel Rock, Birth Island + its stairs, Birth Island Harbor
  fences and wall, Champion's Room, Faraway Island, Fortree Gym, Navel Rock exterior, Oceanic Museum, Sootopolis Gym
  ("dark shadows walls"), Trainer Hill inside.
  - N39: the event islands (Faraway Island entrance + interior, Birth Island, Navel Rock exterior) are typed
    MAP_TYPE_INDOOR by the game, so they were laid as rooms (no 3D trees, no sky). Now drawn as outside maps
    (voxel_world.c; WJPC_ISLANDS_INDOOR=1: as before): Faraway Island's woods are 3D trees. Birth Island and Navel
    Rock's islands raised (tools/voxel3ds/island_relief.py: Birth Island's cliff three courses under its grass,
    Navel Rock's sand a course up, its rock ring and peak over it) and their stone stairs real steps.
  - N40: rooms laid as flat drawings get their depth at run time (voxel_mesh_builder.c sRaisedRooms): Trainer Hill
    1F-4F (its challenge floors are set by the game at run time, so models made from the layout cannot stand there)
    - every blocked cell a block of its own drawing, 12 px; the Oceanic Museum 1F/2F - back wall stood upright,
    cases and benches 12 px blocks; the islands' harbor (Birth Island / Navel Rock / Faraway) - wall upright, fences
    10 px; the Champion's Room - its walls and dais 20 px. WJPC_RAISED_ROOMS_FLAT=1: flat, as before.
  - N41: Navel Rock inside - its rock raised twice as high (cave_relief.py 422-428 --face 32 --belt 40) and, in every
    cave, an upright face a little darker than the floor (0.8 for a wall, by its slope; WJPC_CAVE_FACES_FLAT=1: all as
    the floor) - all at the floor's light, its pale rock read flat. (Navel Rock is drawn washed out in 2D too.)
  - Open: Sootopolis Gym "dark shadows walls" and Fortree Gym "looks 2D" - asked Brennan which part (circle).
    Answered 14:55 (below).
- 2026-11-24 14:55 Brennan (7 marked-up pictures): "All things circled needs fixed, they need better 3D models as
  they're either cut off or not correct, the back walls need to be 3D not flat, the islands need to be natural and not
  angled blocks, the ferry try remodeling that so that it is an actual 3D ferry model, the moving gates need to be 3D".
  - N42: Birth Island and Navel Rock (outside) - the sea read by behavior (every MB_OCEAN_WATER metatile; 0x173 is
    mountain top; the shore edges 0x189/0x190/0x198/0x19A had been lifted as rock: Navel Rock's blue slabs). The land
    falls to the sea west, east and north over 2.5 tiles on a smooth curve; the drawn south cliffs stay upright
    (tools/voxel3ds/island_relief.py).
  - N43: Sootopolis Gym 1F/B1F - the ice walls' inner sides were lit by the sun's facing (dark grey-blue); now lit as
    the floor, as a cave's models are (VoxelMapInstance.flatModels; WJPC_SOOT_GYM_SUNLIT=1: as before).
  - N44: Trainer Hill 1F-4F - the back wall each side of the stairs up and the yellow wall round the black well stand
    upright (per column: foot row and height); the hexagon stones are a prism on the diamond the drawing shows, the
    round pillars an oval cylinder (WJPC_TRAINER_HILL_WALL_FLAT=1 / WJPC_TRAINER_HILL_BLOCKS=1: as N40). Pillars
    were checked by drawing the stones as pillars (none on the floors checked).
  - N45: Oceanic Museum 2F - the door arch a doorway (its stairs set 8 px into the wall, frame 3 px out), the pillar
    a block the wall's height, the three wall cases 8 px out from the wall, the two computers a desk with the monitor
    on it (WJPC_MUSEUM_FLAT=1: as N40). 1F not circled - unchanged.
  - N46: the S.S. Tidal (island harbor) is a 3D ship read off its drawing: hull with raked bow, superstructure, two
    stacks, mast; shaded sides (WJPC_FERRY_CARD=1: the card). From the normal camera it keeps the drawing's look;
    a lower camera shows the hull and decks.
  - N47: Fortree Gym's rotating gates are 3D barriers (post + arms 12 px tall), placed and turned from the game's own
    gate data (rotating_gate.c RotatingGate_3DInfo, PORTABLE only) - the old card was also drawn unturned
    (WJPC_ROTATING_GATE_CARD=1: the card). Checked standing still against the 2D view; not yet seen mid-turn.
  - Gap check at 1920x1080 and 2560x1440: none.
- 2026-11-24 17:14 Brennan (4 marked-up pictures): Birth Island 3D trees, the front one raised, the mountain's sides;
  Trainer Hill's entrance/exit still 2D; Museum tables not whole, wall case still 2D, barrels half 3D; ferry over the
  door ("bring this to the front ... or make it smaller"); Fortree gates overlap, must turn as the original; "this gym
  still looks all 2D. ensure all gyms are 3D even back walls".
  - N48: Birth Island - three trees stand (crown on trunk, keyed to the drawing); the peak's tree had been drawn on
    rock faces out of sight - its cells lie as plateau now; the falloff scales the cliff's height, so its two ends
    taper upright to the sea (WJPC_BIRTH_TREES_FLAT=1).
  - N49: Trainer Hill - the door and stairs up are doorways cut through the standing wall, set 8 px back.
  - N50: Museum 2F - each display table one box; the submarine and ball round, the ships solid; the round glass cases
    whole cylinders (their drawing laid flat beside them had made them look half 3D); the tall wall case 6 px out.
  - N51: the ferry - N46's 3D ship had never drawn (the ship is wider than a sprite slot; the code refused the squeezed
    atlas). Fixed, and the ship sits one cell further out: the walkway and door clear (WJPC_FERRY_AT_CARD=1).
    Told Brennan the earlier claim was wrong.
  - N52: Fortree gates - the game's pivot is the cell's north-west corner (arms along cell lines); N47 used the
    middle: half a cell off, into the bushes. Arm tips no longer forked. Turn direction checked against W3D=0.
  - All 10 Hoenn gym rooms checked at a low camera (WJPC_TEST_3D_PITCH=22): every back wall already stands and the
    walls/bushes/statues/platforms are models (gen_voxel_buildings gym specs). From the normal steep camera they keep
    the drawing's look - said so to Brennan, asked which parts still read as 2D to him.
- 2026-11-24 18:18-18:38 Brennan (follow-ups, pictures):
  - N53/N54/N56 Birth Island: the triangle stone a 3D pyramid on its plinth, 1.4x its drawing ("make stone a little
    bigger"); no green ghost of the crown under the peak tree; trees 7 px higher on 20 px trunks ("show trunk"); the
    peak round its tree is the peak's rock, not grass ("there is green this should match the surrounding").
  - N55 Options > Looks > Camera angle: Top (40 degrees, default - Brennan chose "Keep today's"), Angled (32), Low (26).
    Brennan 18:38 asked whether the close, flat look in a picture was normal: that picture was a test camera
    (26 degrees from far off) - the game's own view is the Top setting unless he picks another.
  - N57 Sootopolis Gym 1F: the line along the wall top by the fountains (a hidden floor step) gone.
  - N58 Trainer Hill: the blue rails stand 3 px tall; the middle block one solid block (its black well had drawn
    nothing - a hole with dark walls).
  - N59 Fortree Gym: the back wall's gap is open with real small bushes in it.
  - Fortree's columns ("all these pillars look 2D"): they are turned 3D models (gen_voxel_buildings fortree_gym);
    from the Top camera only their tops show. Asked Brennan whether to make them taller or rely on the camera setting.
- 2026-11-24 20:27-20:33 Brennan: N59's open gap in Fortree's back wall "looks too far back" - reverted (buildings.bin
  back to N58's). N60 Birth Island: the side trees' crown cells grass again (N56's rock range had caught them); the
  shore sea round Birth Island / Navel Rock lies as open sea (its drawing carries the 2D cliff's dark shadow - "sea is
  different color"). N61 Fortree gates: an arm along a bush's edge stands 5 px clear of it ("green square" on the left
  gate was the bush poking through). Open, asked Brennan: what "back wall looks flat on the right side" should become
  (the two black squares in the wall top), and what is wrong with the "barrels" (the tall green columns).
- 2026-11-24 20:40-20:53 Brennan: Fortree/Birth Island "all should be fine for now, move onto the next"; Navel Rock
  "way to bright" -> N62/N62b: its underground rooms exposed at 0.45 in the screen pass, bloom a tenth
  (WJPC_NAVEL_EXPOSURE / WJPC_NAVEL_BLOOM); "that looks good".
  - #23 Route 103 north wedge -> N63 (a floor under that belt patch only; laid everywhere it covered belts that sink
    under their base - checked 40 views over 20 maps, no change elsewhere). The south slit: not found in 25 views.
  - #22 Route 112 west-edge slit: no longer shows (15 views at x 2-8, rows 10-22, and the old (6,18) view: 0 gap
    pixels at 1920x1080) - fixed by later work; nothing changed for it.
  - Victory Road B2F ladders -> N64 (donor with sea_rock + cave_, splice --layout 286).
  - Ever Grande pinhole: still one of ~52 px under the map-name banner at (28,70) (pick: cells 12-15, 66-71; relief
    edits to (14,67)/(14,68) did not change it - not those cells). Left open, small.
- 2026-11-24 21:11-21:12 Brennan: Route 103 north woods -> N63b (the slit filled with the woods' canopy, no grass
  blocks). Victory Road B2F: "stairs ... way to steep and not natural and the bridge is meshed into the rock, also the
  ladders are not straight theyre curved" -> N65:
  - Stairs: asked where a gentler slope's room comes from - Brennan: "Run back into ledge". Both flights (0x204 at
    (34,9-11), (40,23-25)) are laid as recessed flights like Mt Pyre's (voxel3d_pc.c Port_LayoutSecondaryStair):
    the top one 45 degrees, wholly into the ledge; the lower one's ledge is only two rows deep, so the whole ledge
    is cut back and the rest runs 12 px out over the floor row in front (~50 degrees). Their cut sides show the rock
    tile by tile (no streaks). As with every recessed flight, the ledge cells right above the stairs are squeezed:
    walking toward the top step the player moves only a little per step. Old: WJPC_VR_STAIRS_UPRIGHT,
    WJPC_VR_STAIRS_SHALLOW, WJPC_VR_STAIRS_SIDES_OLD.
  - Bridge: the rock under its east half (row 20, x 36-39) ramps up from the bridge's height instead of standing
    54-107 px tall along its edge (tools/voxel3ds/victory_road_relief.py; relief.bin).
  - Ladders: N64's models (bent where face met floor) are not drawn; each ladder is two straight rails and five rungs
    leaning on the face, in the drawing's colours (EmitCaveLadder). Old: WJPC_VR_LADDERS_OLD=1.
- 2026-11-24 22:02-22:03 Brennan, Victory Road B2F lower stairs: "is it walkable? It looks to barely have any room in
  front" and (circled the left side of the lower steps) "Cut this part of the wall as it's just a straight piece
  upright" -> N65b. Walkable: the game's map has a one-tile walkway along the bottom from the west, the stairs going
  up from its east end - unchanged. N65 ran the stairs' foot 12 px out onto that walkway and Wally stood knee-deep in
  the bottom step: kept off it now (the flight steeper, ~60 degrees; WJPC_VR_STAIRS_OUT=1: as N65). The cut sides of
  both flights go up only as high as the rock beside them (the left side of the lower steps had stood to the ledge's
  top over rock sloping down to the floor - a slab).
- 2026-11-24 22:09 Brennan: "Look good continue" -> N66, the rest of Victory Road (1F, B1F) the same as B2F:
  - Stairs: all 11 flights (1F 7, B1F 4) recessed into the ledge above (most 2 steps, two 3-step ones in 1F; where the
    ledge is 2 rows deep the whole ledge cut back, never out onto the floor in front). Sides only up to the rock beside.
  - Ladders: B1F's three straight rails-and-rungs ladders (as B2F). On every Victory Road ladder the flat ladder painted
    on the face no longer shows between the rungs: its cells are drawn as the cell beside them (WJPC_VR_LADDER_ART=1:
    as drawn).
  - 1F's two north bridges: an open seam along their south side (sky showing, gap test) - the rock face under them
    (row 19, x 17-38) began 15-29 px below the bridges; it ramps from the bridges' height now
    (victory_road_relief.py). Gap test 10 views, 1920x1080 and 2560x1440: fewer gap pixels in every view but two
    (+1/+2 px, the map's east edge), none new at the stairs.
- 2026-11-24 22:31 Brennan (1F, circled three flights): "I do not like those stairs. They go all the way up to the edge
  and you can't go around them. They go too far into the top of the ground. Revert that change and make them go more
  outwards so that ... you can end up on the top part flat and not on an edge" -> N67, Victory Road 1F and B1F only
  (B2F as approved at 22:09):
  - A flight is cut at most two rows into the ledge and its top row is always left flat (most: one row, squeezed).
  - The rest of its run comes out in front over the floor: the (up to two) floor rows before it are drawn that much
    shorter (8 px each), so the stairs' foot never stands where the player stands (no knee-deep Wally). Floor with no
    relief cell gets flat cells (victory_road_relief.py FLOOR_CELLS). WJPC_VR_STAIRS_DEEP=1: as N66.
  - Their sides: closed down to the floor in front of where the cliff face stood; each tread's side read in 8 pieces;
    a plate of floor a hair under the shortened rows' edges. Gap test, 10 views x 2 sizes: within a few px of N66
    (one 6 px sliver at 1F's x 13 flight), B2F unchanged.
- 2026-11-24 22:55 Brennan: "Looks good. Move onto other tasks"; asked what next - "Leave the caves for last" (the
  other caves' stairs). N68: the Ever Grande pinhole (open since N64's notes) - found by the triangles round it: cell
  (14, 63), a cliff tile cut along its diagonal, has its drop closed under its north-west corner and under its
  south-east one but not the strip of wall between them. That strip is drawn now (EmitEverGrandePatch, the map's rock
  face tile; WJPC_EVER_GRANDE_PINHOLE=1: open). Gap test at (28,70): 52 -> 0 px (1920x1080), 95 -> 0 (2560x1440);
  126 px of the picture differ, all at the hole.
- 2026-11-25 07:12 Brennan, Ever Grande (circled the cliffs each side of the right waterfall): "Fix these textures.
  They should mirror the same around them" -> N69. Found: not the tiles (0x7C rock, as round them) - the faces turned
  from the sun (east on the west cliff, a few on the east one) are lit in the shader by their facing (Gamma lighting:
  dFdx normal), the sky's blue alone, and lie in the cliff's cast shadow: near black, the rock's light streaks gone
  green-grey. The cells there (layout x 9-16 and 25-31, rows 54-75) are drawn unlit by the sun (their own drawn
  shades, no cast shadow) and lit as the ground (shade + 4, the shader's vFlat - as a cave's faces): the same brown
  rock as round them (EverGrandeNook; WJPC_EVER_GRANDE_NOOK_LIT=1: as before). Checked first: not the people's cast
  shadows (WJPC_3D_NOSHADOW A/B: the same).
- 2026-11-25 07:40 (pictures sent of every other cave's stairs, unchanged) and 2026-11-26 18:48 Brennan: "they all
  look good continue on the rest" (the rest: two things I had pointed out in those pictures - Shoal Cave's bright
  yellow pools, and the caves' ladders still the old bent ones).
  - N70: the caves' pale sand. In 2D it is pale yellow ((236, 222, 131), the General tile set's palette 5 colours
    11-14); in 3D it was solid lemon yellow (249, 223, 45) and glowing - Shoal Cave's low-tide sand, Altering Cave,
    the beaches of the Seafloor Cavern and Marine Cave entrances (Desert Underpass has a little). A pale colour lit as
    a cave's floor, graded twice and saturated again on screen. In an underground map on the General + Cave tile
    sets those four colours are drawn graded once, 20% toward their grey (voxel_gl.c CaveSandTone: (233, 221, 132)
    now). Kept apart from Mirage Island (the same tile sets above ground, in the sun): the atlas's key.
    WJPC_CAVE_SAND_NEON=1: as before. Checked: Victory Road and Route 109 pixel for pixel the same as before; the sand
    stays toned while the water beside it animates.
  - N71: every cave's ladders are straight (as Victory Road's, N65/N66): Shoal Cave's stairs room (2), lower room and
    ice room (the icy one), Artisan Cave B1F, Cave of Origin B1F (and its unused B4F) - every map on the Cave tile
    set. A ladder's top on the face (0x20F; icy 0x377; Cave of Origin 0x340) and its foot (0x216/0x217; 0x37F; 0x341):
    two straight rails, five rungs, in that ladder's own colours; the bent models and the painted ladder are not
    drawn (voxel_mesh_builder.c CaveLaddersOn, voxel_building.c SkipModel). WJPC_CAVE_LADDERS_VR_ONLY=1: Victory
    Road's only, as before. Gap test, the six ladders' views at 1920x1080 and 2560x1440: the same as before; Victory
    Road B2F and Slateport pixel for pixel the same.
- 2026-11-26 19:17 Brennan: "what all is left?" - sent: waiting on him: N70/N71 look; the 8 Shoal Cave flights that
  end in rock (leave as the original?). Open: #26 Verdanturf winter snow lanes (seen 11-22, not worked on), #13
  background mountains (his "keep open"), #23 Route 103 south slit (not found - needs his picture), tiny dark notches
  at cliff feet on Routes 106/127/133 (11-20, never touched). Watching: #27 flicker (him); the Fortree ninja boys'
  reveal never watched in a test (battles off). Last zip he has: 2026-11-23 audit.
- 2026-11-26 19:29 Brennan's answers (his words): (1) N70 sand / N71 ladders "they look good". (2) the 8 Shoal Cave
  flights ending in rock: "leave like original" (closed). (3) #26 Verdanturf snow lanes: "work on this". (4) #13
  background mountains: "work on this very last". (5) #23 Route 103 south slit: "close this out". (6) cliff-foot
  notches Routes 106/127/133: "if they are a big problem fix them if they are barely noticeable close it and move on".
  (7) #27 flicker: "close this out". (8) Fortree ninja boys' reveal: "check this one out to be sure". "continue on
  these things i will ask for a zip file in a bit".
- N72 (#26, Brennan 19:29 "work on this"): the lanes of snow between the rows of trees in winter. Found in every
  wood of the large round trees (Routes 101-104, 116, 121, Littleroot, Oldale, Petalburg, Rustboro; north-east of
  Verdanturf is Route 116's wood): the floor under the 3D trees was the 2D tree's drawing - a crown with the ground
  between the trees round it (General palette 2, colours 12-15: snow in the winter palette, pale yellow in autumn,
  light green in summer) - or, where that floor was not laid (north of Route 103), the grass (snow in winter). Between
  the 3D trees that ground showed: a white lane along every row in winter, yellow in autumn. The floor under a wood
  is only the crown now (voxel_mesh_builder.c WoodFloorCrownUV): a large tree's quarter 1D4/1D5/1DC/1DD shows its 8x8
  toward the tree's centre (all leaves), the small trees' canopy 0C6/0C7 without its outer column each side (its only
  ground: single snow dots); the inner wood floor that was grass is the wood's drawing too. Every season. Switches:
  WJPC_WOOD_FLOOR_WHOLE=1 (the whole drawing), WJPC_WOOD_INNER_GRASS=1 (that floor in the grass). Checked: 12 winter
  views, every changed pixel in a wood (the woods' edge by Route 103's lake: the snow strip under the first crowns is
  leaves now); spring, summer and autumn the same way; gap test 1920x1080 and 2560x1440 the same as before.
  Pictures: snow_lanes_route103_full.png, snow_lanes_verdanturf_full.png, snow_lanes_closeups_3x.png.
- Cliff-foot notches, Routes 106/127/133 (Brennan 19:29: "if they are a big problem fix them if they are barely
  noticeable close it"): looked again at 1920x1080, midday, his widest zoom (warps 0 21 44 11, 0 42 43 36, 0 48 37 16,
  build N72). Route 106: a soft dark shadow in one inner corner of the cliff west of Granite Cave's entrance; Routes
  127 and 133: only the thin dark line where rock meets the sea, a few pixels. Barely noticeable - closed, nothing
  changed.
- 2026-11-26 20:07 Brennan (N72's Route 103 picture, 3 red boxes): "fix what is in the red boxes, and make the sign a 3D
  model. looks to be 2D trees still laying on the ground on the north east side of the picture." -> N73:
  - Box 1 (north-east woods, white and brown flecks along a diagonal): the large tree's crown card reads 36 rows of the
    trees texture (kLargeTree rows 0-35; the last rows clear, sunk into the ground), and on 11-22 two rock-mound cards
    were put at (0,32) and (16,32) - their tops in rows 33-35, under every large crown. Seen where the wood's floor
    dips below its trees (the step between two levels of the woods north of Route 103). The two cards moved to free
    slots (16,48) and (64,48) (pc_data/voxel/trees.rgba5551, voxel_tree.c, tools/voxel3ds/add_rock_cards.py). Fallarbor's
    and Meteor Falls' rocks pixel for pixel the same. Left: the step itself (a darker diagonal where the woods climb a
    level) - part of #13's levels.
  - Box 2 (the woods' edge by the lake): only the edge row of a large tree had its flat ground square there - the lower
    half of its shadow and its trunk: half circles with trunks lying in front of the crowns. Laid for the whole tree
    (first try) its ground showed white between the trees in winter (Route 121): not kept. Now a belt large tree has
    no square beside a map or a field (only by the sea, where it closes a seam); the crowns stand on the edge's own
    ground (voxel_tree.c; WJPC_BELT_EDGE_SQUARES=1: as before). Small trees keep their trunks' squares. Also gone with
    it: the thin white seams along the woods' edges at Littleroot and Route 104.
  - Box 3 (Route 103's sign): the General's route sign (0x003, every route sign) was one solid board the whole cell high
    (the drawing extruded 2 px) - a flat box on the ground. Its board (rows 0-11) stands on two legs (its dark sides,
    columns 0-1 and 14-15, rows 12-15), open between them, the shadow the same shape (voxel_sign.c SignRows;
    WJPC_SIGN_BOX=1: as before). Asked Brennan if that is the 3D sign he means. -> 20:55 "keep the signs original":
    reverted in N74 (voxel_sign.c as before N73).
  - Checked: 12 winter views (changes only at woods' edges, the flecks, signs); gap test 52 views (north/south edges of
    Petalburg, Rustboro, Littleroot, Oldale, Routes 101-104, 116, 121 + the 12) at 1920x1080 and 2560x1440: the same but
    for a few pixels at the edge of the far-corner sky in two Route 103 views and Oldale's horizon (2-12 px).
- 2026-11-26 20:55 / 21:03 Brennan (N73's Route 103 picture, red box top right): "keep the signs original"; "the forest
  behind should be only trees it should not be how it is right now being smoothed out" - the trees there "blurred,
  smeared, and smoothed out instead of rendering as crisp, distinct ... trees like the rest of the forest"; "The
  background behind the map boundary should consist only of uniform, sharp tree tiles". -> N74:
  - Signs: N73's legs reverted; every sign as before N73.
  - Route 103's north woods: Route 103's north edge is rock from x 37 east (its mountain, lifted 1-2.3 levels), and the
    woods north of it took their level from that edge (VoxelMesh_BorderLevel: the mean of the edge over +-4 cells) -
    rows of trees on a slope, with a step of rock faces (EmitBorderSteps) where they met the flat woods over the lake:
    the smeared diagonal. The woods north of Route 103 are one flat forest at the map's base now, as over the lake
    (voxel_mesh_builder.c VoxelMesh_BorderLevel; WJPC_ROUTE103_WOODS_HILL=1: as before). Only there: tried as a rule
    for every wood behind a rock edge first (a test build) - it opened a white strip in Route 121's woods and left a
    bare rock wall behind Route 116's woods, not kept.
  - Also gone with the slope: the rock faces it stood along Route 103's north edge (a brown "peak" over the lake's
    north-east corner was the wall up to the higher woods, not the map's rock - the map's own cells are unchanged:
    the terrain dumps of every loaded map are byte for byte the same but Route 103's edge walls).
  - Checked: gap test, 52 views (as N73) at 1920x1080 and 2560x1440: the sky at Route 103's far corners is gone
    (nn_18_20_3 3125 -> 0 px, ss_18_20_18 7108 -> 0, Route 102 1063 -> 0 at 1920; 5776/12810/1912 -> 0 at 2560), the
    rest the same (one view 1 px).
- 2026-11-26 21:24 Brennan (N74's lake close-up, red box on the front row of trees over the lake): "the front row of
  trees right above the water is missing its tree trunks and the snowy ground base underneath them ... the green tree
  canopies look sliced off / floating"; "Every tree along the edge of the lake should visibly show its wooden trunk
  planted firmly into snow-covered ground, matching the exact look and height of the other trees on Route 103." ->
  N75: a large tree of the background wood whose trunk row stands right north of a map's water cell lays all four of
  its ground squares - trunk and round shadow on the snow round it - as a tree inside a map does; north of Route 103
  also in front of a non-tree cell no more than a level high (the low rock east of the lake). voxel_tree.c
  VoxelTree_EmitBorder; WJPC_BELT_FRONT_BARE=1: as N74. Tried wider and not kept: in front of any non-tree map cell
  (Route 116's north: the squares lay flat at each tree's level on the slope - tilted panels with gaps; Route 121: a
  lone square in the wood); beside a map's west/east edge (a thin white line along Littleroot's east woods); behind
  Route 103's mountain (trunks hidden, only snow specks between the crowns).
  Checked: Route 103 three views (only the front row over the lake and the low rock changed; behind the mountain
  unchanged); 12 winter views elsewhere unchanged; gap test 52 views at 1920x1080 and 2560x1440 identical to N74.
  Pictures: lake_trees_full.png, lake_trees_closeups_3x.png, lake_trees_vs_map_trees.png.
- 2026-11-26 21:48 Brennan (N75 lake trees): "should be good, continue".
- #8 Fortree ninja boys (his "check this one out to be sure"): watched with battles on (Route 119's Hideo, TRAINER_HIDEO
  651, warp 0 34 29 10, walking north; summer and winter). Works: hidden as a 3D tree (POL-48), the "!" shows over it,
  the reveal plays, the boy walks up and talks ("To hide a tree, use a forest!"), then the battle. Seen: during the
  reveal (about half a second) the disguise is the 2D cloth sprite - a flat green box standing where the 3D tree was -
  before it flips off, as the 2D game draws it (the 2D disguise is that green box). Asked Brennan: keep that, or keep
  the 3D tree until the cloth comes off. Pictures: ninja_reveal_3d_full.png, ninja_reveal_3d_frames.png,
  ninja_2d_disguise.png, ninja_walks_up_full.png.
- 2026-11-26 Brennan (asked about the ninja reveal): "Keep 3D tree, then pop" ("The 3D tree stays until the cloth flies
  off, then the boy appears. No flat green box."). -> N76: the tree disguise stands as the 3D tree through the reveal's
  animation too (UpdateDisguiseFieldEffect state 1-2, until its sReadyToEnd): the cloth's card and the boy are not
  drawn; when it ends the tree is gone and the boy stands there, walks up and talks (voxel_entities.c
  DisguiseStateIsTree; WJPC_DISGUISE_REVEAL_CARD=1: the cloth's card, as before). The "!" as before. Checked on Route
  119's Hideo with battles on: tree, "!", tree through the reveal, boy, his intro text. Pictures:
  ninja_reveal_full.png, ninja_reveal_after_frames.png.
- 2026-11-26 #13 background mountains: pictures sent (mountains_1..6: Route 111 east's straight ridges; Mt Chimney,
  Jagged Pass and Lavaridge south's flat plains with straight side ridges; Route 116's red rock; Route 118 for
  comparison). Asked which spots and how: Brennan picked "Natural mountains" ("Rise from the map's edge into rounded
  ridges and peaks of different heights, like Route 118's, then fade into the distance"); which spots - no answer
  (taken: all of them, keeping the low ground in front of (south of) each map, which the camera looks over).
- 2026-11-26 22:09 Brennan (marked mountains_2, _3, _6): "mt chimney all trees look to be 2D needs to be 3D, scatter
  some trees in the south section of the mountain that flows with the rest of the trees." "jagged pass, trees on the
  rocks in red box are not 3D models." "route 118 fix what is in red boxes" - the mountain across the river: "straight,
  uniform, bare cliff tiers stacked like rigid stairs with no foliage"; where mountain, river and the upper-right forest
  meet, "a sharp, unnatural triangle wedge with straight, rigid edges". Wanted: "organic, irregular mountain contours -
  staggering ridge lines, varying ledge shapes, and curving the base"; "scattered trees across the mountain's ledges,
  slopes, and tiers (matching the surrounding forest's pixel-art tree assets)"; "Curve and soften the shoreline and
  forest edge so the water, mountain base, and tree line flow naturally into one another"; "Let trees wrap organically
  around the base of the mountain and along curved riverbanks". Red boxes: the notch where the mountain's top meets
  the forest and the water; two green-topped ledges beside the shore's trees (right of the mound, and far right).
  (This supersedes 11-18's "do not change Route 118's look".)

- 2026-11-26 N77 (Mt Chimney / Jagged Pass trees, 22:09): the Lavaridge tile set's trees stand in 3D (voxel_tree.c
  LavaridgeLargePart, TRUNK_ASH; cards from tools/voxel3ds/add_lavaridge_tree_cards.py - the tree texture is now
  256x256, VOXEL_TREE_TEXTURE_DIM). Mt. Chimney's small ash trees: the General small tree's shape in its ash colours;
  Jagged Pass's green trees on the rocks and its ash large trees: the General large tree's shape on the pink rock.
  South of Mt. Chimney (VoxelWorld_ChimneySouthTree): its ash trees go on past the map's edge, thick along it and
  thinning out over the next dozen rows to a few scattered ones, fading out past its sides (WJPC_CHIMNEY_SOUTH_BARE=1:
  none). The belt beside Mt. Chimney and Jagged Pass keeps its look (no General green trees came up there: the new 3D
  trees do not count as a wood for VoxelMesh_LedgeTree). WJPC_LAVARIDGE_TREES_FLAT=1: the old flat trees. Checked:
  the 52-view region set pixel for pixel the same as before; Mt Chimney / Jagged Pass / Lavaridge / Route 112 gap test
  at 1920x1080 and 2560x1440 - one 3-6 pixel crack far up the top of Jagged Pass's entrance view (the peak of a stair's
  side wall, cells 7,24-25, a crack the flat tree behind it used to hide; its twin on the stair to the right was there
  before too).
- 2026-11-26 22:54 Brennan: "provide me a zip file after the next fix." Sent at 23:00: zip
  `WallysJourney-Polish-2026-11-26.zip` (whole folder; exe and pc_data/voxel at 9efd72bb, N77). Its exe checked
  unzipped: starts, Mt Chimney and Jagged Pass drawn with the new trees. Last zip before it: 2026-11-23 audit.
  Next: Route 118 (22:09 red boxes), then #13 natural mountains (told him the plan: every spot, the low ground in front
  of each map kept).
- 2026-11-26 22:59 Brennan (picture docs/polish_reports/brennan_2026-11-26_2259_jagged_pass.png - he wrote "Route
  113", the picture is the after half of picture 5 sent with N77, Jagged Pass north, warp 24 13 12 19; told him so,
  doing it as Jagged Pass; asked him to say if Route 113 itself has them too). His list:
  1. "Make All Stairs True 3D Angled Meshes (Not Flat Upright Strips)": the yellow-striped stairs "look like flat,
     straight upright vertical walls/billboards pasted onto the cliff face" - "a true 3D sloped mesh with distinct
     horizontal treads and vertical risers angled naturally between the lower and upper ground tiers".
  2. Cliff holes/seams: upper-left pocket ("dark, untextured hole/void where the cliff corner and ground meet behind
     the ash-covered tree"); upper-middle ledge ("dark, thin horizontal gap/tear ... along the top seam of the cliff
     ridge"); middle-right mound and cobblestones ("dark gap/tear along the upper-right edge"); far-right cliff edge
     ("triangular hole/missing face"); the tall grass's top-left corner and the top of the narrow dirt ridge between
     the two grass patches ("dark gaps/missing faces at the top of the ridge"); bottom-right slope corner ("jagged
     diagonal tear/misaligned cliff slope").
  3. "Over-Bright / Glowing Ash Trees & Cave Entrances (Upper Row)": the upper ash trees have "an overexposed, glowing
     white halo/bloom"; "the upper-right cave entrance has a jagged white/red texture seam above the arch" - match
     "the natural lighting of the trees further down".
  4. Bottom-left: "a green grass/plant sprite is clipped halfway into the cliff wall"; bottom-center green tree: "the
     bottom of the green tree trunk is partially buried/clipped inside a raised circular rock/dirt mound"; the
     middle-right staircase "transitions cleanly into the dirt path without floating or clipping".
  Expected: "angled 3D stepped meshes", cliff corners and seams "completely sealed with zero black void gaps", trees,
  grass and cave entrances "cleanly on the terrain with consistent lighting". Order told to him: trees (3, 4's trunk)
  first, then seams, then the plant and the stairs' ends, then stairs as 3D steps (first ones shown for his OK); then
  Route 118, #13 last.
- 2026-11-26 23:15 Brennan: multiplayer and cloud saves, an idea (ChatGPT's audit prompt he pasted: one player hosts
  from their PC, friends join by private invitation, players see each other walking the Hoenn overworld in real time,
  player cards, battles and trades between players, progress in a central cloud save, later a launcher that updates
  the game; ChatGPT's rules: audit first, no engine rewrite, no 3D/renderer regressions, single-player kept; first
  milestone two players walking the same map). "please give me your opinion before making any changes" - given
  (reuse the game's own link code, switched off on PC; walking together first; cloud saves and accounts last;
  shared-engine change needs Treston's OK). 23:25: "i received an email from PokeMMO and Pokemon Nexus and Treston
  saying it is okay, i have their full blessing" (Treston's OK as Brennan reports it) - asked to research how PokeMMO
  and Pokemon Nexus did it, "to see if there is anything to learn". Nothing implemented; the Jagged Pass list
  (22:59) is paused mid-way, uncommitted.
- 2026-11-26 23:36 Brennan: "lets give this project a name so we can work on the multiplayer implementation for our
  game." Picked **Project Tandem** (from Project Link / Union / Tandem / Wireless). Order: "Whole Jagged Pass list
  first" (trees, cliff seams, the clipped plant, 3D stairs), then Tandem's T0 audit. Set up: `docs/TANDEM_TASKS.md`
  (brief, code facts, research, proposals not yet decided, tasks, open questions), AGENTS.md section, docs/TASKS.md row.
- 2026-11-27 N78 (Jagged Pass 22:59 list, part 1 - the trees): the ash crowns' two lightest colours darker (no glare in
  the sun); the large trees' ground shadow in the rock's own shades (no purple ring - the "mound" round the green tree's
  trunk and the "cave arches" under the upper trees); the ash tree rows the 2D art draws over the next tree (2B6/2B7,
  2BE) are 3D tree parts; 2D0/2D1 (ash crown tips over plain rock) the plain rock; the cliff tiles with a crown's tip
  over them (2C5-2C7, 2D2-2D5, 2DC-2DD) and the crown rows over the cliff (2CE/2CF, 2E4/2E5) drawn as the cliff alone
  (code-made atlas variants, voxel_building.c kLowerOnly; the ground pass draws the crown rows over the cliff,
  voxel_tree.c LavaridgeCliffCrown) - the "jagged white/red texture seam above the arch"; a tree's two rows at its trunk
  row's level, both steep or both not (its crown had come apart in two); a tree whose crown the 2D art draws over the
  cliff behind it stands up in front of that cliff (its top at the trunk row's back edge). Switches:
  WJPC_LAVARIDGE_FRINGE_DRAWN, WJPC_LAVARIDGE_CLIFF_CARD, WJPC_LAVARIDGE_CROWN_OWN_LEVEL (each: as before). Checked:
  the 52-view region set pixel for pixel the same; gap test Mt Chimney / Jagged Pass / Lavaridge / Route 112 at
  1920x1080 and 2560x1440 the same as N77, 14 more Jagged Pass / Mt Chimney views - only the known stair-peak cracks
  and Mt Chimney's south-east corner sliver (both there before). Next: the cliff holes and seams (the upper-left pocket
  is relief.bin: cells 0-4 x 8-9 and 0,7 of layout 292 lie at 2 levels, walled in by 5-6 - the shelf should be at 5).
- 2026-11-27 N79 (Jagged Pass 22:59 list, part 2 - holes, seams, the plant): relief.bin layout 292 (every command in
  tools/voxel3ds/README.md "Jagged Pass relief hand edits"; rebuilt from N78's file byte for byte): the upper-left
  pocket raised to the ground round it (its two ash trees now stand on it); the ridge ends by the tall grass laid as
  hips (no open triangle under the plateau's edge; 7,23's east edge kept no higher than the grass beside it); the mound
  beside the cobbles meets the ground round it (its hips with the peak's ground run on under them); the far-right
  triangle (29,16 one slope plane meeting the cell south of it); the bottom-right tear (22,28's rock rose from 0 px,
  under the ground at 8 px - a fold and a light sliver); 56 ledge faces were the General's grey cliff 0x07C (the
  blue-grey band under every red ledge) - now the map's own red cliff 0x274. Still dark, as every short ledge face in
  the game: a face upright to the south takes no sun (asked Brennan if he wants these lighter). The clipped plant: a
  General small tree the belt puts on its ledges (here at -1,30, at the foot of Jagged Pass's west slope) stood half
  sunk behind the slope - no ledge tree now where the map cell beside it climbs more than a quarter level over its
  foot (voxel_mesh_builder.c VoxelMesh_LedgeTree; WJPC_LEDGE_TREE_BY_SLOPE=1: as before; every map). Gap test (14
  Jagged Pass / Mt Chimney views, 1920x1080 and 2560x1440): all 0 but Mt Chimney's known south-east corner sliver
  (3/4 px); the stair-peak pixels at 24_13_15_40 gone. Without the safety floor (what it hides): 24_13_14_34 126 -> 4
  px, 15_40 159 -> 41 (a wedge under 22,27's wall, inside a dark band as before), 21_25 101 -> 0, 3_15 41 -> 1, the
  rest 0. Pictures: docs/polish_reports/2026-11-27_N79_jagged_pass_seams.png. Next: the stairs as 3D steps (first ones
  shown for his OK), the stairs' ends.
- 2026-11-27 01:03 Brennan (on the N79 pictures, `docs/polish_reports/brennan_2026-11-27_0103_jagged_pass_shadows.png`,
  three red boxes: the long ledge, the ledges and mound below it, the dirt ridge's top): "get rid of the shadows in the
  red box makes it not look good. makes it look boxey." (his answer to "lighter ledge faces, or shaded red rock?").
- 2026-11-27 N80: Jagged Pass's terrain lit as its floor, as a cave's is (voxel_gl.c, the caves' pass after a map's
  build: every ground point shade + 4, the shader's flat light; an upright face 0.8-0.94 of the floor by its slope,
  never black): no sun shadow and no turning from the sun on its rock - the black bands under every ledge, the dark
  ground at the ledges' ends and the dirt ridge's dark edge gone. The clouds' shadows still pass over it; the trees
  keep their own ground shadows (their drawing); the background mountains round the map are unchanged.
  WJPC_JAGGED_SUNLIT=1: as before. Only Jagged Pass (layout 292). Gap test (14 Jagged Pass / Mt Chimney views, 1920x1080
  and 2560x1440) as N79. Pictures: docs/polish_reports/2026-11-27_N80_jagged_pass_no_shadows.png.
- 2026-11-27 N81 (Jagged Pass 22:59 list, item 1 - "the stairs ... angled 3D stepped meshes with treads and risers"):
  its seven yellow-plank flights (Lavaridge 0x217, 0x2AF; a level up one row each) are stair flights now
  (voxel3d_pc.c Port_LayoutSecondaryStair), laid by the outdoor-stairs code (voxel_relief.c, POL-44/47/51) as Victory
  Road 1F's (N67): real steps, one a plank (8 px tread, 8 px riser), sides closed; never cut back into the rock above
  (most have one flat row above them, nothing to cut into) - each runs out over the floor rows in front, those drawn
  shorter, so the player in front stands past the foot and walks up the treads. Sides as Victory Road's, without its
  floor plate (it stood out as pink bands over the ledges beside). The stairs' ends (item 4, "transition cleanly into
  dirt path") come with it. Switches: WJPC_JAGGED_STAIRS_UPRIGHT=1 (flat, as before), WJPC_JAGGED_STAIRS_RECESS=1 (cut
  back as Victory Road's). Gap test (14 Jagged Pass / Mt Chimney views, 1920x1080 and 2560x1440): as N80. First ones
  shown to Brennan for his OK before any other map's stairs. Pictures: docs/polish_reports/2026-11-27_N81_jagged_pass_stairs.png.
- 2026-11-27 02:19 Brennan (on the N81 pictures): "yes i like them and only on jagged pass for now, but keep note on
  how they look and work. continue to route 118." So: Jagged Pass's 3D stairs approved; no other map's stairs change
  until he asks. The note he asked for:
  - **How they look:** every drawn plank of a flight is one real step - its top is the tread, its front the riser,
    8 px each - so a one-row, one-level flight is two steps. The flight stands out from the rock face over the ground
    in front (never cut back into the rock above); the steps' sides are closed with the rock beside them; lit as the
    rest of Jagged Pass (its floor's light, N80), so treads and fronts keep the drawing's yellow and blue.
  - **How they work:** the player walks up the treads (the flight's heights and depths are the steps'); the floor
    rows in front (up to two, 8 px each) are drawn shorter to make room, so a player standing in front stands past
    the bottom step, not in it.
  - **Where:** voxel3d_pc.c Port_LayoutSecondaryStair (which metatiles are stairs: Jagged Pass 0x217, 0x2AF),
    voxel_relief.c StairFlights (laid as Victory Road 1F's, never recessed for layout 292), voxel_mesh_builder.c
    EmitFlightSides (sides by the ground beside, no floor plate). To give another map's flights this look: add its
    stair metatiles to Port_LayoutSecondaryStair and its layout id to the Victory Road 1F / Jagged Pass branch in
    StairFlights and to sideByZ in EmitFlightSides; check the gap test and the player in front of / on / at the top of
    a flight. Switches: WJPC_JAGGED_STAIRS_UPRIGHT=1 (flat), WJPC_JAGGED_STAIRS_RECESS=1 (cut back).
- 2026-11-27 02:19 Brennan: "what is the audit about for project tandem what is it?" (answered in chat: a read-only
  study of the code for the 10 areas, ending in a plan for his review). 02:26: "Run the audit now to get that complete
  then work route 118 after that. so i can overlook the audit while you work on the last fixes." Done: T0,
  `docs/TANDEM_AUDIT.md` (and his doc https://claude.ai/artifact/BHzoa527o1EWzCgtTNyVGN for comments). Findings: no
  engine rewrite needed; friends as "ghost" characters (spare object slots, the game's own walking) for walking
  together; trades/battles/cards through Emerald's link screens over a "virtual cable" (the cable layer, not the
  wireless one), tested early; no renderer change. 7 questions for him before T1. Branch `tandem` made from `polish`.
- 2026-11-27 02:54 Brennan, Route 118 boxes 2 and 3 (the green grass edges by the shore trees, picture
  r118_boxes23_question.png: the map's own grass edge, 6 px over the sand, a brown edge, square corners in 3D): "A:
  Round the corners so the brown edge curves the way the 2D map draws it" (not trees on the strip, not lowered).
- 2026-11-27 02:55 Brennan answered the Project Tandem T0 questions in the audit doc (all in docs/TANDEM_TASKS.md
  "Brennan's answers"): walk through each other; fast-forward while walking/biking/surfing, off in trades and
  battles with another player; 3 players first, more later; trade/battle anywhere by facing a friend, a menu of
  trade, player card, battle, team up; a free tool to connect; cloud saves in a synced folder, Google Drive likely;
  the host's clock for everyone. New ask: team up for double battles except story and Gym battles (answered yes in
  the doc, two questions back to him).
- 2026-11-27 03:05 Brennan (Tandem, team-up battles): "only trainers for now"; story battles that stay one-player:
  Gyms, the rival/neighbor, Team Aqua/Magma, Elite Four, Champion, "any turning point battles or major ones".
- 2026-11-27 N82 (Route 118, 22:09 red boxes; boxes 2/3 answer 02:54 "A"): the belt north of Route 118 between
  Route 111's east edge and Route 119's west edge (voxel_world.c VoxelWorld_R118North) was each map's border by the
  nearest map, cut along straight 45-degree lines - Route 111's rock, Route 118's sea as a triangle pointing north
  (box 1: its point, with a slit of sky by the lone tree there), Route 119's woods. Now:
  - The water is a lake where the triangle was (still behind the rock mound and the map's trees along the edge), its
    shores curved and uneven (they wander a cell or so), its top rounded, narrowing into a river that winds away
    north and ends ~48 rows out (past it the rock/woods line drifts back to the old straight line by 64 rows).
  - A band of trees (1-3 cells) along the west shore at the mountain's foot, and a row or two of trees north of the
    map's own trees; they stand on the slope's ledges (crowns over the steps), their floor stepped like the rock
    beside it (smooth, it left slits of sky along every ledge). The woods east of the water keep their wooded hill,
    their edge now the curved shore.
  - The mountain's ledges (the rock, Route 111's border): their height moves up or down by up to 0.9 of a level (one
    smooth value every ~6 cells; only rises on the flat top, never pits) and the slope climbs a level every 1.1 to 2.9
    cells instead of every 2 (drifting every ~7 cells): ledge edges step in and out, ledges 1-4 cells deep, some
    near-cliffs, some wide shelves (voxel_mesh_builder.c R118FieldJitter, R118FieldRate). Not the smooth "wavy
    warping" lumps Brennan turned down at Lavaridge (2026-11-19).
  - Trees scattered on the rock's ledges (the woods' small tree): single trees, and loose clumps in about one 4x3
    patch in three (VoxelMesh_LedgeTree).
  - Boxes 2 and 3 (Route 118's own grass edges, relief.bin layout 34, tools/voxel3ds/README.md "Route 118 relief hand
    edits"): their corners rounded - the jog's outer corner, the inner corner (the dark crack across the strip there
    is gone), and each strip's end slopes down round its corner instead of ending in a square wall.
  Switches: WJPC_R118_NORTH_OLD=1 (all as before), WJPC_R118_NORTH_FLAT=1 (ledges as before), WJPC_R118_NORTH_BARE=1
  (no trees on the rock), WJPC_R118_NORTH_BANK_GAPS=1 (bank trees not on steps). Only when Routes 111, 118 and 119 are
  placed as Hoenn places them (Route 111 either layout, before or after Mirage Tower). Checked: gap test 14 views
  (Route 118 x7, Mauville x2, Route 119 x3, Route 111 x2) at 1920x1080 and 2560x1440: 0 px everywhere after (before:
  40/149/74 and 69/257/120 px at Route 118 - the box 1 slit); the 52-view region set pixel for pixel the same (its two
  Littleroot views differed only in how far the far background had built after 150 frames: the same at 400).
  Pictures: docs/polish_reports/2026-11-27_N82_route118_north.jpg; Brennan's marked picture:
  docs/polish_reports/brennan_2026-11-26_2209_route118_red_boxes.png.
- 2026-11-27 03:48 Brennan (on the N82 pictures): river going north - "love this idea, keep the information on how you
  completed this and all the steps and fixes incase we want to do this somewhere else as well"; trees on the mountain:
  "the number of trees is good". So N82 is approved as it is. The note he asked for:
  - **How it looks:** past the map's edge the water is a lake (where the old triangle was) with curved, uneven
    shores and a rounded top, narrowing into a river that winds away and ends; a band of trees (1-3 cells) along the
    shore at the mountain's foot; the mountain's ledges step in and out and vary in depth (some near-cliffs, some
    wide shelves), with single trees and loose clumps of the woods' own tree on them; the woods across the water keep
    their look, their edge following the shore.
  - **How it works (code):** (1) voxel_world.c VoxelWorld_R118North gives every belt cell of the area its part -
    rock, water, bank trees, woods - from the river's banks (R118NBanks: a list of rows out from the map's edge with
    the left and right bank at each, joined in straight lines, each bank then wandering by a smooth noise; the mouth
    rows exact), the bank band's width (R118NBand), a row or two of trees north of the map's own trees, and past the
    river's end the old straight split coming back. (2) NearestBeltMapUncached returns, for that part, the map whose
    border draws it - rock: Route 111 (its rock 0x71, its level); water: Route 118 (its sea, its sea level); trees:
    Route 119 (its woods) - so art, level and base all follow. (3) voxel_mesh_builder.c BeltFieldUncached: on that
    rock R118FieldJitter (height +-0.9 level, one smooth value every ~6 cells, gone within 3 cells of anything not
    rock, only rises where the climb is done) and R118FieldRate (a level every 1.1-2.9 cells instead of 2, drifting
    every ~7 cells) - used for the climb, every map's cap and the cap down to the water. (4) VoxelMesh_LedgeTree:
    the trees on the rock (TreeScatter under 60 in one 4x3 patch of three, else under 14; only on flat ledges).
    (5) VoxelMesh_TreeOverDrop and EmitFieldCell: the bank trees stand on the slope's steps, their floor stepped like
    the rock. (6) Route 118's own grass edges (boxes 2/3): relief.bin hand edits, tools/voxel3ds/README.md.
  - **Steps to do it somewhere else:** dump the area (WJPC_DUMP_TERRAIN_ALL / _MVP / _BELT; mvp.bin.origins gives each
    map's origin) and find which map's border draws what there and each map's base; draw the new shape first as a cell
    map in Python (tools/voxel3ds/r118_north_proto.py - the same maths, keep in step) until it reads right; write a part function like
    VoxelWorld_R118North for that area with its own keys and hook it into NearestBeltMapUncached; gate the ledge
    jitter/rate and the trees to that area's rock; check the gap test (1920x1080 and 2560x1440, from every map round
    it) and the 52-view region set pixel for pixel; send before/after pictures.
  - **Fixes found on the way (each a trap for next time):** Route 111's layout changes once Mirage Tower falls (27 ->
    392) - match both or nothing happens. Water must belong to the map whose sea level it should have, or the river
    steps. Land next to a map's raised rock (the mound) sank into a pit when the lake came within ~6 cells: the cap
    brings land down to the water a level every 2 cells - keep water right behind such rock (as it was) or far from it.
    A second, finer noise left one-cell pits and spikes: one smooth octave only, and only rises on flat tops. Trees
    left off every cell across a ledge made a bank of bare tree-floor slopes: let bank trees stand on the steps. A
    smooth wood floor beside stepped rock leaves slits of sky along each ledge: step the bank's floor too (gap test
    362 -> 0 px). A lake shaped like the old triangle still read as a wedge: round its top. Far background in test
    pictures needs ~400 frames after a warp before pixel comparisons (150 left it half built).
  - **Switches:** WJPC_R118_NORTH_OLD=1, WJPC_R118_NORTH_FLAT=1, WJPC_R118_NORTH_BARE=1, WJPC_R118_NORTH_BANK_GAPS=1.
- 2026-11-27 03:57 Brennan (#13): "show me pictures of your idea for those places and i will say yes or no to the
  idea. try also applying the route 118 fix to the lavaridge problem as the mountain that shows in the north still
  looks very blocky and to the left is waves of mountain that is not natural forming." Sent ~04:30 (N13_1..9: now on
  top, idea below): Lavaridge north and west - ledges broken up with jogs and outcrops as the 2D maps draw cliffs,
  clumps of trees on the north (Route 118's amount), the west's long curved "waves" replaced by jogged ledges; Route
  111's east side - Route 118's look carried north up the whole side (jogged ledges, trees, the rock/woods line
  wandering); Mt. Chimney and Jagged Pass - their side ridges jogged, the flat plain in front of each kept flat (the
  camera looks over it). Route 116's red rock not touched (hardly seen behind the woods). Code behind
  WJPC_N13_IDEA=4 (off: game unchanged). Waiting on his yes/no per place.
- 2026-11-27 04:40 Brennan on the #13 ideas (his marked pictures: docs/polish_reports/brennan_2026-11-27_0440_*):
  1. Lavaridge north: "needs to flow seemlessly into the mountain to its right ... if you zoom out the mountain is cut
     off. the left side of the mountain needs to step up to the top of the mountain as if it were one full mountain
     till its peak" (04:48, sketch brennan_2026-11-27_0448_lavaridge_full_mountain_idea.png: "use this for an idea of
     making it a full mountain to its peak").
  2. Lavaridge west (circled): "add more trees over here to make it more natural formating. west side try adding a
     little pond with trees scattered around it, this may help tie the mountain together." (Supersedes 2026-11-18
     23:31 "do NOT put trees on the far-west curved terraces".)
  3. Lavaridge south: "this is fine". 4. Route 111 east: "yes i like this idea". 5. Mt. Chimney / Jagged Pass sides:
     "yes i like the idea"; 04:47 their plains in front: "yes dont keep them flat" (rolling hills).
  6. Route 116: "show me a picture of route 116" -> sent; 04:51 "B lets try this and see what it looks like" (B: the
     straight red wall behind its woods given uneven ledges and scattered trees).
  Round 2 sent ~05:20 (N13b_1..9): Lavaridge's north mountain climbs into Route 112's peak (one mountain; the join's
  rock face lit as the ground), the west pond with trees, Route 116's wall stepping down with trees, rolling hills
  south of Mt. Chimney and Jagged Pass. Still behind WJPC_N13_IDEA=4 (off) until he says yes.
- 2026-11-27 13:32 Brennan on #13 round 2 (marked picture docs/polish_reports/brennan_2026-11-27_1332_lavaridge_wall_pond.png):
  1. Lavaridge north: "it doesnt fully make a mountain there is still a long flat upright wall" (red box: the join
     with Route 112's peak - a tall straight wall still stands along it). To redo.
  2. "the pond needs to be bigger, see the picture for reference. trees look good" (blue outline: a long pond running
     down the west slope, roughly 4 cells wide and ~12 rows long, from about the pond's row to the bottom terraces).
  3. Route 116 option B: "option B is good". 4. Rolling hills: "this is fine".
  Order: "lets work on lavaridge and the rest of these fixes after we start on the Project Tandem audit/beginning."
  So: start Project Tandem (T1) now; Lavaridge wall + bigger pond, then switching the #13 ideas on (cleanup, gap
  tests 1920/2560) come after.
- 2026-11-27 13:35-13:39 Brennan: zip of the current game before Tandem (sent: WallysJourney-2026-11-27-polish-01349efa,
  no Tandem code, #13 ideas off). Tandem: each player sees their own world at different story points: "yes"; trades:
  "trust your friends" (no check on edited Pokemon). T1 (connecting) done on branch `tandem` - docs/TANDEM_TASKS.md.

- 2026-11-27 13:48 Brennan: "continue to step 2". T2 done (friends drawn on the same map, walk through each other) -
  docs/TANDEM_TASKS.md. 15:05 Brennan, asked whether a friend's following Pokemon should show on everyone's screen:
  "yes we do want the pokemon to follow on everyones screen." Done: the place message carries the follower (graphics,
  tile, facing); each friend's Pokemon is drawn and walked behind them (local ids 232-234, spare slots).
- 2026-11-27 15:34 Brennan: "continue to step 3". T3 done: friends seen across a map border (the next route or town),
  kept on screen when either player crosses, gone through doors / warps and back when they come out; checked in both
  regions. The build id in the Tandem same-build check was stuck on the first build (Makefile FORCE not phony) - fixed.
- 2026-11-27 17:34 Brennan: "Continue to step 4". T4 done: A on a friend opens Trade / Player Card / Battle / Team Up /
  Cancel (Trade, Battle, Team Up say "not ready yet" until steps 5-6); Player Card shows the friend's card with their
  badges (where the link card had the profile phrase) and their outfit. Found and fixed: friends were drawn in YOUR
  outfit; now everyone shows in their own outfit and colours on every screen.
- 2026-11-27 18:20 Brennan: "See if there's a way to where I can click a .exe and launch the server, if the server is
  offline people can still play offline singleplayer and when they reconnect the server syncs with their saves and
  stuff when it updates, that way I can just host the server via my pc for now without having to setup tailscale for
  everyone". 18:23 answers: saves - back up saves, the same save on any PC, push game updates (all three); a password:
  "initial invite code, no password required after"; order: server first. How friends reach it: he asked whether a
  free MongoDB account would work - answered no (a database, not a way in; 100 operations/s on the free tier, the game
  would carry its password); options left: port forwarding, playit.gg Premium, Tailscale, a free cloud computer -
  his choice pending. S1 done: WallysJourneyServer.exe (docs/TANDEM_HOWTO.md).
- 2026-11-27 18:39 Brennan: "1. lets try the oracle cloud, tell me how this works and what i need to do to accomplish
  this. 2. yes ask them which one to use" (a save played offline on two PCs: the game asks the player which to keep).
  Done on our side: the Linux server and its setup script; his steps (account, computer, port, upload) in
  docs/TANDEM_HOWTO.md.
- 2026-11-27 18:51-18:53 Brennan (Oracle shapes): E5.Flex is not free (told him); his region shows nothing under
  "Specialty and previous generation", so VM.Standard.A1.Flex (Always Free-eligible) at 1 OCPU / 6 GB - yes. The
  setup script now builds the server on ARM computers from the packaged source.
- 2026-11-27 19:11-19:15 Oracle: "Out of capacity" for VM.Standard.A1.Flex in AD 1, 2 and 3 (Chicago); no other
  Always Free shape offered. Left for later (retry, or Pay As You Go). 19:17 Brennan: "keep all the info about setting
  up oracle in a list or steps and when i ask about how to set up oracle again provide me that list" - kept in
  docs/TANDEM_ORACLE_SETUP.md (and in memory).
- 2026-11-27 19:20 Brennan: "continue step 5". T5 done: trading through the game's own trade screen (the Cable Club's),
  anywhere, by facing a friend > Trade; the friend says yes or no; both come back where they stood; both pick Cancel
  to leave (as at the Cable Club); the game saves after each trade where the player stands. If the connection breaks:
  "The connection to your friend was lost" and A carries on (from the last save only if it broke mid-swap). Friends'
  Pokemon are trusted (13:39) - no extra checks beyond the game's own trade rules.
- 2026-11-27 20:18-20:46 Brennan asked for a script that keeps trying to make the Oracle computer for him:
  tools/tandem/cloud/oracle-keep-trying.bat/.ps1 (runs on his PC; docs/TANDEM_ORACLE_SETUP.md). 20:36: every 30 seconds.
  20:46: Oracle asked to slow down after 3 tries - each try was ~7 requests (the CLI's own retries); now --no-retry.
- 2026-11-27 21:17 Brennan: "continue to step 6". 21:20 answers (Tandem battles): Battle on a friend - "Choose each
  time" (the one asking picks Single or Double; the friend sees which before saying yes); health - "Full, then put
  back" (everyone battles at full health; afterwards the Pokemon are exactly as before - no free healing anywhere);
  Team Up - "Ask each time" (when a regular trainer spots one of you, the other is asked "Join the battle?"; one-player
  if they say no); team-up rewards - "Exp. for both, rest for one" (both get Exp.; only the one the trainer spotted
  gets the prize money and the trainer marked as beaten).
- 2026-11-27 23:3x Brennan (Team Up, T6b): the Team Up choice in the friend menu - "Partner up first" (Team Up on a
  friend makes you partners; only your partner gets "Join the battle?", and only when near you; Team Up again to
  stop); how near - "On your screen" (same map or the one just across the border, close enough to see each other).
- 2026-11-28 T6b built (Claude, from the answers above; NOT yet confirmed by Brennan - asked him): Team Up asks the
  friend first ("NAME wants to team up!"; one partner at a time; the other is told when it stops). "Join the battle?"
  comes when a regular trainer spots you OR you talk to one (both start the same trainer battle). Each player uses
  their whole team. Open points asked of Brennan: (1) the Exp. is given after the battle, back on the map (link battles
  give none in battle, and in-battle Exp. would need `battle_script_commands.c`, Project ARIA's EXP claim); (2) a lost
  team-up sends both to the Pokemon Center with no money taken; (3) no Bag in a team-up (link battles have none);
  (4) Match Call / VS Seeker rematches stay one-player for now.
- 2026-11-28 02:05 Brennan (T6b answers): (1) Exp. after the battle - "after battle is okay for now"; (2) a lost
  team-up - "should cost money like a normal loss yes" (each player pays as for a normal loss: badges x highest level,
  "You gave N to the winner"); (3) items - "yes items if possible" (the Bag in team-up battles); (4) rematches staying
  one-player - "thats fine for now", asked how hard it would be to make more battles team-up.
- 2026-11-28 03:26 Brennan: items - "can these problems be fixed where they work correctly?" (yes - it needs the item
  code in Project ARIA's battle_script_commands.c: request written in WORK_CLAIMS.md); more team-up battles - "just for
  rematches not for the one player battles" (Gyms, rival, Aqua/Magma, Elite Four, Champion, story stay one-player).
  03:27: "continue on project tandem and work on all things and steps and leave the questions until i message you
  saying i am awake."
- 2026-11-28 12:28 Brennan (Project Tandem, answers to the morning questions):
  - S2 a save on another PC: "do it the other way" - the invite code plus your name finds your save, not copying the
    key line (he was told anyone with the code who types your name would get it).
  - S2 server backups: "keep only the last 10 saves" (the server deletes older replaced ones beyond 10).
  - Connecting, all in the game, no settings-file editing: "When you open the start menu there should be a connect
    online button and when you click it it says host or join and if you click host you generate a code and share that
    and others can click join and connect to you that way all ingame with menus ... no line editing ... it needs to be
    intuitive and easy."
  - Updates: "when you open the game it auto updates yourself so the player never has to go redownload anything or
    move folders around ... needs to be easy for the player" (the game updates itself at start; no separate launcher).
  - T7 clock: "use host time". T7 backup: "use google drive".
- 2026-11-28 12:3x Brennan (Tandem, follow-up form): the "Connect Online" button goes in the **pause (START) menu**.
  The Oracle server is **not running yet** (build and test with a server on the test machine; he puts it on Oracle
  later). A save on another PC: **your name + a password you pick** (replaces "the other way" above). Backups:
  instead of Google Drive, "lets just keep it in a folder on my computer, this will be easier to accomplish."
- 2026-11-28 12:34 Brennan (Tandem, updates): new versions reach the server by "(b) The server downloads it from
  GitHub. That means a 'Release' gets made on Treston's repo for each new version." (Plan: the cloud server checks the
  repo's latest Release and unpacks the game zip next to the server program; games update themselves from the server
  at start.)
- 2026-11-28 12:57 Brennan (Polish fixes): "after catching a pokemon it keep the background from the fight up and cant
  see any words or letters to rename or anything. the stairs in route 112 right of lavaridge dont work correctly you
  phase through part of it. the lightning doesnt flash the whole map only the npcs this needs changed to something
  better." 13:43: "in the pause menu make it to where if you go all the way to the top and hit up one more time itll
  go to the bottom". (POLISH_TASKS POL-60..63.)
- 2026-11-28 14:17 Brennan (Polish): "the rain audio sounds like static, lets try and find a different audio for this
  that sounds more realistic and doesnt get sped up when speeding up. and dont speed up lightning sound as well, maybe
  try and find a better lightning audio." Same time: "route 112 stairs" with a picture (the flight north-east of
  Lavaridge, follower on the bottom steps). 14:19: "add a weather volume in the settings to turn down weather incase
  its ever too loud". (POLISH_TASKS POL-61, POL-64, POL-65.) Recorded sounds must be real recordings with a free
  licence (CC0 preferred); Claude can't download them - Brennan gets/approves them.
- 2026-11-28 15:13 Brennan sent "rain and thunders" (kindland, CC0) for the rain: "from listening to the audio its base
  volumne is very loud, try lowering this so that when start up of rain happens it doesnt bust your eardrums." And a
  picture: "after catching something the 3D background stays this doesnt need to happen." (POL-64, POL-60.)
- 2026-11-28 15:40-15:45 Brennan (Project Tandem): "continue on project tandem so we can get it all complete and pushed
  to be playable." Form answers: Releases - "you make them, treston said it is okay with him for you to make them."
  (Claude 014PwRDj makes the GitHub Releases on Treston's repo, tools/pc/make_release.sh.) Merge - "treston said it is
  fine to add to the main game." Server - asked about "a paid server option that is cheap, like the 3$ one" instead of
  waiting for Oracle's free one (options researched and sent; his pick pending).
- 2026-11-28 17:11 Brennan (Tandem, first real play on the Bluehost server with Treston): "within trainer battle in team
  up, you cant see what move youre choosing and it is very laggy when moving to another move." "there should be after
  your teammate picks a move and waiting for your teammate to make a move it should say waiting for player(insert
  teammate name) to make a move so you know if it has frozen or just waiting on your teammate". "when walking around
  the pokemon behind you spins in a circle". "after we both chose a move it crashed his game." "raise the amount to 5
  people" (online at once on the server; was 3). With his stall log (Nov 28 16:25 build, RTX 3060, 2560x1440).
- 2026-11-28 19:39 Brennan: "work on getting to where you can update and publish yourself to our github. once thats
  accomplished publish the newest zip to it for the newest release." Done: tools/pc/publish_release.sh + the
  publish-release workflow (TANDEM_TASKS "Going live"); v0.12.1 published by Claude.
- 2026-11-28 19:46 Brennan: "can you have it changed from 15min to like 5min" (how often the server looks for a new
  release). Done: setup-server.sh's timer 5 min; update-from-github.sh now also installs the release's own copy of
  itself and the timer's interval, so later changes reach the server with a release. The server running now has the
  old script: one command over ssh sets 5 min (sent to Brennan), or it changes with the next setup run.
- 2026-11-28 20:07 Brennan (Project Tandem, after playing with Treston): (1) "friends sprite does not reflect what he has
  chosen for his costume" - the team-up partner's battle picture showed MY outfit (the game gives a friend of my gender
  my outfit picture). Now the friend's own outfit and colours (TRAINER_PIC_WJ_FRIEND, in battles with or against them).
  (2) "whenever someone else is not at the same game speed it shows them teleporting ... is there any way to make it
  look on my screen as it does for them" - answered first (their steps arrive faster than my game walks them; the
  game jumped them to catch up); 20:08 "yes do it that way": a friend who is ahead walks faster (walk-fast pace 2+
  steps behind, walk-faster pace 4+) instead of jumping; only 14+ steps behind does it still jump. (3) "crashed during
  tandem battles with trainer whenever choosing moves to use and move between the pokemon to target" - the partner's
  game froze in the target cursor (it thought every Pokemon had fainted: only the host's game runs the battle). Fixed.
  (4) "any way to improve latency when doing team up battles" - open (see TANDEM_TASKS "Team-up latency").
- 2026-11-28 22:11 Brennan: "the .exe works on my PC" (the v0.12.2 test build started; it then updated itself to the
  server's v0.12.1 - his stall log says build 19:28 - as the server had only that). v0.12.2 published by Claude 22:13.
  New: "can you add where more leaves appear and whenever sped up they dont disappear or look like teleporting across
  the screen"; how many / how in 3D: "just make it look good, reference how the original mod used it, scale when
  necessary" and "do it how ever the mod does it". Found: in 2D the leaves already keep their speed and count at 1x-5x
  (leaflog, standing and walking); in 3D (his setting) each leaf is a card stood in the world (voxel_entities.c effect
  cards), so it slides along the ground, jumps back ahead of the player and is dropped when the card slots run out.
  Emerald 3DS draws falling weather (snow, rain, ash) over the 3D view at its screen place, under the text boxes,
  repeated across the wide screen (3ds_video.c ComposeVoxelOverlay, sprite.c IsVoxelWeatherSprite) - the PC port has
  no such over-the-view weather layer yet. Open: port it for the leaves; this build machine cannot draw the 3D view.
- 2026-11-28 22:22 Brennan: "show me pictures or videos first before we publish"; "there is a mod thats not emerald
  3DS that we used fro for the autumn leaves, like a seasons mod" (asked which: the recorded seasons mod,
  BelialClover/pokeemerald `seasons`, has only seasonal palettes, no falling leaves; our leaves were made 2026-10-17 -
  no answer yet). 22:26: "yes you can do 3D, dont lie" - he was right: GitHub release downloads work here (only the
  source-archive URL was refused), Wine 10 installed, 3D runs under Wine with software OpenGL. Leaves done the
  Emerald 3DS way (as its snow): not cards in the 3D world; drawn over the 3D view at their screen place, under the
  text, every 240x160 across the whole view (sdl2.c DrawLeafOverlay, wally_journey.c
  WallyJourney_FallingLeavesForOverlay, voxel3d_pc.c, wide_view.c - the 2D wide view repeats them into its margins
  too). Same thickness as before (10 per 240x160), so a wider view has more. Pictures/video sent; not published
  until he OKs it.
- 2026-11-28 22:51 Brennan: "publish" - v0.12.3 (falling leaves over the 3D view, build 3e678c61bd08) published by Claude.
- 2026-11-28 22:53 Brennan: "continue on that task" (team-up latency). Done 2026-11-29 (TANDEM_TASKS "Team-up
  latency"): battle blocks go whole over the network instead of 14 bytes a frame - at 80 ms there and back FIGHT to
  move list 1.6 -> 0.6 s, battle start 18.8 -> 14.5 s, a whole turn 34.0 -> 23.3 s; and a hang it showed (the partner's
  game losing a command when the host's "done" came first) fixed. Pictures/chart before publishing.
- 2026-11-29 01:29 Brennan (stall log with it): "when fast forward all the leaves from autumn bunch up on your screen
  and then when you slow down they go back to normal" - fixed (23ee44af: the leaves' field wraps round on every side,
  so leaves blown off one edge come back on the other; before/after video sent). "the route 112 stairs still are
  glitchy and the front of them looks raised". "when fast forwarding the map ahead pauses for a second then loads not
  quick enough, it throws you like it skips forward then back. this needs to be fixed where it flawlessly flows from
  map to map with no pause or warping backwards because the map youre going to snaps into place and then brings you
  back." 01:32: "also check the north stairs leading up wards from mauville as it looked like one was still 2D."
- 2026-11-29 02:07 Brennan, on close-ups of both: Route 112 - "stairs bottom looks raised or open at the bottom not
  flush with the ground, when going up it you flicker/jumping/sinking". North of Mauville - "its the top set of stairs
  that look flat" (the upper of the two short flights on Route 111's south rows).
- 2026-11-29 03:35-03:43 Brennan asked to "upgrade your system so that it runs like mine" (the test machine is 2 cores,
  no graphics card; a bigger one is not available to this session - told him plainly). 12:56: "continue on the map
  arrived late fix, then the stairs." Publishing: "yes wait unti map loading is fixed" - v0.12.4 (team-up latency),
  the leaves fix and the map-loading fix go out together, after he OKs the map-loading pictures/video.
- 2026-11-29 14:06 Brennan on the POL-66 map-loading before/after video: "map loading looks good, good job" (approved for
  the next release with the team-up speed-up and the leaves fix).
- 2026-11-29 14:36 Brennan: "publish" - v0.12.4 published (build 5ec88a15acf2): team-up latency, leaves at fast forward,
  POL-66 map loading at fast forward, POL-67 stairs. Its notes have one wrong line ("Fixed a hang when the host
  finished before the partner": that hang was only in an unreleased build); this session cannot edit releases - told
  Brennan.
- 2026-11-29 14:48 Brennan confirmed fixed: POL-3 (mountain edges/tree bases blue or black), POL-13/40/45 (background
  mountains as blocks), POL-24/30/43 (backgrounds Route 112 <-> Lavaridge), POL-4 (Fortree ninjas). "work on the next
  4": POL-8 (indoor floor lines at 4K), POL-28 (Petalburg Woods tree-base lines), POL-2 (background trees into the
  sky), POL-41 (Route 119 belt trees, black box west of the Weather Institute).
- 2026-11-29 15:02 Brennan: "close all four" - POL-2, POL-8, POL-28, POL-41 closed (none reproduced on v0.12.4).
- 2026-11-29 15:03 Brennan: POL-37 (Emerald 3DS study) closed - "close it to". Polish list clear.
- 2026-11-29 15:18-15:2x Brennan opened a new project, named **Project Prism** (his pick of Prism / Vivid / Crisp /
  Spectrum): newer, cleaner, less blurry sprites for all 9 generations of Pokémon, animations, cries, and the
  trainer/player/NPC sprites; research online, any tools; before/after pictures or videos; ask questions. 15:20: "so
  that we dont update or publish anything until we have a finished product" - branch `prism`, nothing merged or
  published until finished and OK'd. Plan and rules: `docs/PRISM_TASKS.md`.
- 2026-11-29 15:24 Brennan (Prism): "if we come across not finding a sprite for a Pokemon or Character art, ask me what
  to do before making a choice. i want to decide if we can try creating one or what other options."
- 2026-11-29 15:5x Brennan (Prism P1, after the battle mock-ups A/C/D/A+C): battle Pokémon look = **"A: Black/White
  animated"** (Gen 5 Black/White-style 96x96 animated sprites, fronts/backs/shiny; told before choosing: not sharper
  than today, Gen 6+ community sprites can be less detailed, Gen 8-9 mostly not animated). The 18.5% sideways stretch
  of the battle picture (widescreen, lockAspect=0): **"Show me both"** - stretched vs true shape, pictures first.
- 2026-11-29 16:0x Brennan (Prism P1, after 11/12/13 stretched vs true-shape pictures): new battle sprites keep their
  **"True shape"** (not the battle picture's 18.5% sideways stretch; HP boxes and text unchanged).
- 2026-11-29 16:05 Brennan (Prism): "is it possible to have an option for scarlet/violet sprites and black/white and
  what we have now sprites as a toggle. show me what scarlet/violet sprites look like front/back/animated, and you can
  remove consideration for everything thats not already in the game sprite wise black/white style sprites and
  scarlet/violet sprites." So: a toggle with three sprite styles - **Now (the game's current sprites) / Black-White /
  Scarlet-Violet**; options B (Showdown 3D GIFs), C (smoothing), D (HOME renders) and A+C are dropped.
- 2026-11-29 16:1x Brennan (Prism, answers on the toggle): "lets just stick to black/white and what it is now." and,
  on shipping the Scarlet/Violet set, "we are not doing this anymore." So the toggle is **Now / Black-White** only;
  Scarlet/Violet is dropped. On the 157 Black/White sprites that don't move he asked "how does pokemon showdown handle
  this?" - answered from the Showdown client (battle-dex.ts getSpriteData): with Black/White sprites on, it uses the
  animated gen5ani GIF when one exists, otherwise the still gen5 PNG - no added movement.
- 2026-11-29 16:2x Brennan (Prism): Black/White sprites with no animation (157 fronts / 207 backs, mostly Gen 9) get
  **"Script-made breathing"** when the Black/White style is on (the still picture rises and settles from its feet,
  rows of the body repeated 0-2 times on a ~1.6 s loop; nothing drawn or recoloured - tools/prism/mockup_breathing.py,
  video 22_breathing_animated.mp4). He asked first "how hard would it be to turn those pokemon into animated
  versions?" - told: hand animation needs an artist (Claude does not draw Pokemon art); script movement is easy.
- 2026-11-29 16:2x Brennan (Prism scope, asked twice): "Trainer battle pictures, Cries" stay in Prism (Black/White
  style; pictures/sound samples first), and "show me examples of black/white player + NPC sprites and follower
  pokemon" before deciding those. Sprite styles: only "what it is now and black/white"; Scarlet/Violet dropped.
- 2026-11-29 16:46 Brennan (Prism): "i thought we were using the pokemon sprites from Pokemon Showdown and how they use
  them?" - yes: battle Pokémon = **Pokémon Showdown's Black/White sprites, used the way Showdown uses them** (its
  gen5ani animated GIF where there is one, else its still gen5 PNG - plus the breathing Brennan chose for the still
  ones). Import them from Showdown's own repository (smogon/sprites src/sprites/gen5), not PokeAPI's copy: checked
  2026-11-29, same pictures (Ralts/Gardevoir frames match within a fraction of a colour step) but Showdown's own
  frame timing differs (Ralts loop 1.6 s on Showdown, 8.6 s in PokeAPI's copy). Overworld people/followers come from
  elsewhere because Showdown has none (it is battles only).
- 2026-11-29 16:5x Brennan (Prism, after 25/26): overworld people - **"Yes, list matches first"**: check every one of
  the game's overworld people for a Black 2/White 2 match, list them, and Brennan decides the ones with no match.
  Followers stay as they are (already the same art as B2W2).
- 2026-11-29 17:0x Brennan (Prism, overworld people, after pictures 27/28): people with no Black 2/White 2 match ->
  **"Find fan-made DS sprites"** (community DS-style versions; he may download packs for Claude). B2W2 matches: **"Only
  real matches"** - only the same named characters (Hoenn gym leaders, Steven, Wallace, Kanto leaders, Red, Blue,
  Lance) take B2W2 sprites; the "look-alike" jobs (hiker, sailor, nurse, ...) do not, so they join the fan-made search.
- 2026-11-29 17:2x Brennan (Prism, overworld people, after pictures 30): when several fan-made versions exist,
  **"DIEGO first (BW style)"** - then COMMUNITY, TAIGA, ZAFFRE. The 15 with none (Brendan, May, both rivals, Red/Green/
  Leaf as players, Quinty Plump, 6 Mauville characters, the R/S little boy): **"Search more packs"** (he may download
  for Claude).
- 2026-11-29 17:12 Brennan (Prism): the 19 DS-style Hoenn sheets came from the PokeMMO forum thread "Hoenn Overworld
  Main Story NDS Style Characters MOD" (https://forums.pokemmo.com/index.php?/topic/157591-hoenn-overworld-main-story-nds-style-characters-mod/).
  "for the remaining characters look in black 2/white 2, they may have sprites somewhere".
- 2026-11-29 17:3x Brennan (Prism, player outfits, after pictures 34/35): **Nate and Rosa: "Yes, use B2W2 frames"** -
  walking, running, biking, Poke Ball throw and fishing come from his Black 2/White 2 Nate/Rosa sheets in the
  Black-White option. Actions B2W2 has no frames for (acro bike, watering, decorating, underwater; the arms-out pose is
  not confirmed as surfing): **"Look for fan-made ones"**. The other 18 outfits: **"Yes, all of them"** - find DS-style
  sheets for every outfit.
- 2026-11-29 17:3x Brennan (Prism, credits for the 19 Hoenn sheets, after picture 36): **"I'll log in and download"** -
  he signs in to DeviantArt himself in the built-in browser and downloads izzyvicious' "Pokemon Sprite Pack
  Generation 4" (and Kyle-Dove's 2009 sheet), then attaches them so Claude can match pixel by pixel. Claude never
  handles the sign-in.
- 2026-11-29 18:0x Brennan (Prism, player outfits, after picture 38): **Lucas and Dawn: Platinum look** (from the
  Zygoat "ALL Lucas and Dawn Sprites" pack; overworlds by PurpleZaffre). **Hilbert and Hilda: official Black/White
  sheets** - Brennan downloads them from The Spriters Resource ("Hero (M/F) Overworld", Pokemon Black/White, asset
  34024). **Nate and Rosa surfing: DiegoWT's surf frames** (his B2W2 sheet has none; the arms-out rows are DiegoWT's
  "Wobble"). Acro bike / watering / field move gaps: **"Keep searching first"** before deciding.
- 2026-11-29 18:13 Brennan (Prism, Hilbert/Hilda surfing, after pictures 39/40): "whatever you think is best we can
  choose." Claude's pick: **DiegoWT's surfing frames for Hilbert and Hilda**, the same as Nate and Rosa (Black/White's
  own sheet has no surfing frames), so all four Unova outfits surf the same way. Still open: DiegoWT's terms.
- 2026-11-29 18:19 Brennan: CyberStryke7's "Florian (Scarlet)" sheet is the same art as today's Florian outfit (picture
  41). Asked whether to name CyberStryke7 in the game's outfit credits for Florian: **"no"** - leave the credits as
  they are.
- 2026-11-29 18:2x Brennan (Prism, player outfits batch 2, after picture 42): **Brendan and May: "Keep today's
  Emerald look"** (DiegoWT's DS-style sets are the ORAS clothes, so they are not used). **Partial sets: "Mix new +
  today's"** - Victor and Gloria (walking only), Calem and Serena (walk, run, throw; no surf/fishing; Serena's bike
  unfinished) use the new frames where they exist and today's frames for the rest. **Victor and Gloria: "Classic
  clothes"** (not the gym uniform). Elio and Selene: DiegoWT's full sets.
- 2026-11-29 18:3x Brennan (Prism P4, cries, after video 43): **"Showdown's for all"** - the Black-White option plays
  Pokemon Showdown's cries (PokeAPI/cries "latest", DS quality) for every Pokemon, including the ones that are a
  different recording (e.g. Pikachu from a newer game, Sprigatito's shorter cry). The Now option keeps today's cries.
- 2026-11-29 18:4x Brennan (Prism P5, trainer battle pictures, after pictures 44-46): named characters **"Official +
  fan-made"** (11 official B2W2 + 7 fan-made BW-style, later outfits included); same trainer job **"Use BW drawings"**
  (54 pictures); for the 44 not in Showdown's Black/White set (Kanto leaders, Janine, Bruno, Lance, ...): **"they have
  them in black 2/ white 2"** - check Black 2/White 2's own trainer pictures first (B2W2's Pokemon World Tournament
  has the other regions' leaders); Brennan downloads the B2W2 trainer sheet from The Spriters Resource.
- 2026-11-29 18:5x Brennan (Prism P5, after picture 47): Black 2/White 2's own trainer sheet gives Brock, Misty,
  Lt. Surge, Erika, Sabrina, Blaine, Giovanni, Janine, Blue, Lance and Red (official; they replace fan-made Red/Blue).
  For trainers not in Black/White or B2W2 (Koga, Bruno, ~30 older jobs): **"Use the older DS ones"** - Diamond/Pearl or
  HeartGold/SoulSilver pictures where they exist (picture 46).
- 2026-11-29 19:0x Brennan (Prism, mismatch check after pictures 48/49): **Nate, Rosa, Hilbert, Hilda: "DiegoWT's
  (match the rest)"** - his Gen 4-style sets for all actions (replaces the official BW/B2W2 sheets chosen earlier,
  which are drawn bigger than every other new sprite). Outfits that would stay small (GBA) or be part GBA: **"show me
  example of this then i can choose"**.
- 2026-11-29 19:1x Brennan (Prism, outfit sizes, after pictures 50-52): **Brendan and May: DiegoWT's ORAS DS sets
  "shrunk to 24 px"** (by script, nearest pixel: Brendan 27 -> 24 px tall, May 24 -> 22 px, the middle row of picture
  52), replacing the earlier "keep today's Emerald look". DiegoWT's terms allow using parts with credit; nothing is
  redrawn. Still open: Red, Leaf, Florian, Juliana (no DS sets) and Victor, Gloria, Calem, Serena (part DS).
- 2026-11-29 19:1x Brennan (Prism, the other 8 outfits): **"Keep as decided"** - Red, Leaf, Florian, Juliana keep
  today's look (no DS sets); Victor, Gloria, Calem, Serena mix DS frames where they exist with today's for the rest.
- 2026-11-29 19:2x Brennan (Prism P5, after pictures 53/54): Kyledove's "ORAS Trainer Class Sprites" - **"Yes, use all
  11"** that had nothing (Aqua grunts F/M, Expert F/M, Kindler, Bug Maniac, Interviewers, Sr. and Jr., swimming /
  running / cycling triathlete M), and **"Kyledove's Hoenn ones"** for the 34 jobs he also drew (replacing the official
  Black/White and DS Gen 4 picks for those jobs). Credit Kyledove (Male Ace Trainer: Hyo); used as drawn (his terms:
  no edits/recolours/splicing without asking).
- 2026-11-29 ~20:0x Brennan (Project Prism, after the final search, pictures 55-57):
  (1) duncapham's DS-size pictures for the trainers that had nothing - "Use all of them": Drake, female triathletes
  (bike, running), old couple, Kanto crush girl, crush kin, cue ball, engineer, gamer, painter, rocker, tamer (credit
  duncapham; Drake and Phoebe bases: IceJkai). (2) Other leftover Hoenn trainers (grunts, admins, Archie, Maxie,
  Brendan/May, Phoebe, Glacia, Frontier Brains, Hex Maniac): "Showdown's" - mostly Kyledove's RSE-look ones, each
  artist credited, used without edits (Showdown: "DO NOT EDIT without permission"). Where Showdown has two versions
  (Archie gen6/usum, Brendan/May hyo-oppa/kyledove) show both before import. (3) Nothing found (swimming female
  triathlete, cool couple, copycat, acro bike, most watering, Ethan/Lyra field move, full Red/Leaf/Florian/Juliana
  sets): "Keep today's".
- 2026-11-29 20:05 Brennan (Project Prism): "thats fine, if anything we can reattack the missing ones after we get
  everything completed and ready for the main build" - the trainers/frames with no source found are revisited at the
  end, before the main build; until then they keep today's.
- 2026-11-29 19:38 Brennan (Project Polish): "add this fix into project polish, when naming a pokemon the first letter
  always makes itself lowercase even when you try uppercase. prioritize this and publish once fixed." - POL-68: the
  capital keyboard page types capitals again (ec06267d had lowered it); v0.12.5 published 19:4x (build 19e9eb63fff0,
  the .exe checked under Wine: "Brennan"). 19:40: "after fixing and
  publishing, continue on project prism from where you left off".
- 2026-11-29 20:45 Brennan (Project Polish): "unlock those areas after you beat Winona, not after hall of fame. prioritize
  and publish" - the Safari Zone expansion (southeast + northeast) opens with Winona's badge (POL-69); v0.12.6
  published 20:5x (build a0c6fa979614; the .exe under Wine: path open with the badge).
- 2026-11-29 21:2x Brennan proposed **Project QA** (automated 3D testing: map inspection with camera presets, geometry,
  texture/lighting, visual regression with approved references, performance, QA report). "Start with an audit and
  implementation plan. Do not begin modifying the existing game until the audit is complete and I have reviewed the
  proposed changes." "when i tell you "I'm going to bed" work on this project non-stop ... until i tell you "i am
  awake" ... when you run Project QA run 1 agent and yourself." 21:28 answers: "Prism should pause on all, while im
  asleep." Maps: "hoenn for now" (Kanto left out). Branch: a new `qa` branch from `polish` - "thats fine to me". Final
  goal: "Run a complete 3D inspection of Route 113."
- 2026-11-29 21:31 Brennan: "im going to bed" (Project QA runs overnight, Prism paused). 21:33: "dont stop at route 113,
  do as much as you can(the whole map) until i say i am awake." and "do every city, route, cave, diving, everything
  across the whole map" - QA scope: every Hoenn map (towns, cities, routes, caves, underwater, indoors).
- 2026-11-30 06:16 Brennan: "I am awake" (overnight QA mode ends). Added to Project QA ("Keep the before steps I have
  told you but add this to the list of what steps you take to complete Project QA"): a **2D-to-3D consistency audit
  of the entire region with 3D on** - flat 2D objects that should be 3D (2D trees/foliage buried in or intersecting
  the ground), wrong 2D/3D objects (billboards, flat sprites, misplaced geometry), unnecessary/duplicated/floating/
  intersecting meshes, backgrounds stretched/blurred/smoothed/tiled/badly pixelated or disconnected, and transitions
  between ground, cliffs, trees, buildings, water, paths and scenery. For every issue: exact location, screenshot,
  class (incorrectly used 2D asset / missing or incorrect 3D geometry / unnecessary, misplaced or defective 3D mesh /
  background or texture rendering problem / layering, clipping or ground-intersection problem), cause, fix applied,
  verification. Rules: no hiding with camera tricks, overlays or workarounds - fix at the source; inspect from
  multiple camera angles and elevations; keep art style, terrain, layout, lighting, gameplay; crisp pixel art (no
  blur, bilinear smoothing, stretching); the 3D toggle must give a cohesive 3D world. End: a region audit report
  (every issue, location, class, cause, fix, verification; and what could not be fixed and why).
- 2026-11-30 06:2x Brennan, after the overnight QA results: hole fixes - "Yes, start with A and B" (map edge over the
  far ring with no wall; height step at a seam between maps with no face), full before/after pictures for every
  affected map; test aids - "Yes, add all 5" (test camera that turns, exact camera dump, hold-still switch, frame
  timing per map, texture/light lookup; off in normal play); order - "QA first for now until I say work on Project
  Prism, only work on it yourself don't use the helper for now" (helper stopped; Prism stays paused).
- 2026-11-30 07:1x Brennan, 2D-to-3D audit: trees (tilted cards), people and signs (flat sprites), plain building
  sides/backs - "Keep as the reference does, For now we will keep as reference does, we can add it as a task to give
  examples of what a real 3D tree may look like at a later time". Fix scope: "Player-visible first" (what players
  can see at the three Options camera angles; issues only seen from test angles listed separately for later).
- 2026-11-30 08:11 Brennan on fix A's new wall (Route 115 east edge, seen from Route 116; marked picture): "Make this
  [a beach]. So that it flows together nicely instead of it looking like the ground is way above the water." -
  confirmed: "Sandy beach slope" (a gentle slope of Route 115's own beach sand down into the sea instead of the
  upright wall).
- 2026-11-30 09:39 Brennan on the beach: "It looks good. Continue".
- 2026-11-30 09:52 Brennan: "Make sure you find these things that were wrong from what I've seen. Ensure your testing
  finds these. If not update your tests so it finds stuff that is similar. Mt pyre looked to be still 2D not 3D. The
  surrounding background looked way off like 2Dblinking trees south of MT pyre flickering through the ground. Some
  stairs not 3D. Backgrounds not what the background reflects the same as the surrounding."
- 2026-11-30 11:0x answers: the flickering trees are "Far right route 123, right after you get out of the water. The
  ground has 2D trees [flickering] through the ground on the pathway" (not reproduced yet - asked for a screenshot and
  his camera angle). Mt Pyre outside background: "Show me pictures so I can choose", then 11:07 with marked pictures:
  Route 122's island "This is 2D needs to be 3D"; Mt Pyre outside's sea (circled in the 2D picture) "The cyan sea
  doesn't look real. Have it the same as the outside sea." - done for Mt Pyre outside AND summit, 2D (border block
  0x0A1 -> Route 122's 0x170) and 3D (relief.bin edge fills of layouts 302/303 -> 0x170, same heights). This replaces
  the 2026-11-20 "its fine" on the lighter Mt Pyre sea.
- 2026-11-30 11:33 Brennan on Route 122's 3D Mt Pyre (first version, pushed a381bead): "Research into how to better your
  3D models. It's peaked too high and doesn't look right and it's slanted and smoothed out doesn't give it a natural
  forming mountain ... Find a better way". Also on the summit (marked picture): "There is also lots of sky gaps showing"
  (checked: the same gaps are in the release build - overnight patterns C/E, ridge ends and stair sides).
  Shown tries B (upright, tall), C (rings), D (rings, low) and a recommended rebuild from rock pieces; answer: "None. I
  like the very first one we had. It just needs to be fixed." -> v5: the first one's shape, heights x0.6, lone columns
  evened out, flat shelves with steep edges (tools/voxel3ds/route122_relief.py, default). Sent for his OK, not pushed.
- 2026-11-30 11:49 Brennan on the fixed Route 122 mountain (marked: the west and middle portions): "I like it a little
  higher up but these portions don't look right. It should be stepped up to look like the other side" -> heights x0.75,
  every row and column climbs from its shores to its peak in steps of at most one level (pits filled, spikes cut),
  drawn cliff walls only from the shelf in front up (no box pits). Sent for his OK, not pushed.
- 2026-11-30 12:59 Brennan (marked: west and middle of the 11:49 mountain): "These are still sticking out like pillars
  still wrong. Needs to be even around the whole mountain" -> v7: levels are rings counted in from the shore on every
  side (one level a ring, same peak ~108 px), south drops spread over a whole row so nothing folds (the dark boxes were
  folded-under ground). New test tools/qa/foldcheck.py. Sent for his OK, not pushed to relief.bin.
- 2026-11-30 13:10 Brennan on v7 (even rings): "Much better" -> put in pc_data/voxel/relief.bin.
- 2026-11-30 14:04 Brennan (summit, 8 spots marked: ridge corners/junctions, ridge ends by the stairs, the north-east
  jumble): "Fix all these spots as there is blue sky and they look deformed by the shadows and just formation." ->
  tools/voxel3ds/summit_relief.py: the rock cells of 5 regions round the marks rebuilt (a level over the nearest
  walkable ground, flanks sloping a tile across, nothing folding, edges shared with kept cells; walkable cells and
  everything outside untouched; their carved-tile cuts dropped). Also the summit's own in-map sea cells (124, map
  corners) 0x0A1 -> 0x170, as his 11:07 "same as the outside sea".
- 2026-11-30 15:13 Brennan on the rebuilt summit (marked: a yellow block and a peak at the north-west corner by the sea, a
  nub on the ridge end left of the stairs, a crease in the north-east L corner): "Fix those" -> summit_relief.py:
  ridges slope only across their length (ends cut square), cells joined to a kept ridge take its top height, the
  corner grass rims count as rock; the summit's remaining in-map cyan sea-edge tiles (0x341-0x343, 44 cells) -> 0x170.
- 2026-11-30 17:25 Brennan (summit, 3 marks: south-west corner, east side, north-west corner): "There is over hang,
  upright rock and a black line in the red boxes. These need fixed." -> south-west corner's lowest steps raised off the
  water (no plates under a slab), east side's trench of rock below the sand raised to the sand, north-west corner's
  upright slabs rebuilt. Gap test 0 holes, foldcheck 0 dark patches (top view).
- 2026-11-30 21:53 Brennan: "Treston said its okay and to check those things and fix if any before merging"; "fix only
  the ones players can see". New, with pictures + 2 videos: (1) trees east of Mt Pyre / all the south of Route 123 look
  like flat 2D trees - "a common problem around the region. look for these similarities and research a way to fix
  them the correct way. make this a priority"; (3) also "make the barrier you see around the walkway 3D"; (5) "the
  Pokemon Center, and mart seem to be miscolored this needs to be correct across the region in Winter Season"; videos:
  "NPCs disappearing, reappearing". "all the fixes above need to be put into [Project QA's] overlook to look for and
  to fix across the region". Answers: checks go in Project QA, keep going on QA after; publish = bring qa up to date
  with polish, re-test, merge and push to polish (no zip).
- 2026-11-30 21:57 Brennan: after the fixes, "publish it to the build that auto updates since ZIPs are no longer needed
  since the server auto updates based off of our release in GITHUB" -> publish = merged to polish + a GitHub release.
- 2026-12-01 07:03 Brennan (Safari Zone Southeast's east edge, the woods past the map marked): "Make the trees on the left of the seam continue to the right looking like they're all in a line naturally forming from left to right." -> the woods past a map continue the map's own tree columns and rows and are shaded as its woods are (QA audit D5).
- 2026-12-01 08:37 Brennan (the Safari Zone Southeast fix, D5): "That looks much much better. Keep how you fixed that incase there are others like this." -> standing method for woods past a map that don't line up with its trees: the edge fills in the map's tree columns and level with the map, the belt completing a map's cut tree, belt trees casting light and shade; found by tools/qa/beltline.py, fixed with tools/voxel3ds/belt_align.py (QA audit D5).
- 2026-12-01 14:52 Brennan (Route 123 from Route 121, after the woods' floor fix): "That looks good, much better. On the buried tree. One fix to the north the trees are raised higher than the rest. This needs to be horizontal and level like the others." -> the woods north of Route 123's east half level with the map (QA audit D6).
- 2026-12-01 16:45 Brennan: "continue, that was the right fix. finish the rest of the QA list so QA can be completed, push whatever we had up to this point to the main build so its auto updated and playable with the newest fixes" -> v0.12.11 published (D6, D7), the rest of the list finished (buried-tree sweep, Options camera angles, seacheck, final report), Sky Pillar (E1) published as v0.12.12.
- 2026-12-01 18:11 Brennan (marked pictures): Safari NW grey boxes "these should be 3D"; Sky Pillar: "west side Rocks scatter more of those rocks around the island to make it look more natural", "continue the pathway off the screen so it looks more natural occurring", "make this rock bigger towards the south so it looks natural"; Route 114 east edge (flat trees, cut-off cliff and water): "was this fixed?"; asks that the imperfections in every picture Claude looked at be fixed. 18:13: "where is the final report ... i believe there is alot of fixes out there that was missed."
- 2026-12-01 18:50 Brennan (Sky Pillar, marked picture with arrows from the island's west rocks out to its north-west, north, north-east, east and east-south-east): "spread out more of the rocks where the arrows point, the bottom right Rock needs to keep its curved on the edges and straighten out to look like one big rock naturally forming" (research how such rocks form if needed); close-up of a pinhole in the north-west rim. Asked about the path's two marked sides: "continue the dirt edged as it is above it, continue it down to the end of the walkway". Done: sea rocks as 3D placements (map.bin unchanged, so surfing is unchanged), out past the map's east edge too; the rock keeps its curved north corners and runs south one level with straight sides and a rounded end (a wave-cut platform: flat top, cliffs, worn corners); the path's dirt edges run on; the rim's seams evened. Note: the 18:11 "Route 114" picture was Route 115 (warp 0 30) - its east edge, south of Route 114.
- 2026-12-01 19:35-19:57 Brennan: Sky Pillar rock "needs to be curved around the whole sides like it is in the front"; Route 115 east (flat steps) "all wrong, the trees are cut off, the mountain is over the trees below and it is blocky" - research how others solve it. 19:51: fix Route 115 and Sky Pillar as best known, research better methods. 19:54: report research before changing anything; before/after pictures; give him the whole-region QA picture batch to mark; log every finding and fix so it can be reused (Kanto too) -> docs/qa/FIX_PATTERNS.md. 19:57: "before changing anything give me before and after of your idea so i can see if we should continue on that path or scratch". Answers: Route 115 forest-continuation idea - "Scratch it" (the rejected steps were taken out too); Sky Pillar rounding - "show me first, only do sky pillar on the one rock for reference since this may not be the right way to do further things".
- 2026-12-01 20:25 Brennan: "while i review the Hoeen 3D Review, continue onto Project Prism putting a pause to project QA. any fixes that are pending push to the main build before starting Project Prism again." - v0.12.13 published (build c0a5a7cfb745), Project QA paused, Prism resumed (polish merged into prism). 21:04: "im going to bed, continue working on Project Prism until i say "i am awake", try leaving all questions until i respond with that saying." - overnight Prism work; questions held in a numbered list (docs/PRISM_TASKS.md "Questions held for the morning") until "i am awake".
- 2026-12-02 (comments on the Prism overnight review page, 08:18-13:07) Brennan, Project Prism:
  - Q1 trainer pictures: "All picture options - B is fine" (Archie = kyledove USUM, Brendan = brendan-e (hyo-oppa),
    May = may-e (kyledove)); "Ruby/Sapphire - use Emerald outfit for the Hoenn region" (the R/S-outfit Brendan and
    May pictures get the same Emerald-outfit pictures); "Kanto - use the showdown ones" (Lorelei, Agatha, Oak,
    Channeler, Leaf).
  - Q2: "Can you animate the trainer pictures from Kyledove and Showdown, I got the okay from them to have them
    animated. If not show me a video of the trainer pictures breathing and I will give the yes/no".
  - Q3: "Use pokemon showdown pictures where they fit with the pokemon that they should be with. Try using something
    else on the rest of the ones you don't have. Try and find them online if able. Let me know what you find. If
    there's a link send it and I will download and provide you them."
  - Q4 trainer size: "Let's try (B) one scale and see how that looks."
  - Q5 other screens: "Keep it. Should be a black/white option for all these places."
  - Q6: "Let's try and find back pictures for the player outfits."
  - Q7 overworld: "Yes use the DiegoWT, start on those don't drop a color, and okay to start the rest."
  - Trainer picks: crush girl (FRLG) "Make sure there is no background for whenever you run into her. It needs to be
    only her player sprite."; cue ball (FRLG) "Make sure there is no background only player sprite."; the trainers
    still without a picture: "Try and research to find these sprites that are left without one. If you cannot find
    one. Continue with what is there and move on."
  - Cries: "Make sure that all pokemon cries are the showdowns cries." / "All cries should only be showdowns cries for
    all pokemon." (asked: also with the option on Now?)
  - "In this video it looks like zangooses sprites are swapped. Black/white had the gba, GBA has the black/white.
    Verify this." (also pictures 01, 19, 20, 21) and "Check all sprites for pokemon to ensure the black/white sprites
    reflect they are actually black/white." -> checked: not swapped - "Now" is the game's own Gen 4/5-style picture
    (the engine's default, P_GBA_STYLE_SPECIES_GFX FALSE), not the GBA original (back_gba.png, unused); shown to him
    with the files (S1_not_swapped_which_file.png), asked what he wants for the back pictures.
- 2026-12-02 (comments on the Prism day-2 review page, and his message at 19:31 with the files he downloaded) Brennan,
  Project Prism:
  - Trainer breathing: "no breathing animations for trainers, they dont look good." (Trainer pictures stay still;
    still Pokemon pictures keep their breathing.)
  - Trainer size: "Keep B, one scale."
  - The 112 PokeAPI pictures: "Use them."
  - Furfrou: "it shows the game doesnt have any pixel art of these, if thats the case use the 3D ones if you cant find
    any pixel art." (His Gen 9 Pack v3.3.8 has pixel art for all 9 trims -> those are used.)
  - Shadow Lugia: "i will provide this in a message after the review." (JoeTEStrikesBack's sheet, attached 19:31.)
  - Mega Zygarde: "it will be in a message from me after the review." (Gen 9 Pack v3.3.8, ZYGARDE_4.)
  - Back pictures: "i attached a bunch of things, check and see which ones i provided and what else is left let me
    know" / "i will respond with all the attachments."
  - Nate and Rosa (hidden in the Outfit Case since 2026-11-02): "show them again."
  - Trainers kept as they are: "thats fine." / "sure thats fine." - use Young Couple for the cool couple and
    swimmerf-gen6 for the swimming female triathlete; "i attached a photo of the trainer Kris, use the battle scene
    picture for copycat."
  - Cries: "showdowns cries only with Black/White toggle."
  - Pokemon back pictures: "keep showdowns black/white ones"
  - The option's name: "rename to Sprites"
  - Asked (19:31/19:39): are the move animations (Quick Attack etc.) Black/White? Answered: no - the ~940 move
    animations are still the game's own; Prism only swaps the pictures.
- 2026-12-02 19:43-20:26 Brennan, Project Prism (move animations): "yes search online for a Black/White move animation
  pack for all moves of all pokemon. so then i can download and provide them to you." Then he sent EBDX.zip, EBS4.zip,
  PE19.zip: "from the attachments, look through them for better battle animations for the moves, if you create a
  review over the attachments to show me your idea from them that's okay too"; "for PE19 attachment, overlook the info
  and see if there's maybe things that could help or good ideas to use"; and the Team Aqua's Asset Repo feature-branch
  page ("give me a small review over what you find"). "i need the above of what you provided me from Day 2 review, i
  need this in a review like you have before." / "make a review like you did before for your findings and ideas for
  what i provided you." Done: day-3 review page and a move-animation pack review page (questions there: EBDX's ~54
  move animations A / only ball bursts and status effects B / leave as is C; EBDX's Red and Leaf back pictures; VS
  screens).
- 2026-12-02 (comments on the Prism day-3 review page, and his message at 21:01) Brennan, Project Prism:
  - Copycat: "use the far left trainer sprite for the Foe for Copycat, dont use the others." (The small full-body Kris -
    already the one used.)
  - Credits: Kris sheet = kimba616 "HGSS Kris Sprites"; Calem sheet = "Pokemon Trainer Calem By Tedbited15 Updated"
    (mohammadataya). Originals: Kris (kimba616), Shadow Lugia (shadowgate31 "Shadow Lugia sprites for fangames").
  - Nate and Rosa (and Elio) with their Black/White back picture also when Sprites is on Now: "thats fine".
  - Back pictures still missing: "get rid of Leaf, Juliana, Florian" (out of the Outfit Case).
  - 21:01: "use this for Sis and Bro in prism review - day 3" (a 64x64 Sis and Bro picture) and links for the pictures he
    sent: Red (Tebited15), May back (luckygirl88), Serena (DestvoL), Moon/Selene (Mid117), Victor (Zatozhi); "i
    commented on the Prism review day 3, overlook it and ask any questions you have by putting it into a review for me
    to look at as we have been this is much easier to get fixes done."
- 2026-12-02 (comments on the Prism move-animation pack review) Brennan: move animations - "leave them how they are.";
  EBDX's Red and Leaf back pictures - "whatever you think is best" (Red: EBDX's; Leaf is out of the Outfit Case); VS
  screens - "nah dont do them". 21:33: "let me know what else is left after it all, put it in a review of whats left and
  ill review that." (Day-4 review page has a "What is left" table.)
- 2026-12-02 22:38 Brennan, Project Prism: "for gloria, use one that hasnt been used." (paradigmi's female trainer back,
  sent with the message - Gloria shown in the Outfit Case again); "remove shadow lugia as he is not available."; links
  for the pictures he sent: female Oinkologne back (FishyTheMedic), female trainer back (paradigmi), BackSprites
  (seiyouh); and the Kris (Kimba616) and Calem (MohammadAtaya / tedbited15) pages.
- 2026-12-02 22:42 Brennan: "for sis and bro credit https://bulbapedia.bulbagarden.net/wiki/Sis_%26_Bro_(Trainer_class)"
  (his picture is pixel for pixel the game's own Ruby/Sapphire/Emerald Sis and Bro sprite - credited to Nintendo/Game
  Freak).
- 2026-12-02 22:3x-22:47 (comments on the Prism day-4 review page) Brennan, Project Prism:
  - Serena (DestvoL's GBA back): "use it only for Black/White".
  - May (luckygirl88, one pose): "keep the games May back".
  - Elio (Ultra Moon outfit on the back): "fine". Selene and Victor in the Outfit Case: "okay thats fine". Leaf out
    (a save wearing Leaf loads as May): "thats fine."
  - Female swimmer = Showdown's swimmerf-gen6 (kyledove): "yes, and will send in a message." Originals: "sent in
    messages."
  - Lucas (Black/White back): "lucas sprite is way too forward."
  - Ethan: "prefer the today ethan back sprite." Brendan: "keep today sprite not now sprite."
  - Calem: "keep todays color, the grey." (the Outfit Case colours on the new back)
  - The sheet of all back pictures: "dont use this she has no arms." (May, sheet 2) and four notes on sheet 1 "has no
    arms starting out" / "has no arms" (the only four there with no arms in the first pose: Nate, Rosa, Hilbert,
    Hilda - asked to confirm and what to do instead).
- 2026-12-02 22:49 Brennan: "i have also updated the Hoenn 3D review, annotate this within Project QA, then whenever i
  tell you to work on Project QA you will overlook the Hoenn 3D Review and make those changes, with before/after just
  like you provided in the reviews." (Written in docs/qa/HOENN_3D_REVIEW.md on the qa branch.)
- 2026-12-02 22:54 Brennan: "i am going to bed, continue on what you are working on rest of Project Prism, providing me
  a review of whatever else is needed. if you finish to the point of needing questions answered with Project Prism,
  move over to Project QA and overlook the Hoenn 3D review i put comments and answers into and fix them providing me a
  new review with the fixes and whats left."
- 2026-12-03 09:03 (comments on the Prism day-5 review page) Brennan, Project Prism:
  - The four back pictures with no arms in the first pose (Nate, Rosa, Hilbert, Hilda): "Start them at the second pose".
  - Colours on the new backs and overworld sets: "The only one that needed to be changed was Calems to the grey.
    Everyone else's stays whatever color they were before." (Only Calem takes the Outfit Case colours.)
  - Lucas's back (moved down): "He's good now".
  - Female swimmer's credit / originals: "I provided this already".
  - Victor and Gloria running (overworld): "Try searching for running sprites."
  - Ethan and Lyra overworld: "Just leave it on today's".
- 2026-12-03 09:05-09:07 (comments on the Project QA "two picks" page, the floor under the woods) Brennan: "Ground is
  good. But all trees need trunks." (Littleroot, Rustboro, Route 116, Route 121 - pick B, the ground under the trees.)
  No pick yet on the cave/underwater glow (A-D).
- 2026-12-03 09:08 Brennan: "I have commented on project QA hoenn review. What about all the other fixes that was in the
  review. I need a review showing the before and after of them."
- 2026-12-03 19:28 (Project Prism) Brennan, day-6 review, on Victor and Gloria running: "just get rid of victor and
  gloria since we cant find certain frames for them." - out of the Outfit Case (src/wj_outfit.c WJ_OutfitHidden); a
  save wearing one goes back to Brendan/May on load. (The sheets he sent 19:23 - Zender1752's Victor, a Gloria sheet -
  were walk cycles only, no running frames.)
- 2026-12-03 19:4x (Project Prism) Brennan, day-7 review: fishing "B" (do the engine work so the new outfits fish with
  their DS frames); other people "B" (Black 2/White 2 look-alikes where one exists, the rest stay); field move pop-up and
  Elite Four VS picture "B" (do them); missing pictures "B" - sources: play.pokemonshowdown.com/sprites,
  github.com/PokeAPI/sprites, github.com/smogon/sprites, the Smogon Sprite Project thread, and Bulbagarden's "Black and
  White Shiny sprites" category; "tell me which links to get for you if you cant access yourself". He also sent
  Generation_9_Pack_v3_3_8_1.rar (no tool here opens .rar).
- 2026-12-03 20:01-20:13 (Project Prism) Brennan, day-8 review: Elite Four VS screen "C" - he found and sent vur3's
  Black/White-style Phoebe, Sidney, Glacia and Drake ("is this the answer to question one?"); use them, credit vur3.
  The four missing pictures he sent at 19:51 (female Oinkologne shiny front, Unown F back / back shiny / front
  shiny): "A" - from Pokemon Showdown.
- 2026-12-03 22:1x (Project Prism) Brennan, day-9 review (answers on the page): field move pop-up, Elite Four VS screen,
  fishing - "all good". Leaders with World Tournament sprites: "B" with the note "only change Kanto's applicable
  sprites."; asked in chat which he meant (22:3x) -> "Both". Steven: "B" - sent kleinstudio's "Kymotonian Steven
  complete" (DeviantArt, https://www.deviantart.com/kleinstudio/art/Kymotonian-Steven-complete-209226203). Swimmers,
  cyclists, biker, twins: "B" (look for other sheets). Calem/Serena fishing: "B" (he sends sheets). Credit for the B2W2
  people sheet: "B" (just credit The Spriters Resource); he also sent the Black/White hero sheet image (Barubary, the
  same file already used) and https://www.spriters-resource.com/ds_dsi/pokemonblackwhite/asset/34024/. People: "the ones
  who do not change with the black/white toggle need a sprite so that all npcs show as black/white." (red boxes on the
  people left as today's in the Pokemon Center, Contest Hall, Route 116 and Slateport pictures).
- 2026-12-03 23:12 (Project Prism) Brennan: sent Roxanne (PurpleZaffre "Hoenn Gym Leader Roxanne"), Giovanni (pizzasun
  "Redesigned Giovanni Gen IV Sprite Sheet"), Gary for Blue (zender1752), Lance (x-5-4-5-2) and two more previews; "it wont
  let me download anything else this week on devianart, this is the best i can provide"; "use the pasted script for calem
  and serena's fishing" (make_calem_fishing.py, now tools/prism/make_calem_fishing.py). 22:47: Wallace (PurpleZaffre),
  Brock (zeekeer), Giovanni (joojishibuki), Red (jikaroriginal), Gary (oceanslugiaspirit) - "gary used for Blue", Lance.
- 2026-12-03 23:21 (Project Prism) Brennan: sent Brawly (brawlzilla), Segesi "Hoenn Overworlds v3" (preview), Flannery
  and Juan (PurpleZaffre), bws2cool "Pokemon Overworld Sprites", Winona and Tate (aveontrainer) and The Spriters
  Resource's Black/White Friendly Characters sheet - links and images, no text.
- 2026-12-04 09:31 (Project Prism) Brennan, day-10 review answers: 1 A (PurpleZaffre's Winona/Tate/Liza), 2 A (sends the
  links' sheets), 3 A (fix Calem's fishing cap), 4 B (Serena's fishing from Leaf's frames with her colours), 5 C (he looks
  for another Brock), 6 A (he sends Blue/Daisy originals), 7 A (use the two big sheets for best look-alikes). Red boxes
  on Tate and Liza: "Way too big" / "They are way too big, also they look like they're behind the podium. They need to be
  on top of it in the pink area." Then 24 images (PurpleZaffre's Norman, Wattson, Archie, Maxie, Lorelei, Brawly,
  Winona, two Tate/Liza sheets; Birch; others). 09:32: "Overlook the review. These should be the missing sprites
  needed" and "You said He , is me Brennan." - talk to him directly, never about him in the third person.
- 2026-12-04 11:46 (Project Prism) Brennan, day-11 review: 1 B (IMG_6240 is Tate, IMG_6241 Liza); 2: "Birch -
  https://www.deviantart.com/wolfang62/art/Birch---Sprite-Overworld-885933292", "6254 - ninja boy and channeler(girl)
  (https://www.deviantart.com/akizakura16/art/Ninja-Trainers-518448488)", "6256 - should coincide with the actual NPCs of
  who they are."; 3 B (Treston OK'd the podium decks - add them on prism); 4: "you convert them into PNGs so they can be
  useable." Red boxes on both fishing close-ups: "sprite is too big compared to the fishing, fix this or make the
  fishing sprite bigger to the same size."; on the day-10 Tate: "way to big".
- 2026-12-04 12:44 (Project Prism) Brennan, day-12 review: 1 C (not the big sheet) - then "for brendan and wally":
  kleinstudio "Kymotonian Wally Complete" and "Brendan Running"; 2 C (he finds PNGs) - then two Team Magma sheets and a
  Team Aqua one ("team magma, team aqua") and his deblur_sprites.py ("try using the below code if it helps with the
  jpeg/pngs for the problem ones"); 3: "6259, 6258, 6257, 6252, 6249 disregard them."; 4 B, "give me a list of what else
  is left in order for these."; notes: fishing "good now"; Tate/Liza "try making them just a bit smaller."; "gotcha".
- 2026-12-04 13:12 (Project Prism) Brennan: make_land_swimmers.py "for brendan walking" (sic - the attachment is his
  land-swimmer script), kleinstudio "Kymotonian Brendan Complete", "Pokemon Center upstairs receptionists (Teala and the
  Cable Club receptionist) (second photo)" = The Spriters Resource B2W2 "Overworld Entities" sheet (asset 48049), "try
  using that code (if it helps) and the 4th picture to build the missing swimmers by using the original palette and
  outfit." Day-13 review: 1 B (walking sheet - sent), 2 A (his Aqua sheet is the grunt, PurpleZaffre's is Archie);
  notes: Tate/Liza "their eyes look off, unless you can fix that. try fixing them if it doesnt work change them back to
  before."; "use your sprite for magma and aqua its better disregard the code since its not better".
- 2026-12-04 13:30 (Project Prism) Brennan, with the Black/White Friendly Characters sheet and two more pictures: "look
  at the second picture finding this old man, use his sprite with the changed colors as stated below." Mauville's Bard
  (red/orange), Hipster (teal/purple), Trader (tan/brown), Storyteller (blue/indigo), Giddy (yellow/green), Quinty Plump
  (green/grey): the bald old man, outfit tinted. "The Sitting Boy - use the youngster sprite" + his make_bw_sitting_boy.py.
  "The Old Man Lying Down - Old Man (Bald rotate his body 90 horizontally (keeping his head upright on the pillow tile)".
  "The Teachy TV Host - TV Reporter / Announcer from 2nd picture". "The Two Deliverymen - Mystery Gift Deliveryman (plus
  the Clerk / Postman variant for the second courier)". "The Union Room Attendant - Pokemon Center Upstairs Union Room /
  Wi-Fi Club Receptionist". "Leaf - 3rd picture." 13:32: "give me a review after those things i had with my last message."
- 2026-12-04 14:02 (Project Prism) Brennan: a sheet signed "ecto" - "Teachy TV Host"; "overlook the review, let me know
  what else is left".
- 2026-12-04 14:34 (Project Prism) Brennan, day-16 review: 1 C (Kanto deliveryman = the Clerk's look), 2 A (counter lady
  for the Union Room attendant, Teala, Cable Club and Union Room receptionists); notes: lying man "head is not turned and
  body is facing wrong way just take his whole sprite and turn it 90 degrees to the right"; sitting boy "use your before
  sprite for this." / "sprite looks bad use your sprite you had." (box on the youngster: "use this one"); deliveryman,
  attendant, Leaf "all good". Then: "Teachy tv Host" (picture), "third photo is Rival May" (luckygirl88), "Scott - Male
  Sightseer (darken/curl hair #202028, widen torso 1-2 px)", "4th picture - team aqua female" (aveontrainer), "link
  receptionist - Take the heavy-set Hiker, Collector, or Fisherman ..." (curly black hair, sunglasses, light blue/teal
  floral shirt, khaki shorts), "Trainer tower man - PWT / Black Tower Receptionist (Male) from the B2W2 Overworld
  Entities sheet". Links: aveontrainer Aqua Grunt F, luckygirl88 BW May, TSR HGSS Trainers Overworld (asset 26955).
- 2026-12-04 15:04 (Project Prism) Brennan, day-17 review: 1 A (Scott from the recipe; the Link receptionist gets the
  counter lady); marks: Aqua woman "bad sprite." / "this looks bad try making this better"; May "find a way to make this
  look better so shes not coming through the top of the screen". Then YBW_Pack_Bases_1.8.rar and recipes: Game Boy Kid
  ("use a School Kid or Youngster base sprite and edit a small handheld console onto the frame" - eyes 1 px down on the
  facing-down idle frame; 4x3 console y=18..22, #303038 border, #7858C8 or #C8D0D8 shell, 1-2 #98E078 screen pixels;
  2 #F0B888 hand pixels); Tubers ("Preschooler (Male) and Preschooler (Female) then recolor their outfits to swimwear and
  wrap a 3-pixel-tall rounded inner tube (#F8D030 yellow or #F878A8 pink) around their waist"); contest judge
  ("Gentleman / Businessman sprite (recolor the suit to deep navy #283868 with a crimson bow tie #D83030"); "Mom - use 1st
  picture / rival mom - 2nd picture / sidney - 3rd picture / phoebe - 4th picture"; "overlook the 5th picture see if
  theres anything in there that is usable. and overlook the day 17 review."
- 2026-12-04 15:42 (Project Prism) Brennan, day-18 review: 1 B (Kanto's mom keeps today's); notes "all good"
  (recipes), "disregard it then." (5th picture); marks: May "dont like" / "she looks to scrunched down", Aqua woman
  remade "looks worse". Then a new Aqua sheet: "use for team aqua overworld sprite if this one is better." Drake: "Crop
  Clay or Veteran (Male) (or Harbor Captain / Sailor)", coat white #F0F0F8 / #B8C0D0, pants navy #243050, white
  hair/mustache. Glacia: "Socialite or Veteran (Female)", gown #3058B8 / #1E3880, trim #E8F0F8, hair #E8C858. 15:43 the
  Frontier Brains: Noland (Worker / Depot Agent / Mechanic; headband/vest #3060B8, shirt #E87828), Greta (Battle Girl or
  Ace Trainer F; #D83838 / #F8F8F8, dark hair), Tucker (Harlequin or Socialite / Dancer; #E85898 / #7838A8, twin-bun
  hair), Lucy (Veteran F or Ace Trainer F, long black hair; #282830 with #D83030 sash), Spenser (Veteran M or Old Man +
  wooden staff; #785030 / #308878), Brandon (Hiker or Veteran M; #584030 / #B89868, spiky brown hair), Anabel (Lass or
  Ace Trainer F; hair #8868B8, #A888D8 / #F8F8F8).
- 2026-12-04 18:54 (Project Prism) Brennan, day-19 review: 1 A (May full height); notes "team aqua girl looks much
  better", "all good", "all good, show me all pictures of each person in the frontier brains so i can see them. also i
  dont think the battle frontier pyramid is 3D? - add this in Project QA for a fix needing to be looked at."; mark on
  Spenser "try shortening his cane and putting his hand on top of it on each way he looks." Then the bug catcher recipe
  (BW Youngster; straw cap #E8C858 / #B89030, brim 1 px wider each side; shirt #488840; shorts #C8A870; 1px handle
  #885830, 3x3 net #E8F4F8 "held at his side") and "use the pictures above for Blue trainer or anyone for kanto" (the HGSS
  trainers sheet, a Blue picture, Lyra's and Ethan's HGSS sheets by Dazz).
- 2026-12-06 18:08 (Project Prism) Brennan, day-20 review ("overlook the review"): 1 C "only daisy is in this list,
  ill send the other 3" (a red box "this is daisy" on the HGSS sheet: row 6, column 9; Oak, Bill, Agatha to come);
  2 A "Lyra and Ethan are the protagonist for Heartgold/soulsilver for costumes in outfit case."; Spenser "leave as
  before sprite."; marks: Celadon beauties "wrong sprite needs different girl sprite.", Cerulean picnicker "wrong
  sprite, needs to be girl with green clothing", gym guide "wrong sprite, needs to be guy with blue and white shirt with
  glasses black hair", bug catchers "remove the wooden paddle, everything else is good".
- 2026-12-06 18:12 (Project Prism) Brennan: "provide me in the review of all characters of the before and after for all
  the sprites (hoenn & kanto) so i can see them all and see if they are correct or what needs fixing or added/searched
  for." (day-21 review: every person sprite, today vs Black-White, the missing ones marked; Kanto story people left out).
- 2026-12-06 19:28 (Project Prism) Brennan, day-21 review ("overlook the review"): 1 B (player sprites: "Yes: look for
  sheets yourself and show me"), 2 B (Hoenn beauty stays), 3 A (Kanto Game Boy kid = the Hoenn one), 4 A (he will send
  Mr. Fuji and Celio too). About 65 red boxes on the gallery, each a note (all quoted in tools/prism/people_edits.py),
  e.g. "blue shirt", "wrong sprite", "this should be a man not a woman.", "add him holding up a camera", "needs bald
  down middle of hair", "needs white hair around the back and sides of  head.", "no pigtail needs to be buns on left
  and right of head, brown hair", "dont like these, need new ones try making a male/female sprite black slate into a
  swimmer", "it looks to much like ash, try changing hair color to light brown and black sleeves on his arms", "leave
  as emerald sprite" (Tucker, Greta, Spenser, Noland, Lucy, Brandon), "get rid of this sprite" (Quinty Plump); on the
  day-20 fixes: beauty "take the band off her head, pink/blue dress", gym guide "blue clothes with red tie in middle",
  bug catchers "blue shirt" (Hoenn) / "purple shirt" (Kanto).
- 2026-12-07 19:36 (Project Prism) Brennan, day-22 review ("overlook the review."): f1 "all good"; on every gallery page
  "all sprites have one line of miscolored hair, this needs fixed."; "i need the original sprites to have their names
  instead of like Kanto 19 or Hoenn 136 so i can know who the person is."; question 1 (player sprites): "is it possible to
  use the current sprites walking, bike, running etc and just make the characters that dont have them by moving over
  their sprites to have them move just like the ones we do have?"; about 100 red boxes (each quoted in
  tools/prism/people_edits.py / people_ow.py), among them "make sprite referencing old sprite" for Tucker, Greta, Spenser,
  Noland, Lucy, Brandon, Ruby/Sapphire Brendan and May, Prof. Oak, Mr. Fuji, Celio, Agatha, Brock, Rocket M, Bill and the
  Kanto mom (so the earlier "leave as emerald sprite" for the Brains and "Kanto mom B (keep)" are superseded); and on the
  S.S. Anne kitchen picture: "we need to make sure the S.S. Anne is 3D, add this to QA to check for this" (QA E6 on
  polish). His box on Man 2 says "hair is still some of the old color, fix it to all black" (day 21 asked "dark red/brown
  hair"): kept dark red-brown and asked on day 23.
- 2026-12-07 20:58 (Project Prism) Brennan, day-23 review: "overlook review thoroughly and fix what needs to be fixed
  before sending me a new one." Answers: y1 (player head swap) "brendans head is not correct or off his body in certain
  parts of moving, needs fixed."; y2 A (Man 2 keeps dark red-brown hair); Kanto page 5 "these are good". Red boxes over
  every pink player tile (Brendan, May, the rivals, link players, Red and Green): "create all these based on other
  sprites, with these motions". On the mark sheets and gallery (each quoted in tools/prism/people_edits.py /
  people_ow.py): "dirty blonde" / "dirty blonde hair" (Sitting boy, Crush girl, Kanto women 2 and 3, Worker, Kanto
  black belt, Scientist "get rid of circle in middle of hair", Man, Bruno, Cable Club receptionist, Prof. Oak "use old
  sprite for reference"); Mauville old men "raise back of hair higher than top of head" / "hair needs to be higher up ion
  the back of head going upright."; Boy 1 "needs to be guy"; Girl 1 "yellow dress"; Woman 1 "needs to be old lady"; Man 1
  "make bald spot bigger"; Woman 2 "brown hair"; Man 3 "blonde hair"; Scientist 1 "remove circle on top of head";
  running triathlete "yellow shorts"; Hiker "top of shirt is pink, needs to be blue"; cyclists "middle is too tall, and
  head is squished down" / "not correct"; Nurse "hat needs to be 3D"; Teala "wrong bottom of hair color" / "all of hair
  needs to be blue"; Game Boy kid "green hair, brown shorts"; Contest judge "grey hair with slick to right side hair";
  Scott "fix glasses still wrong needs to be black squares on left and right with small line connecting them"; tuber in
  the water "needs yellow tube around body"; Spenser "use old sprite for reference still wrong" / "right hand needs to be
  on cane in each frame, and only left hand behind his back"; Noland "dark brown, no hair on back of head, needs hair,
  dark brown pants"; Brandon "dark brown hair"; Ruby/Sapphire Brendan "black head band"; Kanto swimmer in the water "green
  hair"; Fisher "bigger circle on top of head"; Biker "remove this part of hair should only be Mohawk" / "needs to be only
  mohawk not back hair"; lying old man "facial hair needs to be white"; Brock "needs new sprite, get rid of the sprite and
  create a new one"; Swimmer (land) "fix cap, use old sprite for reference."; Kanto black belt "fix back of hair";
  PokeManiac "fix glasses use original sprite for reference"; Rocker "needs to be a guy"; Rocket grunt "make sprite
  taller like al other black/white sprites"; Blaine "3 seperate heights need to be all same"; rooftop sale woman "fix
  this" (her long hair). And on the game pictures: "when taking pictures the whole map needs to be loaded so no blue sky
  shows and its the actually area." (game screenshots: wait for the whole map, camera inside the map).
- 2026-12-08 17:01 (Project Prism) Brennan, day-24 review: "overlook the review". Answers: z1 A (Woman 1 keeps her
  white hair) - but his later red box on the gallery says "dirty blonde hair" for her, so she is dirty blonde and the
  day-25 review asks which; z2 (Spenser): "their only needs to be one hand behind his back being his right hand, the
  left hand needs to be on top of the cane in each frame". Notes: "all good, just one fix" (Mauville hat NPC), "much
  better hat on the nurse good job on this, fix the 4 fixes", the others "all good other than" the boxes. Players:
  Brendan's field move frames 0-2 "needs fixed" (the crouched body made the head cover him); the fishing rod "disappears
  in some frames" (Brendan, May, Leaf), in the game "fishing pole is bent" / "no rod out"; Red Fish "fishing rod when back
  is not straight"; Green Fish "sprites chopped off here" (gallery tile); May "sprites need to be the same size" (walk vs
  run); May Decorating "bring box closer to sprite". People (each quoted in tools/prism/people_edits.py /
  people_ow.py): Ninja Boy "pink hair"; Man 1 "change hair color to brown" / "brown hair"; Pokefan M "yellow pants";
  Woman 4 "should have no hat, only her hair, remove headset as well."; Woman 5 the same "should be yellow pants, red
  shirt"; Bug catchers "needs to be a straw hat that circles around the head"; Hex Maniac "black hair, black shirt,
  purple pants"; Black Belt "bottom of hair is black needs to be brown like rest of hair"; Fisherman "needs medium white
  circle on top of hat middle of it"; Running triathlete F "brown hair"; Nurse "bright pink hair"; Reporter F "remove
  headband"; Mart employee, Kanto Woman 1, Bill "dirty blonde hair"; Rooftop sale woman "dirty blonde hair, fix 3rd frame
  sprite" / "3 frame body looks off"; Artist "should be grey hair flowing from the back of head"; Sidney "yellow pants.";
  Scott "hair needs to be buzzcut, reference original sprite for this"; Anabel "bottom of hair is not same color as other
  hair"; Noland "artist hat needs to be red"; Swimmer (land) "body is cut off and too short" / "needs to be taller as his
  body is cut off."; Captain "needs white beard."; Mr. Fuji "needs to be old man"; Trainer Tower man "long hair down
  back"; Blaine "hands need to be down by side." / "hands need to be down at his sides like the other frames"; GBA kid
  "make GBA cube wider as if hes playing it, reference original sprite."; Boy 1 "needs to be guy"; Contest judge "needs
  red bowtie."; Prof. Oak "fix hair, fix sprite doesnt look right, use old for reference.".
- 2026-12-08 18:57 (Project Prism) Brennan, day-25 review: "overlook review, remove any sprites that dont have red
  boxes as they are all complete and good to go. if they have a red box or needs a fix keep those in the review." So
  every sprite without a red box is finished, and reviews from day 26 show only the sprites still being fixed. Answer
  z1 B: Woman 1 stays dirty blonde. Notes: "when doing these, have to make sure the background and everything is shown
  and no blue sky showing" (game pictures); "all good here, just remove quinty plump for good." and on his tile "remove
  this one completely." (taken out of the review; day 26 asks whether out of the game too); the rest "all good" apart
  from the boxes. Boxes: Brendan field move frames 3-4 "these 2 need fixed", fishing frames 0-1 "need fixed" (Brendan,
  May, Leaf), decorating "to far into face"; Green Fish "this sprite is not even"; Woman 4 "dirty blonde" and Woman 4/5
  "eyes need to be fixed, you made them brown, they need to be black up and down slits, reference old sprite with this,
  the headphone is still on the front of her face needs removed"; Link receptionist "bottom hair is brown needs to be
  green"; Black Belt "bottom of hair needs to be brown like the top"; cyclists "try making this more round"; bug catchers
  "try and fix this differently"; Scott "glasses look to be falling off, put in the middle of his face."; Spenser "remove
  this arm" (from behind); Noland "make the hat wider."; Contest judge "move bowtie to the right a little to make it
  more in the middle.".
- 2026-12-08 19:37 (Project Prism) Brennan, day-26 review: "overlook the review". Answer z1 B: Quinty Plump out of the
  game too (he is placed by no map or script on any branch, so players never see him; his data entry stays so other
  sprite numbers and old saves don't shift; out of Prism's lists for good). Boxes: Brendan fishing "top and bottom of
  body dont line up" and in the game "body off centered"; May and Leaf fishing (facing you) "body is off centered";
  Green Fish "body looks off"; Woman 4 "not all hair is same collor, fix it." and "this needs to be fixed." (by her
  cheek); Woman 5 "this needs to be filled in" (side view); Cycling triathlete M "dont like this" / "dont like this the
  black line" (from behind); Scott "glasses are still to far to the left needs to be more centered on face."; Contest
  judge "the tie is too bulky i like the before tie"; Noland "reference the original sprite, this just doesnt look like
  him and needs fixing.".
- 2026-12-08 20:31 (Project Prism) Brennan, day-27 review: "overlook review". Boxes: Brendan fishing (rod-up frame and
  facing-you frames) and Leaf facing-you "head is still off body"; May "all good"; Quinty note "good."; Woman 4 and 5
  "there is a gap on the right of her head."; Noland "face looks too scrunched, hat doesnt look like a artist hat
  anymore". 20:46: "try researching into how to better your sprite making/fixing skills so you can become proficient in
  fixing what needs to be fixed. search the internet for this. let me now what you find out and how it helps."
- 2026-12-08 20:54 (Project Prism) Brennan, day-28 review: "overlook." Boxes: Woman 4 "bottom color of hair is stil
  wrong"; Noland "still doesnt look like Noland research into how his sprite is supposed to be,". Notes: "also still need
  the original sprite to the left so i can compare and contrast them" (review boxes: today's sprite, the last review's,
  now); "are there any sprites left that needs fixing other than these?" (answered: no); Brendan and Leaf fishing "all
  good".
- 2026-12-08 21:10 (Project Prism) Brennan, day-29 review: "overlook reviewe". Boxes: Woman 4 side view "one black spot
  needs fixed." and "clothes are wrong color"; Noland "research into this sprite, it still looks wrong and not good.".
  Notes: "was the brain team fixed or no? are there any sprites that still have original and not black/white toggle?"
  (answered on day 30: all seven Frontier Brains have Black-White sprites; still original: overworld Pokemon,
  decorations, world objects - asked which next).
- 2026-12-08 21:37 (Project Prism) Brennan, day-30 review: "overlook". Answer to "which original sprites next": "C"
  (leave the overworld Pokemon, decorations and world objects as the originals). Note: "noland is good". Boxes: Woman 4
  "try finding a better sprite for this woman to better fit the original sprite"; Anabel, Tucker, Greta, Lucy, Brandon
  (Spenser and Noland not boxed) "show me a better sprite that looks more like what the character looks like, research
  the internet for the best comparison". 21:44: sent the Emerald art of all seven Frontier Brains
  (graphics/prism/sources/sheets/16_From_Brennan_day30/frontier_brains_art.png): "use for reference when creating the
  sprites for all the frontier brains except for spencer and roland." (Roland = Noland). Asked on day 31: the art's
  colours (lilac Anabel, purple Tucker) or the earlier "pink hair" notes; Brandon's hair dark brown (his day-22 note,
  Bulbapedia) or the art's grey-green.
- 2026-12-08 22:39 (Project Prism) Brennan, day-31 review: "Overlook review". Answers: 1 "A" (keep the art's colours:
  lilac Anabel, purple Tucker - not the earlier pink); 2 "B" (Brandon's hair grey-green like the art). Boxes: Greta
  "Bottom of hair is not the same color. Needs fixed."; Brandon "Hair color needs fixed, look at the picture and match
  his hair color to it."
- 2026-12-09 14:59 (Project Prism) Brennan, day-32 review: notes "All good", "All good now.", "Looks fine." (Greta,
  Brandon done). "Overlook and let me know if there are any other sprites that don't match up." Audit of all 235 (today
  vs Black-White): 11 don't match today's colours/shape - Cameraman, Channeler, Celio, Picnicker (FRLG), Pokefan F,
  Teachy TV host, Winona, Tate, Psychic M, Boy 2, Worker F; asked on day 33 which to redo (Winona/Tate follow the
  PurpleZaffre sets he picked on day 10).
- 2026-12-09 17:14 (Project Prism) Brennan, day-33 review: "Overlook". Question 1 "C" (redo only the ones he boxes; the
  other 10 of the audit list stay). Boxed Cameraman: "Try fixing this and making the camera like the original sprite."
- 2026-12-09 19:09 (Project Prism) Brennan, day-34 review: "overlook". Cameraman boxes: from behind "camera is too in
  the middle of his head"; from the side "his arm needs to be up like hes holding it."; note "i like the size of the
  camera but needs fixed."
- 2026-12-09 19:19 (Project Prism) Brennan, day-35 review: "overlook". Cameraman boxes (from behind): the rod across his
  head to the right "this needs fixed"; "hand not holding camera in this frame"; note on the side view "i like the second
  photo of how he holds the camera up".
- 2026-12-09 19:27 (Project Prism) Brennan, day-36 review: "overlook" - note on the Cameraman close-up "this looks fine",
  no red boxes. The Cameraman is done; every people/player overworld sprite he has boxed is finished.
- 2026-12-09 19:29 (Project Prism) Brennan: "show me them in a review so i can see the missing sprites" (the P6b missing
  ones). Day-37 review: still missing a Black-White version (today's shows) - Acro Bike, watering, decorating for Ethan,
  Lyra, Lucas, Dawn, Hilbert, Hilda, Nate, Rosa, Elio, Selene; plus surfing and field move for Calem; plus Mach Bike,
  surfing and field move for Serena. Asked: build them all from each outfit's Black-White frames / only boxed / leave.
- 2026-12-09 19:57 (Project Prism) Brennan, day-37 review: question 1 "A" - build all the missing outfit pictures from
  each outfit's Black-White frames. Box on Red's watering (side view): "to far from sprite".
- 2026-12-09 20:24 (Project Prism) Brennan, day-38 review: "these look good", "these are all good", "just need the 2
  fixes, rest are good" - boxes on Calem's and Serena's side field-move frames: "this needs fixed". And: "also add
  whenever you go into the Outfit case a popup comes up showing each sprite of what the outfits look like so you can
  see them before you chose the outfit, show me pictures of this." - two mock-ups on the day-39 review (every outfit
  at once / the picked outfit in every motion); asked which before building it.
- 2026-12-09 20:52 (Project Prism) Brennan, day-39 review: question 1 "A" (the Outfit Case popup shows every outfit at
  once), with the note "make sure you can change the colors for color 1 and color 2 make sure they change, look into
  this". Box over both "now" panels of Calem's and Serena's side field-move frames: "reference other sprites with this
  motion these are still wrong or cut off."
- 2026-12-09 21:42 (Project Prism) Brennan, day-40 review: Outfit Case popup "All these are good. Good job."; question 1
  (names under the outfits) "B", with "Show me the before and after of this. If I don't like it I will let you know."
  Boxes on the battle back pictures' first frame: Calem "White showing in between characters arms"; Hilbert, Hilda,
  Nate, Rosa "There is no arms. They need arms"; Serena's back "Yes fix this color change problem in her hair". Box on
  Calem's and Serena's field move frame 4: "Head is still off of body".
- 2026-12-09 22:28 (Project Prism) Brennan, day-41 review: names under the popup outfits - "Let's try the names under.
  Keep in notes how they look without the names incase I want to revert the change." Field move heads: "Much better."
  Question 1 (start the four battles standing?) "C": "What's the first pose? Also the arms don't look right. Look at
  the others to compare to fix them correctly." Back pictures: "On the back pictures, search for the original back
  pictures that I had provide you should have them on your machine or in the GitHub. Don't tell me you don't. The arms
  don't look like calems. They are either a black line separating or off of the body that doesn't look right. Use
  calems for reference but find the originals first. The hair problem looks fixed."
- 2026-12-09 22:36 (Project Prism) Brennan: "Provide me the trainer back pictures for all the outfit case characters.
  You didn't provide them to me in GitHub when I gave them too you." - the original back sheets he sent 2026-12-02 are
  now in graphics/prism/sources/back_sheets/, and sent to him as a zip.
- 2026-12-09 22:42 Brennan: "Everything that you have on only your machine put into a GitHub folder so that the new
  chat can read through or have all photos/videos of everything we have completed/talked about." - done:
  docs/work_machine_archive/ on the prism and qa branches (README.md there says what is in it and what was left out).
- 2026-12-10 06:06 (Project Prism) Brennan: "Relook through the GitHub for help on the arm problem for the back
  pictures of the characters. There should be new stuff in the GitHub that was on the other machine that you can see
  now, so overlook the GitHub for new info that you didn't have before And overlook the review." Day-42 review:
  question 1 (start Hilbert/Hilda/Nate/Rosa standing once the arms are right) "A", "The arms are still wrong.";
  question 2 (the sheets) "C" - "Re look through the GitHub"; done items "These are good."
- 2026-12-10 07:23 (Project Prism) Brennan, day-43 review: "Look at the other outfits to match how the arms are
  supposed to be placed." Boxes on pose 1: Hilbert and Hilda "The arm is behind the shirt. Needs to be in the pocket
  where the shoulder would be."; Rosa "Arm is off of body needs to be in the arm socket to look normal".
- 2026-12-10 07:32 (Project Prism) Brennan, day-44 review (back-picture arms in the shoulder): "These look good now."
- 2026-12-10 07:54 (Project Prism) Brennan: "Anything else left on project prism?"
- 2026-12-10 07:57 (Project Prism) Brennan: "Do the full check. Go with day 39 change colors on every outfit" - the
  Outfit Case Color 1 / Color 2 recolouring stays on EVERY Black-White outfit (replaces his 12-03 "only Calem's to the
  grey" rule). Full check = every species in battle, menus/summary/Pokedex, 1080p/1440p/4K; merge only on his OK.
- 2026-12-10 09:42 (Project Prism) Brennan: "Overlook the review, main thing to check on is some bigger pokemon are
  shrunk down and brought to forward making them look like they're in the middle of the screen. This needs to be a
  focus to fix as it doesn't look right and very wrong." Day-45 review: merge question "B" (not yet); f1 Unown F "Looks
  good now."; f2 "Check each pokemon as some bigger pokemon are shrunk and brought too forward in the battle making
  them in the middle of the screen. Bring them closer to the front and where they should be located at the bottom left
  side. Try looking into where sprites were located and how they are supposed to look. A lot of them are wrong";
  boxes: "Ghastly is too low", "Mankey is too low.", Onix "too small and needs to be brought backward as he is too far
  forward.", Weezing "Looks too small", Rhydon "Needs to be brought backward as he is too forward", Aerodactyl/
  Dragonair/Moltres "Needs to be brought backwards too forward. Make bigger.", Crobat (front) "Something wrong with
  the sprite."; f3 "Are all species (all pokemon) shiny ? Do they all have shiny backs and fronts?"; f4, f5 "These look
  good."
- 2026-12-10 10:41 (Project Prism) Brennan: "Overlook review." Day-46 review: question 1 (small Pokemon) "B" (make the
  small ones bigger, sizes to pick from); question 2 (shiny pictures the same as the normal ones) "A" (recolour them);
  f1 "These look good, make sure to put in notes incase we want them to bring closer like the original sprites with
  the black/white option off. But it reflect the same zoomed in sprite on black/white."; f2 "These look good."; f3 "All
  of them look good. But one thing I don't like is the bigger pokemon sprites go up and into the enemy HP bar and cuts
  off their heads, maybe if the pokemon is very big we pull them down a bit like the original games sprites so that the
  tops don't get cut off."
- 2026-12-10 11:49 (Project Prism) Brennan: "Overlook review" Day-47 review: small Pokemon size "B" (52); f2 (shiny)
  "Looks good"; f4 "Check some of the backs of pokemon. They look to be facing the camera when they should be facing
  away. Them facing the screen is incorrect if they are on our team we should be seeing the back of the pokemon check
  this on all"; boxes: Eternatus Eternamax, Urshifu Rapid Strike, Calyrex Shadow "Still inside the hp box"; double
  battle Lugia "Handle this. Too low in double battles."
- 2026-12-10 12:42 (Project Prism) Brennan: "Overlook review." Day-48 review: f1 (backs facing away) "All look good.";
  f2 (HP box gap) "These look good"; f3 (double battles) "They're too small."; f4 (small at 52) "They look good."; f5
  "Medium pokemon need to stay medium not be small like the small pokemon" (box on Butterfree: "Medium sized pokemon
  need to stay medium not be small.").
- 2026-12-10 12:51 (Project Prism) Brennan: "Overlook review" Day-49 review: medium size "C" - "All 3 choices look
  exactly the same to me lol"; double battles "A" (at least 3/4 of its size).
- 2026-12-10 13:30 (Project Prism) Brennan: "Do all pokemon have animations like in the games?" 13:33: "I want to see
  how we could get animations from all other games for all other pokemon, this will be a test just to see what they look
  like. I think you can search to find the packs for all animations for all pokemon find them for me and show me what
  they look like in small videos." 13:38: "Look into how pokemon showdown does all generations. I believe they do
  animations for all pokemon"
- 2026-12-10 16:22 (Project Prism) Brennan: "overlook the review" Day-51 review (animation test video): question 1
  "A" - "Black-White style for all Gen 6-9 (matches Gen 1-5)": every Pokemon and form that is a still picture today
  gets the Black-White style animation (PokeAPI/sprites black-white/animated = Showdown "gen5ani": front, back, shiny,
  back shiny, female). No notes or red boxes.
- 2026-12-10 20:28 (Project Prism) Brennan: "overlook review" Day-52 review (animations for every Pokemon): question 1
  "A" - keep Honedge (front/back), Malamar (front/back) and Kubfu's back as their still Black-White shiny pictures.
  Video "all good"; shiny pictures "all good". Battle check note: "check as some pokemon sit lower than the screen and
  is hard to see. some small sprites sit too high, they look to be more in the middle they need to be lowered. also
  some pokemon pictures showed ghastly if it was like a trapinch, do these have backs but just want used or what? look
  into these". Red boxes: Tauros back "too small of a sprite"; Smoochum back "too high up, some small sprites are too
  in the middle they need to be brought down."; Trapinch (Gastly lead) "why ghastly if its supposed to be trapinch?
  check for this on other pokemon, do they have backs or no?"; Chingling, Timburr, Chandelure backs "way too low".
- 2026-12-10 21:38 (Project Prism) Brennan: "over look review" Day-53 review (back placement): question 1 "C" -
  a too-tall back pulled down up to 20, then made smaller. Question 2 "C" - smallest back 72, note: "these just need to
  be lowered a bit so they dont sit up so high." Box on Tauros (C): "i like this size but needs to be lowered so that
  its not so high up." Fixes note: "the now just needs to be lowered a bit more, but chandelure needs to be a bigger
  sprite and brought down a little"; box on Chandelure (now): "chandelure needs to be a big sprite it looks to small,
  its okay to move it lower and bring it bigger if it cuts off some of the bottom". Trapinch/Gastly: "gotcha this
  makes sense thank you."
- 2026-12-10 21:46 (Project Prism) Brennan, on a picture of the full-size Chandelure back pulled down 32 (its lamp
  under the text box): "this is too low for reference, needs to be brought up a little higher."
- 2026-12-10 22:51 (Project Prism) Brennan: "Overlook review" Day-54 review: question 1 (Chandelure) "A" - pulled
  down up to 20; question 2 "B" - every back 8 lower. Fixes: "These are good". Battle check: "Some of the first
  evolution pokemon are a little big. Like trapinch and Aron they just need to be a little smaller but still lowered
  so they aren't so high up". Boxes: Trapinch and Aron backs "Too big. Needs to be smaller"; Electivire back "Too small".
- 2026-12-11 09:11 (Project Prism) Brennan: "Overlook review" Day-55 review: question 1 "B" - the back's size counts
  the real height some ((height / 1.4 m) ^ 0.25). Battle check: "All These look good". No red boxes.
- 2026-12-11 09:14 Brennan: day-56 answer "A" - "Yes, merge Prism into polish now". 10:05: "Everything went into polish
  good? If everything is good publish to the main game" (v0.12.14). 10:23: "Work on project tandem to finish that work
  then work on project QA anything you find or want a fix or questions make a review page named whatever it is and
  Change 1 etc." (review pages are named "Project Tandem - Change 1", "Project QA - Change 1", ...). 10:51: "My friend
  checked the game and the publish you had said wasn't in the game. Can you check on this?" 10:56: "publish v0.12.15 as
  a GitHub release. Do this anytime I say to publish something." (when he says to publish, publish.)
- 2026-12-11 12:25 (Project Prism, after the merge): "Found something wrong from project prism, after the battle ends
  your pokemon go back to the original sprite and the toggle for black/white is in the wrong place in settings needs to
  be in the 3D section of the settings. Also trainers go back to the original sprite when battle ends." "Our pokemon are
  too far up need to be brought back, nurse joy is too tall. Some trainers have used the important trainer sprites we
  need to check for this." (Review page "Project Prism - Change 1".)
- 2026-12-11 13:45 (Project Prism - Change 1 review): q1 "B" ("Specifically noticed breeloom standing above the text
  box which is way to high. But lower all 8 pixels"); q2 "D" ("I will provide a sprite for the poke maniac") and in
  chat, with his sheet: "Use this picture for poke maniac."; f1 "Good here then"; f2 "Change the words "Now" into
  "Emerald" so we know that the basic is that." + box on Speed: "All these and other toggle settings that doesn't have
  to do with speed can go into the looks category."; f3 "The before/after didn't change what nurse job looked like on
  her height. She still looks the same height wise." (Review page "Project Prism - Change 2".)
- 2026-12-11 16:39 (Project Prism - Change 2 review): q1 "A" (Nurse Joy 24 px); q2 "C" ("i will attach the ones for
  which") with two sheets: "first picture, the Colectors / second picture, Bug Maniacs" (brawlzilla's, DeviantArt
  525697540 and 525681624); f1 "good for now, may change something if i see something else in game."; f2 "this is
  good"; f3 "all good"; f4 "looks good". 16:56: "ive noticed on all your pictures you look at around the region doesnt
  show the full backgrounds, make sure youre loading the full map so that all pictures are accurate on how the area
  looks with the background and all." 17:02: "the whole map needs to be shown whenever going to each area, this helps me
  see whats wrong with the backgrounds or surrounding areas" (see tools/qa/README.md, "Pictures for Brennan").
- 2026-12-11 17:27 (Project Prism - Change 3 review): f1-f4 good; q1 "D": "all these people should of had their own
  sprites with black/white, this sprite was only meant for Pokemaniac do not change anyone else other than the
  pokemaniacs to this sprite. if there is a sprite you have a question on ask so i can verify its the right sprite on all
  of these." (Review page "Project Prism - Change 4": a proposal for each, docs/qa/prism_change4_proposals.txt.)
- 2026-12-11 18:45: "is the sprite thats in emerald used the same for all of these townspeople in the original game or
  was it changed somehow one day?" (Answer from git history: the same in original Emerald/FireRed; only code names changed.)
- 2026-12-11 19:29 "overlook prism review" (Project Prism - Change 4): q1 (1-12) "A"; q2 "B" - "19, needs to be different
  sprite."; q3 "B" - "28, needs to be different sprite."; red boxes on rows 19 and 28: "use different sprite for this
  one". f1 no note/box (done). (Review page "Project Prism - Change 5".)
- 2026-12-11 19:54 "overlook review" (Project Prism - Change 5): q1 (#19) "D" - "give other suggestions, maybe look
  up for a sprite for him."; q2 (#28) "A" (trScientist_M); q3 (contest rivals Milo, Corbin) "B" - leave them with the
  Emerald sprite; f1 "these all look good, other than number 19, 28 which i think i answered". No red boxes.
  (Review page "Project Prism - Change 6".)
- 2026-12-11 20:09 "overlook review" (Project Prism - Change 6): q1 (#19) "A" - the Black/White man in the blue shirt;
  f1 "this is good, is this map kanto? i noticed its not 3D at all?" (Answered on "Project Prism - Change 7": yes, Two
  Island is Kanto; Kanto in 3D is Project ARIA's K7 (Treston), not built yet.)
- 2026-12-11 20:14 "overlook" (Project Prism - Change 7): f1 "make him a little shorter then hes good" (#19).
  (Review page "Project Prism - Change 8": 29 -> 25 px.)
- 2026-12-11 20:17 "overlook" (Project Prism - Change 8): f1 "yes thats good". All 28 townspeople done.
- 2026-12-11 20:18: "check those 2 thigns that are open" (Steve's grey costume; Frontier/Trainer Hill Bug Maniacs and
  Collectors). (Review page "Project Prism - Change 9".)
- 2026-12-11 20:28 "overlook" (Project Prism - Change 9): f1 (Steve) "good"; f2 (Frontier/Trainer Hill) "looks fine".
  Nothing open on Prism Changes 1-9.
- 2026-12-11 20:30: "publish it then overlook the tandem review" - published v0.12.16 (build f6aa12bb0421). Project
  Tandem - Change 1 answers (given 16:45): q1 "A" - your friend's game updated to v0.12.15 and Black-White is in Options;
  f1 "good". Project Tandem closed.
- 2026-12-11 20:33: "no questions, overlook project QA". Project QA - Change 1 answers (given 16:47-16:54): q1 (Battle
  Pyramid top) "A" - stand the sunset up behind the pyramid as a sky; q2 (S.S. Anne) "C" - "if anything is kanto 3D, let
  treston work on kanto 3D"; q3 (Route 115 east edge) "A" - "The mountain carried on past the edge, as high as it is, with
  the same full trees, ending at the sea"; q4 (Sky Pillar rounded rocks) "A" - "Yes, make it again and show me".
  (Review page "Project QA - Change 2".)
- 2026-12-11 22:19 "overlook review" (Project QA - Change 2): q1 (Route 115 bay) "B" - fill the bay with the same
  forest up to the other woods; q2 (Sky Pillar rock) "A" "but fix the corners" (red boxes "fix this edge" on both north
  corners); q3 (pyramid stripe) "B" - smooth the steps; f4 (S.S. Anne left to Treston) "good". Red boxes: pyramid low view
  right edge "move some of the background here"; Route 115 (25,46) top right "remove these trees"; (36,42) "remove trees"
  over the yellow trees along Route 114's south side, and over the forest past the edge "look back into the notes, the
  ground floor should be showing not leaves."; (36,72) "2D trees on the ground floor, trees need to be the same".
  (Review page "Project QA - Change 3".)
- 2026-12-11 22:54 "overlook the review" (Project QA - Change 3): q1 (the yellow woods past Route 115's new forest) "B" -
  carry the same red forest on over them. Red boxes: pyramid low view, under the pyramid's bottom row "black line here";
  Route 115 (36,42) the forest's trees "these trees need tobe like the ithers they dont have trunks"; (36,72) "the trees
  are doubled there needs to be only one trees along this diagonal". Sky Pillar's rock (note): "make it stepped like the
  mountain in front of it". (Review page "Project QA - Change 4".)
- 2026-12-11 23:29 "overlook the review" (Project QA - Change 4): f1 (pyramid) "good"; q1 (Sky Pillar steps) not
  answered, f3 note: "make all around the rock jagged like the mountain above". Red boxes: Route 115 (36,72) top right
  "these are too high", along the forest's foot "this gap needs filled better"; the trunks close-up "fix this corner" (the
  clearing by the mountain's east end), "some trees are sitting higher and also on top or meshed together".
  (Review page "Project QA - Change 5".)
- 2026-12-12 00:35 "overlook the Project Prism and Project QA reviews": Project Prism - Change 10 f1 "good job"
  (battle cut-off fix approved; nothing open on Prism). Project QA - Change 5 red boxes: Route 115 (36,72) along the
  forest's foot "some left over ground"; the corner by the mountain "this needs to be mountain texture", "check this back
  spot seems to be either tree or leaves under the mountain?"; Sky Pillar "look into how the game code codes rocks for
  mountains, so you can make the rock the same way the base game has its own mountains", "use these edges for reference
  when trying to fix the rock in the water." (Review page "Project QA - Change 6".)
- 2026-12-12 12:01 "overlook review" (Project QA - Change 6): f1 (Route 115) "looks much better" (approved); Sky
  Pillar's rock, red box at the game's camera on the rock's south part: "just fix this portion". (Review page
  "Project QA - Change 7".)
- 2026-12-12 12:20 "overlook review" (Project QA - Change 7): red box on the rock's close-up: "this needs to be same
  height from  the top and fill in the water spot". (Review page "Project QA - Change 8".)
- 2026-12-12 12:37: full batch test for Project QA - every town, route, cave and place - finding wrong textures, trees
  where they should not be, unfinished mountains, things not in 3D, trees or rocks too tall ("shoot into the sky");
  put it all in a review for him to look over.
- 2026-12-12 13:36: batch pictures must have the backgrounds loaded (no blue sky just because it had not loaded on the
  test's end); the batch must be 100% so he knows where the game stands; if maps load too slowly, research why and fix it.
- 2026-12-12 12:22 "overlook review" (Project QA - Change 8): f1 (Sky Pillar's rock) "that looks good" - approved, no
  red boxes. Project QA's own items all closed (the S.S. Anne in Kanto 3D stays with Treston / ARIA).
- 2026-12-11 22:31: battle move animations cut off the Pokemon's sprites when one moves forward ("my idea is the moveset
  has a box around it ... but i could be wrong"): look into it and put a review - part of Project Prism.

## Project QA - the Hoenn 3D review comes first (2026-12-02 22:49, session 014PwRDj)

- "i have also updated the Hoenn 3D review, annotate this within Project QA, then whenever i tell you to work on
  Project QA you will overlook the Hoenn 3D Review and make those changes, with before/after just like you provided
  in the reviews." Details and where his notes are: `docs/qa/HOENN_3D_REVIEW.md`.
- 2026-12-03 09:05-09:07 (the QA "two picks" page, the floor under the woods, on Littleroot, Rustboro, Routes 116 and
  121) Brennan: "Ground is good. But all trees need trunks." So: the floor under every wood past the maps is the ground
  under its trees (snowy in winter; voxel_mesh_builder.c WoodFloorTile, WJPC_WOOD_FLOOR_CROWNS=1 for the 11-22 crowns),
  and every belt tree lays its trunk and roots on it (voxel_tree.c EmitCell, the card at 224,0 from
  tools/voxel3ds/add_trunk_decal_card.py; WJPC_BELT_TRUNKS_OFF=1 for none).
- 2026-12-03 09:08 Brennan: "I have commented on project QA hoenn review. What about all the other fixes that was in the
  review. I need a review showing the before and after of them."
- 2026-12-03 09:24 (the picks page, the glow in caves and under water, options A-D) Brennan: "C, no glow and a bit
  darker". Done on every underground map (but Navel Rock, which has its own) and every underwater map: no bloom, 0.8
  exposure (voxel_gl.c sCaveExposure / sCaveBloom; WJPC_CAVE_EXPOSURE=1 WJPC_CAVE_BLOOM=1 for as before). He didn't
  say whether every cave or only the ones he marked - all of them for now, asked on the fixes review page.
- 2026-12-03 (Project QA, his Hoenn 3D review's "stairs not 3D"): Mt Chimney's and Sootopolis's flights laid as the
  Jagged Pass stairs he OK'd on 11-27 (voxel3d_pc.c Port_LayoutJaggedStairs - his review asks for these maps; the 11-27
  "only on jagged pass for now" note is how they're made); Magma Hideout's as the caves' real steps (CaveStairCell),
  its floors now at the heights its stairs climb (cave_relief.py, Lavaridge flights, --edge-floor); Rusturf Tunnel's
  one-wide rock stairs out in front of their face as Meteor Falls'. Shown on the fixes review page for his OK.
- 2026-12-03 (Project QA, his review's "pebble ricks are 2D" Safari Zone North, "the small rocks/boulders are 2D"
  Route 113): rock mounds as his 11-22 pick D for Rusturf - the General's small rock on the sand 0x0E2 (everywhere it
  is used), Route 113's ash boulder 0x219 and rock pile 0x21A (voxel_tree.c, cards from add_rock_cards.py). Pine trees
  (the Secret Base tree, Routes 118/119/121) and Mossdeep's trees: asked on the fixes page (A solid shapes / B the big
  tree's look / C leave) - standing their cutouts up straighter tried, no visible change from the game's camera.
- 2026-12-03 10:43 (Project QA) Brennan: "Put any of your questions in the Hoenn 3D review I will answer them there.
  Provide all details and before/after". So the questions (with their details and pictures, an answer box each, saved
  in the page's `answers` collection), every fix's before/after with his note, and what is left now live on the
  "Hoenn 3D review" page itself (artifact 422c532e-d6c6-4baa-96ec-fb8f1485c36f); the separate fixes page is no longer
  updated.
- 2026-12-03 (Project QA, his comments on the fixes page "QA - Hoenn 3D review fixes", read 11:07): glow question
  "Only ones I marked."; Mt Chimney/Sootopolis stairs "Yes go ahead."; pine and Mossdeep trees "Option A , yes show me
  one first."; Magma Hideout "Look at comments and fix what is needed fixed." - Magma Hideout 1F "Buildings need fixed" /
  "Buildings are still messed up", 2F room 1 "Fix door it's scrunched down", 2F room 3 "Fix the right side." and
  "Entrance is scrunched down.", 3F room 3 "Entrance is scrunched down needs fixed."; the woods: Littleroot "Trees have
  weird shadows on them, they also need trunks.", Rustboro "Trees need trunks, weird shadows on them.", Route 116 "Looks
  like there is doubles ground midway up them north and south." and "Stairs here need fixed.", Route 121 "Weird doubled
  ground again midway up the trees north side.", Route 103 "Try adding a ridge dirt like it is on the left side for
  example." and "Ground looks doubled north side top right", Safari Zone North "Ground is doubled midway up the trees
  north side.", Northeast "Ground doubled", Northwest "Ground doubled.", Southeast "Weird water texture under box.",
  Southern Island inside "All trees need trunks"; glow: captain's office "Glow is much better", Shoal Cave ice room
  "Rocks need to be 3D".
- 2026-12-03 (Project QA, Mt Pyre's new 3D gravestones came out with black tops): VoxelLighting_ModelShade read which
  side of a model's face is its outside off VOXEL_FACE_SHADE(...) numbers, all 1 under Gamma's lighting, so a drawn face
  went by its winding and the sides by the drawn rule - roofs and tops wound downwards took no sun (the Marts' and
  Pokemon Centers' roofs, Route 110's cycling road, Rustboro's fountain, hedge tops, Ever Grande's mountain). Read off
  the raw numbers now (WJPC_MODEL_SIDES_OLD=1: as before); in winter those tops now show their snow (his 11-22 rule).
  Asked on the review page whether to keep it everywhere.
- 2026-12-03 13:36 (Project QA) Brennan: "Overlook the Hoenn 3D review, read my comments and make a new Hoenn 3D Review
  with the new fixes and any questions you have so I can answer them. Things to make sure to fix: Doubles ground in woods
  and trees need trunks. Stairs that aren't 3D Magma cave building needs fixed. Fountain rustboro fix. Each question
  should have their own before/after so I can differentiate them to get a proper fix."
  His answers and comments on the review page (19:15-19:27 UTC): Route 103 ridge "B" - "Along the north water side." /
  "Add ridge on this north water line"; the woods' floor "C" (keep the ground everywhere) - "This is wrong. It needs to be
  ground underneath with the trees having trunks removing the weird shadows.", "Keep the before ground remove the weird
  shadow and add trunks to the trees.", "There is double ground this needs to be removed and only be the ground and the
  trees having trunks.", "Remove second ground layer. Should only be the ground then trees with trunks.", Route 116 "The
  ground is doubled half way up the trees. This needs to be removed and the trees should have trunks." and "One stair is
  still not 3D"; the solid Secret Base tree "A" (every Secret Base tree like it, Mossdeep's next); the lighting fix "A"
  (keep it everywhere) - Route 110 "This is good lighting", Petalburg and Ever Grande "Good fix"; Rustboro's fountain
  "A" (taller: a higher rim and a raised middle with the spout); Magma Hideout 2F room 1's door "Good now", 3F room 2
  "Building still needs fixed on left side."; Victor/Gloria running "C" - "This needs to be in project Prism review not
  project QA review."

- 2026-12-03 17:19 (Project QA) Brennan: "in the newest review after you overlook my comments, add a feature to where i
  can put a red box on any photo within the review so i can point out what needs fixing." and "all trees trunks needs
  to revert back to the original, the second ground layer in the forest is the main fix here." 17:20: "also add in a
  check in Project QA, the shadows for all the signs around the region look way to dark like overly shadowed."
  His Hoenn 3D review part 2 answers: woods crowns "C" - "all the trunks need to revert back to the original thats not
  what i had asked. the trees that did not have trunks need the games original trunks with them."; on the pictures:
  "all that is needed for change is to remove the second ground layer. revert all trees back to original trunks. this
  applies to all the ones you changed.", Route 116 "second ground layer needs removed, keep old tree trunks"; Magma
  Hideout 3F room 2 "O" - "the building on the right, left side of that building needs fixed."; Sky Pillar's top "A"
  (back floor a level up, real wall and steps - show first); Granite Cave "A" (the sandy slope 3D, ladders left);
  fountain "good, fountain looks much better"; Secret Base tree "looks good other than the trunk of the secret base
  tree doesnt look like its there at all, use the original secret base tree for reference."; stairs "abandoned ship
  deck is still 2D needs to be 3D."
- 2026-12-03 18:18 (Project QA) Brennan: "overlook the review with my comments and things ive pointed out, before giving
  me another review finish all things that needs fixed so you can give me a final product review without anything
  lingering that hasnt been addressed so we dont keep duplicating wrong things and so they are fixed the first time.
  the not done yet category needs to be finished before the next review you provide me."
  His review part 3: woods "lots of fixes, all trees need to be same size, check for bad shadows, doubled ground (could
  be the behind tree having a ground layer that makes it look like its raised ground)"; "i do prefer the bigger set of
  trees in the after"; signs "all good here."; Secret Base tree "looks fine here, unless you have another tree trunk idea
  for it that has a wider lower base to look more natural"; q15 B, q16 A; red boxes (marks collection) on the woods,
  stairs ("fix shadow on all stairs in the area"), Magma ("looks like everything is leaning towards the middle this
  needs fixed, check the heights in here"), the ship deck ("everything is angled, its not 3D."), Route 103 ("needs
  ridgeline, see box 3 for example"), Southern Island ("wrong trees", "half done tree").
  Asked 18:2x: tree size - "All original size"; Petalburg Woods' gap - "Ground, not leaves"; the ship deck - "Straight
  upright walls".
- 2026-12-03 19:17 (Project QA) Brennan: "overlook the QA - Hoenn 3D review". His part 4 answers: trees "make the trees
  bigger like you had before, i think those made the forest look more full", "i think you were right, the bigger trees
  made the forests look much better change these trees to the bigger ones you showed earlier.", "the doubled ground is
  good now", "the ridge on route 103 looks good"; stairs "stairs need to be like before not the after" / "stairs dont
  need to change they need to revert back to what they were before."; Mossdeep (q17) "they need to go back to what they
  were before." and red boxes on flat round trees "this needs to be 3D."; Secret Base tree "looks alot better, make
  this change to the secret tree bases"; deck "stairs are too far out you cant walk past them and would fall
  everytime", "make these same height" (the east stacks); Magma "these are cut off or doubled" (top row), "these lean in
  into the middle" (right drills); Sky Pillar "this is still not 3D, the whole sky pillar area needs to be 3D. and the
  background needs to be black background with stars if you can"; Granite "looks fine"; Route 121 pier "the corners need
  to be 3D"; Safari Zone north slab "the black line needs fixed", "this needs fixed".
- 2026-12-03 19:25 (Project QA) Brennan, picture of the Abandoned Ship deck with the middle stairs and the corner
  pillars (7,4 and 14,6) boxed: "suggestion maybe slide the top part back a few tiles to maybe try and make the second
  set of stairs fit in 3D. the pillars look messed up" - "add to QA Hoenn 3D Review". (To do before the next review.)
- 2026-12-12 19:24 (Project QA) Brennan: "overlook Project QA change 9 part 1 of 10" - his red boxes on 33 pictures
  (58 boxes: Ever Grande cliffs/bushes/hedges/archway/roof, Fallarbor doubled trees and spikes, Fortree heights,
  Lavaridge "redo to look like mountains stepped like the mountain to the right, add trees along the way", Lilycove stair
  side "squared not angled" and PC corners, the beach urn, every town's forest floor "ground and trunks on trees not
  leaves, check this for all forests", Mauville black triangle/edge/fence shadows, Mossdeep trees/stairs/rock, Oldale sign
  shadows, Pacifidlog "redo the 3D on these buildings", Petalburg hedge shadows and blue sky, Rustboro's roof statue "try
  making this 3D", Slateport planters/fences/market plants/building corners and the Cycling Road: "shadow on cycling road
  need fixed, this shouldve been fix by the old claude chat, why is this now not completed?", Sootopolis mountains'
  palette, stairs, water "like the sea water color", corner, fence; Verdanturf doubled trees, "rock/dirt trim here, we've
  done it before on one of the route", Battle Tent "show me a different 3D model that looks better for this give me ideas
  to choose from").
- 2026-12-12 19:26 Brennan: "further review pictures you make for the reviews, need to have the black/white toggle on so
  i can see the world with that on." (Standing rule: review pictures with WJPC_PRISM=1 / Black-White on.)
- 2026-12-12 19:58 Brennan: "overlook Project QA change 9 part 2 of 10, after you completer the first review." (48 boxes on
  Routes 101-112: forest floors, 2D trees lying behind 3D trees "check all over the regfion ... this seems to be a common
  problem", rock trims and sea edges, water to sea colour (Route 105, Route 111), Route 104's bridges ("raise it and makle
  both the entrance/exit leaned upwards so you can walk up it like a ramp"), Route 106 "all of this should be Sea i changed
  this once before?", Route 107 rocks, Route 108 "ferry needs a better 3D model", Route 110 under the Cycling Road "need to
  be 3D", Route 111/112 mountains and trees; Route 103 "this edge shouldve been completed in the old claude chat, why is it
  not?").
- Found 2026-12-12 answering the Cycling Road question: the qa branch's 2026-12-02/03 Hoenn 3D review fixes (28 commits)
  had never been merged into polish, so no release had them. Merged into polish (da1233ed85).
- 2026-12-13 13:54 Brennan: "work on the 3D model tool to make the new 3D models that are needed" (Ever Grande archway and
  League roof, Rustboro's roof statue, Route 104's bridges, the Route 108 ship); 14:00 "research into how to better your
  3D modelling tool to get the best 3D models and best results" - done with Emerald 3DS's newer generator (dev branch).
- 2026-12-13 14:57 Brennan: "we need to put in something that keeps a checkup on whenever Emerald 3DS makes updates and
  those updates gets pushed to our game anytime they do update it, further going" - tools/voxel3ds/e3ds_sync.py, run
  daily by a scheduled task, pushes updated models to polish (log: docs/qa/E3DS_SYNC_LOG.md).
- 2026-12-13 22:37 Brennan: "overlook Project QA change 9 part 3, 4, 5, 6, 7. after reviewing add this into Project QA -
  Change 11 so it is all together. some fixes may have been fixed already but make sure all things get fixed, look into
  why some places are reverted back to before i had made fixes from the old claude chat like Magmas cave and others. i
  fixed the lighting in caves and the sloping problem and now it is back this needs to be fixed. work overnight on this
  ... continue on it all until i tell you i am awake. if any artifacts come up auto approve them. work all night."
  (Parts 3-7: 131 pictures, 233 boxes - Routes 113-123, the Battle Frontier, Jagged Pass, Mt Chimney, Mt Pyre, Petalburg
  Woods, the Safari Zone, Sky Pillar ("make the background black with stars and galaxies and nebulas around"), Southern
  Island, Routes 124-134, every dive area ("show me what algae scattered around and looks more like a natural occurring
  sea floor looks like"), the Abandoned Ship ("these areas are wayy to bright, this should have been already completed
  why is it not in this build if its done by the old claude chat?"), Artisan Cave, Magma Hideout, Meteor Falls ("all of
  this looks sloped in it should not be", "all caved in needs to not be").) Why: the Dec 2-3 fixes were on the qa branch,
  merged into polish only 2026-12-12 21:20; Change 9's pictures (16:24) and releases v0.12.14-17 predate it. One piece
  lost in that merge (voxel_tree.c, cut large trees standing whole) restored 2026-12-14. Everything goes on one page,
  "Project QA - Change 11", with the open part 1-2 boxes from Change 10.
- **Brennan 2026-12-14 07:42 (widescreen):** "I play with widescreen off because it messing with the UI menu it makes it
  way to big for the screen and all cut off." Test with widescreen off; whether to fix the widescreen menus is asked on
  Change 12 (question 1).
- **Brennan 2026-12-14 08:30 (Change 12):** "Finish the rest of the fixes. Once they are all done continue onto a new full
  review. With all the recent fixes complete a full review over the region again into one full review that I can overlook
  and add red boxes for more things to fix."
- **Brennan 2026-12-14 09:25 (Frontier curbs; Emerald 3DS models):** "The curbs looked way to tall in the frontier they need
  to be lowered, all the curbs in this area need fixed as I only saw you fix a few that I boxed. If the Emerald 3DS changes
  a model I want to see ours and I want to see theirs so I can choose which looks better. This goes towards the curbs
  problems I see you speaking about. I want to look at their models and consider using them." So: every Frontier curb is
  5 px (his pick of flat / 3 / 5 px asked on Change 12); and nothing Emerald 3DS changes goes into the game by itself any
  more - each changed map is shown ours | theirs on a review page and he picks (tools/voxel3ds/README.md "Ours or theirs").
- **Brennan 2026-12-14 20:03 (Change 12 answered; Change 13):** "make sure all background trees have stumps/trunks like
  original, any fixes that we make in the region look for similar problems and use what we figure out to fix those similar
  problems. try making the lava in the lava caves real lava, i want to see the before/after ... overlook all the the
  reviews, i have answered all. fix everything that needs to be fixed. fix everything completely before making a new
  review ... if there are any questions ask me and provide the before/after of the question so i can answer it for you.
  complete all fixes." Rules from it: every fix is applied region-wide to the same kind of problem; no new review page
  until every boxed item and note is done; questions go to him with before/after pictures. Trunks: shown 4 looks, his pick
  "B - Drawn stumps" (the game's drawn stump and ring under every tree, no 3D trunk). Change 12 answers: q1 A (fix the
  widescreen menus), q2 D (Route 103's bank wherever land meets water), q3 B (Ever Grande's west cliff in rough steps),
  q4 "show me pictures of each" (Battle Dome A/B/C), q5 A (Route 120 log bridge with rope rails + mossy boulder), q6 A
  (S.S. Tidal full size at the West pier - "show me both the smaller version and full size"), q7 "I need pictures"
  (Verdanturf Battle Tent A-D), q8 C (Pacifidlog's edges cleaned - "try also building them new"), q9 D (every curb 3 px,
  under the flags too, the ground in front flat). Boxes and notes: docs/qa/change12_answers/.
- **Brennan 2026-12-14 21:06 (lava):** "revert back the lava to the original i dont like how it looks, maybe try making
  the lava move around or slosh around?" The molten recolour is off; the drawn lava sloshes (heaves and sways).
- **Brennan 2026-12-14 21:2x (interiors' black background):** shown A (the back wall's drawing carried out), B (its colour),
  then a mock-up of each room standing in its town: "just keep the original black and mark this complete." Interiors
  keep the black round the room (WJPC_INDOOR_SURROUND stays a test option, off). Menus: "i believe i had it set on 1440p
  and it would go bigger than my screen like the before" - the cover-crop fixed in c717713fbe; 1440p checked both ways.
- **Brennan 2026-12-14 22:0x (Pacifidlog):** shown the Change 12 model vs a hut built new (round walls, domed thatch
  roof, finial; the roof takes the season's colours like the drawing): "New build". At 22:05: "tops of houses in
  pacificlog the backs are blue" (the roof's back half read the sea past the drawn roof - now the front's thatch,
  mirrored), and the deck's square notch on the hut row is gone (that row is sea with the deck's straight north edge).
  The old model (4286) is dropped from buildings.bin; WJPC_PACIFIDLOG_OLD_HUTS=1 hides the new ones (test aid).
- **Brennan 2026-12-14 22:05 (red boxes on the Change 13 pictures):** "route 103 bank on top left side doesnt look
  right, fill in the blue triangles with ground" - the wood's front and sides by the sea lie on ground, the bank its
  edge (the sea under a shore tree stays only where the sea is north of it - his 11-20 "ZERO green ground ... behind
  the back row"); "fix what is in red" - Route 123's pier curb end (an 8 px walkway rail inside the 3 px curb: none in
  the curb maps now), Slateport's canal corner (the same), the Frontier's canal curb under its last flag (the flag's
  drawn pole lay on the raised curb: plain curb under the 3D flags; and four curb ends/corners the sign scan took for
  posts dropped from signposts.bin).
- **Brennan 2026-12-14 22:09:** "continue onto the rest of all the fixes, compile all photos with questions underneath
  each of the photos they go with if any ... work on all fixes and dont stop for anything. create a review after youve
  completed all fixes. provide photos of before/after so i can see the differences, continue through the night until i
  say i am awake. REMEMBER DONT create a review until ALL FIXES are completed with a before/after photo of it ... do
  not leave any fixes behind, fix all." So: the next review page (Project QA - Change 13) only once every item is done,
  each with its before/after; questions sit under the picture they belong to.
- Brennan 2026-12-17 11:37 (Project QA Change 13, Ever Grande City after picture): "Ever grande city left side mountain
  needs to be sloped not blocked like how you have it now it should match how the front left is sloping downwards."
  This replaces his earlier pick (Change 12 q3 "B", the west cliff in rough steps - evergrande_west_steps.py): the
  west side is one smooth slope down to the sea, as the front-left (south-west) is. Same message: "This algae needs
  removed" (the dark trench round the dive areas: no algae on it).

- Mt. Chimney (Brennan 2026-12-17 16:24): it must read as a mountain - the lava pool is the top, the land round it lowest at the outer sides and stepping UP to the summit (ledges like the stepped rock east of the path); the rock north of the lava raised so there is no angled part; the lava must not be darkened by shadows. Engine: BeltField summit flank (WJPC_SUMMIT_FALL_OFF=1 off), lava unshaded (WJPC_LAVA_SHADOWS=1 off).
- Mt. Chimney (Brennan 2026-12-17 16:35/16:36): the rock pieces standing in the lava must not be red (rock colour); no thin black lines along the steps or dark wedges at their ends. Engine (voxel_gl.c): lava-cell faces that are not level take the rock's colour; slanted back faces baked black keep most of the floor's light (WJPC_SLOPE_DARK=1 off).
- Mt. Chimney (Brennan 2026-12-17 16:59 / 18:06): the walkway to the meteorite machine hovers over the lava - "the whole walkway should be hovering above the lava", no ground connecting it to below.

## Project QA - Change 14 (Brennan, 2026-12-29)

- **Brennan 2026-12-29 16:50 (see-through, new feature):** "a feature to add, whenever walking some trees cover NPCs and your
  character because of 3D if you walk behind a building or trees, anything that covers your character make it shaded through,
  picture for reference. i think this will help being able to see what you're doing whenever behind an object. some NPCs are
  covered and you cannot see them when they are behind trees or even tall grass so you cannot find them." (His picture:
  another game, the tree in front of the player drawn faint with the player showing through it, the trees beside it solid.)
  Done (`src/platform/voxel3d/voxel_see.h`): whoever is covered - the player, his follower, any NPC or trainer in sight - is
  found by asking the graphics card each game frame how much of them shows; the trees and buildings in the way turn faint
  whole (fade in 0.16 s, out 0.28 s), anything else in the way (long grass, a cliff, a bridge, a bush) only in a soft round
  window about the person. With nobody covered the picture is the same as before, pixel for pixel. Trainers hidden as a tree
  or a rock and invisible Pokemon are not given away. `seethrough=0` in WallysJourney.cfg turns it off (default on);
  WJPC_SEE_OFF=1 the same for a test run. Emerald 3DS only draws a pale blue outline of the player, so this is our own.
- **Brennan 2026-12-29 16:50 (tools):** "look into 3D programs Godot and blender for help with 3D". What each can do for this
  game, tried hands-on: docs/qa/BLENDER_GODOT.md.
- **Brennan's answers on the ten Change 13 review pages (2026-12-18 to 12-29)** are kept word for word, with his red boxes, in
  docs/qa/change13_answers/ (answers.json; STATUS.md lists every one with its state). What he repeats, so it is a rule for
  the whole region:
  - **The ground under trees is bare ground, everywhere, never a picture of trees or leaves**: "it needs to be bare ground
    underneath all trees through the region, it should not be a stretched tree picture at all, revert the ground back to how
    it was before!" Where a wood climbs, gaps are filled with real 3D trees ("needs to be 3D trees not picture of trees filling
    in the space").
  - **Stairs are real steps, not slopes** ("stairs need to be not sloped but like the stairs before").
  - **Bridges hover over the ground or water with nothing sloping up into them; ramps at both ends, posts and ropes.**
  - **The big round and long bushes stay as they were before Change 13** (no raised mounds), and no flat drawing of the
    bush or the tall grass lies under them.
  - **Ninja Boys hide behind their panel** (Route 119): "it needs to be a ninja boy hidden behind the panel dont remove it".
  - **Route 115's north rock is the model for a mountain past a map's edge** ("the slope and everything there looks perfect"):
    docs/qa/FIX_PATTERNS.md.
  - **An island or a mountain past its map's edge comes down to the sea on every side** - no brown background, no cut-off rock, no
    hanging triangles (Mt. Pyre "weird background shouldnt be brown", "both boxes still need fixed"; Southern Island "the upside
    down triangles need removed"). `--fall`, tools/voxel3ds/README.md.
  - **A forest past a map's edge stands on one level**, its front trees whole, with bare ground under them (Safari Zone North: "the
    forest should be the same height not lowered i the back and the front of the trees are cut off").
  - **Trainer Hill is a tall building** (Route 111: "should be a tall building").
  - **Route 104's dock is a rope bridge hovering over the lake**, ramps at both ends, posts and ropes ("make it look like a bridge with
    like rope and posts"); Route 114's bridge has posts and ropes too ("try adding posts and ropes").
  - **Stairs up a wall leave the floor at their top free to walk round** (Sky Pillar: "the stairs are too far up and you cant go around the
    top of them to go to rayquaza"; the same wish as Victory Road's on 2026-11-24): they come down in front of the wall.
  - **Every drawn rock on a floor is a 3D rock** (Sky Pillar's top, "needs to be 3D").
  - **When one small spot is wrong, only that spot changes** (Route 124: "the little section in the before needs fixed not the whole
    rock").
  - **Rooms: furniture stands in 3D, nothing of it is left painted on the floor or on the wall behind**, tops and backs of cases, desks and low
    walls belong to the piece ("backs of display is stil on the ground", "top of desk is on the floor", "looks like the tops of all the walls in
    this area are not lined up properly and show onto the floor above it", "all computers and desks need to be 3D", "couches need to be 3D").
  - **Pillars are round where the others are, one width from top to bottom** ("pillar needs to be a cylinder and not wider on the bottom", "this one
    pillar is different than the others it looks blocky").
  - **Stairs to another floor go up into a dark opening** ("stairs need to be going up into the entrance like its going up then dark at top of stairs",
    "the stairs need to look like theyre going upwards"): Mt. Pyre's, Devon's, the Trick House's.
  - **A door stands upright in the wall** ("looks like the door is laying flat it needs to be upright"): the Trick House's paper doors, shut and open.
  - **Who sits on a stool sits on top of it** ("lady needs to be on top of chair not inside it").
  - **May's house: only her mom in there** ("no this sprite is the ninja sprite it should only be mays mom in here noone else").
  - **The Battle Palace's archway, the walls beside it and the deck's railings are 3D** ("archway and surrounding walls need to be 3D"),
    and so is the roof of the Weather Institute ("top of the weather institute needs to be 3D"): Blender models, tools/voxel3ds/blender.
