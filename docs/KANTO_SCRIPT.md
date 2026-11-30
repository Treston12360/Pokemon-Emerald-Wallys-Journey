# Project ARIA — game script (dialogue drafts for the owner to approve)

**Spoiler file.** Owner (Treston) writes/approves everything here before it goes in the game. Status per scene:
**DRAFT** (waiting for owner) · **APPROVED** (owner OK, not in game yet) · **IN GAME**.
One `>` line = one text box. Owner edits win; mark what changed. Story source: `docs/KANTO_PROJECT_ARIA.md` §3.
Owner rule (2026-11-14): **don't keep having people tell the player to rest** — it got repetitive.
Owner rule (2026-11-14): **American spelling** (color, honor, neighbor, traveler...) — the players are American.
Owner rule (2026-11-13): longer dialogue is welcome when it makes a scene land; every NPC and trainer gets
lines that fit who they are.

**Continuity warning — November 16, 2026 (not a retroactive approval):** Ch.3 scenes 3.4–3.6 and the old Lavender resident line in Ch.4 scene 4.2 were **approved/implemented historically but are now SUPERSEDED BY NEW OWNER-LOCKED PLOT DECISIONS**. The old text is preserved below to show what is still **IN GAME**, not what should be written going forward. **Do not implement more scenes using the forced-Kiyoshi-seal or certain-Rocket-collapse explanations.** For revised **DRAFT dialogue** and complete Chapter 6–14 prose see `docs/KANTO_NARRATIVE_SCENES_DRAFT.md`; for who knows what and reveal order see `docs/KANTO_STORY_QA_MATRIX.md`. The new lines are **not owner-approved or in game** until reviewed and scripted.

---

## Chapter 0 — The call (Littleroot → Slateport)  · APPROVED

**Trigger:** first time the player wakes at home after the first Champion win (Hall of Fame done).

**0.1 Mom (downstairs, by the TV)**
> MOM: Well, look who's up! Good morning, Champion.
> ...I don't think I'll ever get tired of saying that.
> The phone hasn't stopped ringing, you know. Reporters, neighbors, people I haven't heard from since we
> left Johto. Everybody wants to say they know you.
> Oh! One of those calls was Professor Birch.
> He asked you to come over to the lab as soon as you're up. He said it wasn't urgent...
> But he sounded uneasy. Not like himself at all.
> And he called twice. Birch doesn't call twice.
> Go on. I'll keep breakfast warm.

**0.2 Birch (lab)**
> BIRCH: {PLAYER}! Sorry to drag you over so early.
> You remember the Pokémon that started turning up all over Hoenn? The ones that had no business being here?
> I've spent months on it. Pokémon from regions an ocean away, living in our grass like they were born there.
> No migration, no shipments, no explanation. They're just... here.
> Last night Professor Oak called me from Kanto.
> It's started there too. And it isn't slowing down, it's getting worse. Whole routes changing in weeks.
> Oak has a team looking into it. The best researcher in Kanto is leading it, apparently.
> And he asked for you. By name.
> He said that you've already stood in the middle of one crisis and walked out the other side, and he'd
> rather have that on his team than another theory.
> ......
> I won't pretend I'm thrilled. You only just got home.
> But I'd be lying if I said I didn't agree with him.
> (Birch hands over the S.S. Ticket.)
> {PLAYER} received the S.S. TICKET!
> BIRCH: The S.S. Anne leaves from Slateport. Oak will meet you at the dock in Vermilion City.
> I'll talk to your mother. ...Actually, she probably already knows. She always does.
> {PLAYER}... be careful, all right? Kanto isn't home.

**0.3 Mom (on the way out)**
> MOM: Kanto, hm?
> Your father left for somewhere far away once, too. I spent a long time waiting by the phone.
> ......
> But you're not him, and this isn't that. You're going because someone needs help.
> Call me when you get there. Every once in a while, okay? Even just to say you ate something.
> I'm proud of you. Now go, before I change my mind and hide your shoes.

**0.4 Wally (Slateport harbour, by the S.S. Anne)**
> WALLY: Leaving without saying goodbye? That's cold, even for you.
> Birch told me. Kanto, huh.
> ......
> You know, a year ago I couldn't walk up Route 111 without stopping to catch my breath.
> Now I'm standing here telling the Champion not to worry about the Champion's seat.
> Funny how that works.
> Don't worry about the title. I'll keep the seat warm. I'm good at that.
> ...Hey. One more thing.
> Kanto has its own League. Eight badges, same as here.
> Everyone over there grew up hearing Kanto is where the real trainers come from.
> If you're going all that way anyway... go take their badges. All eight.
> They'll take one look at a trainer from Hoenn and think you got lucky. That our League is the easy one.
> Don't let them. Prove them wrong. Show them what Hoenn is made of.
> I'll keep the seat warm for you. And come back. I still owe you a rematch.

**0.5 Boarding**
> SAILOR: Ticket, please. ...The Champion! It's an honor. Welcome aboard the S.S. Anne.
> (Owner 2026-11-14: no cut to black — the player is on the real S.S. Anne for the voyage: explore it and battle
> its trainers (new lines, task S-ANNE). Stepping off the ship = docked in Vermilion → 0b.)

---

## Chapter 0b — Arrival (Vermilion dock → Pallet)  · APPROVED

**0b.1 Vermilion dock**
> OAK: Ah! You must be {PLAYER}! Welcome to Kanto!
> I'm Professor Oak. Birch speaks very highly of you. More than he does of most people, and he's known me
> for thirty years.
> I'm sorry to rush you straight off the boat, but I'm afraid there's no time to show you the sights.
> My lab is in Pallet Town. There are people there you need to meet.
> (fade to black → Oak's lab. Vermilion is NOT marked visited — no Fly there yet; owner 2026-11-13)

---

## Chapter 1 — The investigation team (Oak's lab)  · APPROVED

**1.1 Introductions**
> OAK: {PLAYER}, allow me to introduce Dr. Elias Varnell.
> If you've read anything about space-time research in the last twenty years, you've read his work.
> He is the finest researcher in Kanto. I'd say the world, but he'd only argue.
> VARNELL: You flatter me, Samuel. And you exaggerate.
> {PLAYER}. It's a real pleasure.
> I read every report from Hoenn. Groudon. Kyogre. Rayquaza, brought down from the sky.
> And in every report, the same name, right in the middle of it.
> Legendary Pokémon. Forces that shape the land and the sea and the sky.
> I've spent my whole life studying Pokémon like that. Their traces, their old records, the marks they leave
> in space and time. Always from a distance. From behind the glass of an instrument.
> You stood right in front of them. And you're still here.
> I'm leading the investigation into these anomalies. I'd be very glad to have you with us.
> OAK: And this is my grandson, Blue. He's been working with Dr. Varnell for... how long now?
> BLUE: ......
> BLUE: Long enough.
> BLUE: So this is the Champion you shipped in from Hoenn.
> Gramps, we had this handled. I've been mapping these things for months.
> OAK: Blue, nobody is saying you haven't—
> BLUE: Then why is there a stranger standing in the lab?
> ......
> BLUE: Whatever. Do what you want.
> Just stay out of my way, Champion.
> (Blue leaves.)
> OAK: ...Forgive him. He hasn't had an easy few years.
> VARNELL: He'll come around. Blue's a good young man. He just doesn't like sharing his work.
> I suppose I taught him that.

**1.2 The first assignment**
> VARNELL: Now. Down to business.
> We call them anomalies, but really they're tears. Small breaks in space, where something from somewhere
> else slips through.
> Something is happening inside Mt. Moon. Our instruments call it a "meteorite anomaly". The hikers call it
> a light in the tunnels that won't stay in one place.
> I'd like you to look into it.
> I built this for exactly this kind of work.
> {PLAYER} received the RIFT SCANNER!   (name approved by owner)
> VARNELL: If you find a tear, point the scanner at it. It will read it, and then seal it.
> Every tear we close tells us a little more about what's causing them.
> Oh, and one practical matter.
> Since the Rocket years, the League has locked down anywhere that could be dangerous. Only licensed Kanto
> trainers get in. The same goes for field moves: your Hoenn licenses don't count on this side of the sea.
> So I've taken the liberty of registering you for the Kanto Gym challenge.
> Consider it my thanks in advance.
> OAK: Pewter City is on the way to Mt. Moon. Brock's Gym is there.
> He'll give you a proper Kanto welcome, I'm sure.
> Good luck, {PLAYER}. And thank you for coming all this way.

---

## Owner answers (2026-11-13)
- 2026-11-14: Ch. 0 plays the same morning as Norman's post-game visit (wake up, Mom and Dad as normal, then
  Mom passes on Birch's call — **he sounded uneasy**). Birch doesn't say "sit" (there's nowhere to sit) and
  doesn't ask about the Pokédex in this scene. Two separate tickets: Briney's S.S. Ticket, Birch's S.S. Anne Ticket.
- RIFT SCANNER: approved. Wally's tone: approved (his line now means "don't let them look down on Hoenn").
- Mom doesn't see Birch — he called the house; she passes it on (0.1 fixed).
- Varnell's "forces" = the legendaries (Groudon, Kyogre, Rayquaza); said plainly now (1.1 fixed).
- No cap on dialogue length, as long as it makes sense.
- Lt. Surge stays the **3rd** Gym, as in FireRed. The arrival in Vermilion is only the dock scene; the player
  comes back to Vermilion on foot later, the same way as in FireRed.

- Blue's past may be hinted ("He hasn't had an easy few years", "I suppose I taught him that") — keep.
- Mom 0.3 mentioning the father leaving — keep.
- **Chapters 0, 0b, 1: APPROVED** (2026-11-13).

---

## League battles (S-LEAGUE)  · APPROVED (owner 2026-11-14) · IN GAME
Lineup (owner 2026-11-14): Blue = Viridian Gym (8th); Janine = Fuchsia; Elite Four Lorelei, Bruno, Agatha,
**Koga**; Champion **Lance**. Lorelei/Bruno/Agatha keep FireRed's lines until S-TALK.

**L.1 Blue — Viridian Gym (ch. 10)** (v2: owner 2026-11-14 — Blue does not suspect Varnell; no hints)
> So you made it. Seven badges. I figured you'd quit somewhere around Celadon.
> This used to be Giovanni's Gym. Team Rocket's boss, running a League Gym, and nobody noticed.
> When the League asked me to take it over, I said no three times.
> Gramps finally talked me into it. He said a Gym should belong to someone who lost everything here and still came back.
> ......
> I lost everything in that Champion's room once. I've spent a long time getting it back.
> I've been watching you since Mt. Moon. You don't fight like a tourist.
> So no holding back. This is my Gym, and I'm not the guy who lost to Red any more.
> **(defeat)** BLUE: ......Yeah. Okay. I get it now. That's what Gramps saw in you.
> **(badge)** BLUE: Here. The Earth Badge. That's all eight. / With all eight, the League will let you onto Victory Road. / Take this too.  (then TM26)
> **(talk again)** BLUE: Don't make that face. Losing to you doesn't feel like losing to Red did. / Go win it. Then tell Gramps and Varnell yourself. They'll want to hear it from you.

**L.2 Koga — Elite Four, ~~4th room~~ 1st room (owner 2026-11-15; the closing line below was written for the last room and must be redrafted)** (v2: his real voice — HGSS/FRLG Koga: "Fwahahaha!", ninja of the shadows, proud father)
> Fwahahaha! So the traveler from Hoenn reaches my chamber at last.
> I am Koga of the Elite Four! I live in the shadows, a master of the ninja arts!
> I left the Fuchsia Gym to my daughter, Janine. She told me of her battle with you. She did not hide that she lost.
> Good. A ninja must face defeat honestly before she can rise above it.
> Now it is my turn. Confusion, sleep, poison... my techniques strike from where you cannot see!
> Prepare yourself!
> **(defeat)** KOGA: Fwaha... Ah! You have proven your worth!
> **(after)** KOGA: Your strength is no accident. Janine was right to respect it. / Go. The Champion awaits. Show him what you have shown me.

**L.3 Lance — Champion** (v2: his real voice — the Dragon Master, honorable, protector of Kanto)
> I've been waiting for you, {PLAYER}.
> I knew the day would come when a trainer from another region stood in this room.
> I am Lance, the Dragon Master, and the Champion of Kanto.
> Dragons are mystical Pokémon. Hard to catch, harder to raise, but their power is unmatched.
> I've fought to keep this region safe. Against Team Rocket. Now against whatever is tearing at Kanto.
> You're a guest here, but I won't hold back. You've earned a real battle.
> No more words. Let's begin!
> **(defeat)** LANCE: ...It's over. I haven't lost like that in a long time. You're a true Champion.
> **(after)** LANCE: There's no shame in losing to strength like yours. / You've earned the Hall of Fame. Come. I'll walk you in.
> **(Hall of Fame — Lance in Oak's FireRed spot)** LANCE: This is the Hall of Fame. / Every trainer who has beaten this League is recorded here, along with the Pokémon who got them through it. / {PLAYER}. You've worked hard for this. / Congratulations. You and your Pokémon are part of Kanto's Hall of Fame now.
> (Ch. 11's vault scene comes after this and is written with that chapter.)

**L.4 Janine — Fuchsia Gym**: waiting on her sprite (see owner question); lines drafted with chapter 7.

---

## Chapter 2 — Mt. Moon, the first tear  · APPROVED (owner 2026-11-14) · IN GAME
Beats (owner 2026-11-14: narrative-driven, scripted events; use spots FireRed left empty): the tear is on the
old Rocket spot by the crater on B2F (in game, mechanics done). Owner 2026-11-14: **no Pokémon fall out of
tears** — the anomaly Pokémon are simply *there* in the wild, where they don't belong.

**2.1 Mt. Moon entrance (Route 4 side) — a Hiker, scripted: he stops you on the way in**
> HIKER: Hey, hold on! You're not heading in there alone, are you?
> I've walked these tunnels for twenty years. I know every echo in this mountain.
> Three nights ago the lights started. Down on the lowest floor, by the old crater.
> Not torchlight. Not Clefairy. A color I don't have a word for.
> My Geodude won't go past the second floor any more. It just sits down and won't budge.
> ...You've got that look. The one people get right before they do something stupid.
> Fine. If you see it, don't touch it. And if the ground starts humming, run.

**2.2 B1F — a Camper and a Lass by the ladder (talk to them)**
> CAMPER: There are Pokémon down there that aren't from here. I've never seen them in any book.
> A week ago they weren't there. Now they're just... living here. Like they always were.
> LASS: He's been saying that all day. ...I believe him, though. I saw one too.

**2.3 B2F — Miguel at the fossils (rewrite of his FireRed scene; fossils kept)**
> MIGUEL: Stop right there! These fossils are mine — I mean, they're the museum's — I mean...
> Sorry. Sorry. I've been down here two days. I haven't slept.
> I came to dig. That's all. Then the crater started glowing, and Pokémon I've never seen started turning up
> in the tunnels. Like they'd been here forever.
> I'm not leaving these fossils down here with whatever that is. But I'm not going near it either.
> You look like you've handled worse. Prove it, and I'll trust you with one of them.
> (battle — his team rebuilt for this point in the story, task L4)
> MIGUEL: ......Okay. Okay, you're the real thing.
> Take one. Dome or Helix. The museum in Pewter can bring it back to life.
> I'll take the other one and get out of here before the ceiling falls on me.

**2.4 The tear — scripted, as you step in front of it**
> (The Rift Scanner starts beeping. The beeping gets faster.)
> (The room flickers violet.)
> {PLAYER} held up the Rift Scanner.
> ...Reading...
> ...Reading...
> ...Seal complete.
> (shake, flash, the tear is gone; the room is quiet)

**2.5 Varnell calls (PokéNav), right after**
> VARNELL: {PLAYER}! My instruments just went quiet. That was you, wasn't it?
> Remarkable. Truly. Do you know how long I've spent watching these readings from behind a screen?
> And you closed one on your first day. Samuel was right about you.
> The data's coming through now. It's... more than I hoped. Much more.
> When you're ready, head on to Cerulean. There've been reports from the city, and I don't like the sound of them.
> Oh, and {PLAYER}... thank you. You have no idea how much this means to me.

**2.6 Blue — on the way out of Mt. Moon (Route 4 exit), scripted**
(Owner 2026-11-14: Blue is chasing the same anomalies, so you run into him from time to time — not every
chapter. He's cold at first; respect builds over these meetings until you investigate together.)
> BLUE: ......
> So it was you.
> My readings on that crater went flat ten minutes ago. A week of data, and it just stopped.
> I was going to close it myself. Tonight. I had the whole thing mapped.
> ...Whatever. It's closed. That's what matters.
> Did it give you anything? Before it went? A pattern, a pulse, anything?
> ......
> Figures. Those scanners read everything and tell you nothing. I've been saying it for months.
> Next time you find one, don't just slam it shut. Look at it first.
> (He walks past you, into the mountain.)

---

## Chapter 3 — Cerulean / Bill's cottage: the man from the fire  · APPROVED (owner 2026-11-14) · IN GAME
> **2026-11-20 (owner): the text below is the OLD version, still what's in the game.** The canon is now the newer
> Kiyoshi draft: Varnell genuinely tries to save him, the player helps, and Kiyoshi's connection to his own time gives
> out during the rescue (nobody seals it on him). Rewrite pending owner approval of the exact lines
> (KANTO_NARRATIVE_SCENES_DRAFT.md; data/scripts/aria_ch3.inc).
Owner direction 2026-11-14: a monk from the Brass Tower fire (Ecruteak, ~150 years ago), pulled through by
accident; begs you not to close it; Varnell says you must; he fades screaming "It burns!"; Varnell is
excited and hides it. Name below is a placeholder (owner to choose). His team: old Ecruteak Pokémon
(e.g. Hoothoot/Noctowl, Misdreavus, Houndour, Gastly line) — levels in L4.

**3.1 Cerulean — an Officer at the north exit (Nugget Bridge), scripted**
> OFFICER: You're the trainer from Hoenn, right? Professor Oak said you might come this way.
> We've had calls all night from up the cape. Smoke, but no fire. Somebody screaming in a language
> nobody can place. People are calling it a ghost.
> Bill, the PC guy, lives out at the end of Route 25. He's the one who called it in.
> I'd go myself, but... look, I've got a city to keep calm. Can you check on him?

**3.2 Bill — outside the Sea Cottage, shaken**
> BILL: Oh, thank goodness. You're the one Oak sent? Then you know about the tears.
> I know what it feels like to get pulled through something you don't understand. Trust me.
> But this... this is different. There's a man out by the cape. He's not hurt. He's... wrong.
> His clothes are burned. He smells like smoke. And he keeps asking where the tower went.
> He set his Pokémon on me when I got close. Old Pokémon. I mean old — the way they look, the way
> they move. Like something out of my grandfather's books.
> Please. Be careful.

**3.3 The monk — by the tear on the cape (open ground FireRed left empty), scripted**
> ???: Stay back! Stay back, I said!
> Where is the tower? Where are the bells? Who are you?!
> (battle — his loss line is short, e.g. "......"; the story is told AFTER the battle, in the overworld)
> (after the battle, back on the map) ???: ......
> Your Pokémon... they are not afraid of fire.
> Forgive me. I am Sage Kiyoshi, of the Brass Tower of Ecruteak.
> One moment the tower was on fire. The roof was coming down. I was burning.
> I heard the three of them crying in the flames, and I could not reach them.
> And the next moment... I was here. The air is cold. The sea is wrong. Nothing is burning.
> What is this place? What year is this?
> ......
> Then everyone I know is gone. And still the tower burns, somewhere behind that light.

**3.4 Closing the tear — scripted**
> (The Rift Scanner starts beeping.)
> KIYOSHI: What is that? What are you doing?
> No. No, no — please. If you close it, I go back. Back into the fire.
> I can feel it pulling at me. I can still feel the heat. Please. Let me stay.
> (PokéNav: VARNELL)
> VARNELL: {PLAYER}, I'm seeing your readings. Listen to me very carefully.
> I know what he's asking. I know how it sounds.
> But he isn't supposed to be here. If he stays, everything he would have done, everything that came after
> him... We cannot change time. Not even for one man. It could be catastrophic.
> Close it. Please.
> ......
> {PLAYER} held up the Rift Scanner.
> KIYOSHI: No... please...
> ...Reading...
> KIYOSHI: It burns! IT BURNS! AHHHHH!.....
> (flash — he's gone — silence)

**3.5 Bill, after**
> BILL: ......
> He knew. The whole time, he knew where he was going back to.
> I've spent my whole life building machines that move things from one place to another.
> I never once thought about what it's like to be the thing that gets moved.
> ...Go on. I need to sit down for a while.

**3.6 Varnell calls again (PokéNav)**
> VARNELL: {PLAYER}. Are you all right?
> I'm sorry you had to be the one to do that. I mean that.
> ......
> But do you understand what we just saw? A living person. Carried a hundred and fifty years, whole.
> Breathing. Speaking. Himself.
> I've read every theory there is, and every one of them said it couldn't be done.
> ...Forgive me. A man suffered tonight, and here I am talking about theories. It's been a long night.
> Misty's Gym is in Cerulean, if you're ready for it. I'll be in touch.
- Owner 2026-11-14 (ch. 3): Kiyoshi's last line is "It burns! IT BURNS! AHHHHH!....." **Rule for all scenes:**
  important story lines are said after a battle, back on the map — never only in the battle's defeat text
  (most players skip that).
- Owner 2026-11-14 (ch. 3): Kiyoshi is **weak on purpose** — canon Sage levels, the fight is about the story.
  Team modelled on Sprout Tower's Elder Li in Gold/Silver (Bellsprout, Bellsprout, Hoothoot, levels 7–10; check
  against the GSC data when building). Wally's Journey scaling only touches the trainers listed in `src/data/wj_trainer_scaling.h`,
  so he stays weak (team checked: Bulbapedia "Li", GSC Bellsprout 7, Bellsprout 7, Hoothoot 10).

---

## Chapter 3b — Vermilion, Blue, Rock Tunnel  · APPROVED (owner 2026-11-14) · IN GAME
Owner 2026-11-14: the S.S. Anne has sailed; Blue's spot in Vermilion NOT decided (3b.1 is a placeholder spot); Rock Tunnel is the only way to Lavender
and should be scary — the Clefairy's cry building up ("Ar...." → "Ari....").

**3b.1 Blue — as you walk into Vermilion from Route 6 (owner 2026-11-14)**
> BLUE: ......Oh. It's you.
> Bill told me what happened up at the cape.   *(owner 2026-11-20; was "You closed the one out by Bill's place. I heard. ...Bill told me what happened.")*
> ......
> Look. You're working with Varnell now, so you should probably know something.
> He had a daughter. She was killed in the Rocket attacks. Years ago, before any of this.
> He doesn't talk about it. Ever. I don't even know her name.
> But after that he threw himself into his work like it was the only thing keeping him standing.
> The tears, the readings, all of it. He's taken it further than anyone thought was possible.
> ......After I lost to Red, I didn't have anything either. He's the one who took me in.
> Gave me work. Gave me a reason to get up in the morning.
> I guess we've been keeping each other going.
> ...So don't let him down. That's all.
> Surge's Gym is in town. He's loud, he's tough, and he hates losing more than anyone I know.
> You'll like him.

**3b.1b Varnell — first meeting, Route 11 gate 2F (an old Oak aide spot) — he explains Project ARIA**
> VARNELL: {PLAYER}! Thank you for coming. I wanted to thank you in person — what you did at Mt. Moon,
> and at Bill's... I'm sorry that was the one you had to close.
> I owe you an explanation. You've been sealing tears with my scanner. Let me tell you what that data is for.
> For years I've been building a machine. The only one of its kind. It reads the tears, maps where space is
> thinnest, and in time, I believe, it will close them for good. All of them, at once.
> I call it ARIA. Project ARIA. Everything my team does, everything you've been doing, feeds into it.
> Every tear you close tells ARIA a little more about where the next one will open.
> It isn't finished. It needs parts — some I can build, some I can't. That's where I could use your help.
> Old Rocket sites. Meteorite fragments. Things that were never meant to be found again.
> I'll tell you more when I know what I need. Surge's Gym is just over there.
> And {PLAYER}... the road east, through Rock Tunnel. My readings from that tunnel are strange.
> Be careful in there.

**3b.2 Rock Tunnel — the cry (random, scripted on certain floor tiles, once each)**
> (B1F, first time) ......
> (A Pokémon's cry echoes through the dark.) ...Ar....
> (deeper, first time) ......
> (Closer now. It sounds like it's crying.) ...Ari....
> (The Rift Scanner gives one weak beep. Then nothing.)

**3b.3 A Hiker near the Lavender exit (talk)**
> HIKER: You heard it too? Don't tell me you didn't. That crying.
> I've been through this tunnel a hundred times. I know every Pokémon that lives in here. That's none of them.
> It almost sounds like... words.
> It's coming from the Lavender side. Same as the tower. ...I'm not going back in there.

---

## Chapter 4 — Lavender: the crying in the tower  · APPROVED (owner 2026-11-14) · IN GAME
From the design doc: Aria died in Pokémon Tower during Rocket's raid, chasing the Rockets who stole her Clefairy
(both died; Mr. Fuji was there). Varnell won't enter the tower and sends the player ("the readings need a
trainer's Pokémon"). His "calibration lens" (does what FireRed's Silph Scope did) reveals the ghost: the
Clefairy, crying "Aria..." *sniffle*. Fuji's clue: a grieving father who visits a grave with no Pokémon name
on it. Poké Flute here. Every clue must only make sense looking back. With the Rockets gone, Mr. Fuji is at
home (the Volunteer House), not held in the tower.

**4.1 Arriving in Lavender — Varnell calls (PokéNav)**
> VARNELL: {PLAYER}, you made it through. Good. I was worried about that tunnel.
> The readings from Pokémon Tower have been climbing all week. Whatever was crying in Rock Tunnel... I think
> it's coming from there.
> I've had a calibration lens delivered to the Volunteer House, by the tower. The man who runs it agreed to
> hold it for you. With it, ARIA can read what my scanner can't — echoes. Things that stayed behind.
> I'd come myself, but... the readings need a trainer's Pokémon to take them. Mine would only get in the way.
> Be gentle in there, {PLAYER}. It's a place for the dead.

**4.2 Lavender locals (talk)**
> WOMAN (Pokémon Center): Everyone in Lavender knows someone who's buried in that tower.
> Some people say they can hear crying up there at night. ...It's been worse lately.
> OLD MAN (by the tower) — **replaced 2026-11-20 by the approved resident draft (IN GAME):**
> I remember when Team Rocket came through the tower. Terrible day.
> There was a little girl looking for her Clefairy. Someone had taken it, so they said.
> They say she stopped all of a sudden, like something caught her attention. Then part of the ceiling came down.
> Nobody ever found out exactly what happened. Most figured Rocket must've been doing something up there.
> They found a man in the rubble too. His body was so badly damaged nobody could recognize him. Some thought he was one of the Rockets.
> Awful thing, what they did to this town.
> LITTLE GIRL: Mommy says not to go in the tower. She says there's a girl in there who's still looking for
> her friend.

**4.3 Mr. Fuji — the Volunteer House**
> MR. FUJI: Ah. You must be the trainer this was left for. Please, come in.
> A courier brought it yesterday, from some research institute. I'm afraid I don't know the people who sent it.
> They were very particular that it reach you, and no one else.
> {PLAYER} received the CALIBRATION LENS!
> MR. FUJI: ......
> I was in the tower, you know. The day Team Rocket came.
> I have spent many years since trying to give the Pokémon in this house what I couldn't give the ones I
> lost that day.
> There is a man who comes to the tower sometimes. Late at night, when no one is there.
> I've only ever seen him from my window, in the dark. Never his face.
> He stands at a grave with no Pokémon's name on it. He never stays long.
> I have never gone up to ask whose it is. Some grief is not meant to be asked about.
> ...Forgive an old man. Go on. Whatever is crying up there has been crying a very long time.

**4.4 Pokémon Tower, top floor — the echo (scripted; the lens reveals it)**
> (A shape at the end of the room. The air is cold.)
> (The Calibration Lens hums.)
> (The shape becomes a Clefairy, small and see-through, curled beside a grave.)
> CLEFAIRY: Aria...?
> ...Aria...
> *sniffle*
> (It looks up at you. For a moment it looks like it's waiting for someone else.)
> *(2026-11-21, owner: no run — "it can just stay in spot then the white flash then it's gone". The old last line
> "Then it fades, little by little, into the cold air." is removed; a white flash ends the scene.)*
> *(2026-11-21, owner continuity: the "waiting for someone else" line is the NARRATOR's observation. Clefairy's own
> last audible words — its cry — are what ch. 13 echoes: after Varnell crosses and the first crack hits, the same cry,
> and Aria answers it.)*
> (The Rift Scanner reads... then goes quiet.)

**4.5 Mr. Fuji, after — the Poké Flute**
> MR. FUJI: The crying stopped. I heard it stop, all the way down here.
> ......
> ...Thank you.   *(2026-11-20: "I think it was waiting for someone who was never going to come." removed — owner:
> keep the meaning of the corner for the finale)*
> Take this. An old flute. Its song wakes even the deepest sleeper.
> I'm too old to go wandering the roads with it. You'll find a use for it, I think.
> {PLAYER} received the POKé FLUTE!

**4.6 Varnell calls (PokéNav)**
> VARNELL: {PLAYER}. The lens sent everything through. ...Everything.
> ......
> I'd like to see the readings with you in person. Come to Celadon — my office is in the city. Blue will be
> there too; he's been tracking the tower for weeks.

(Then the report-back in Celadon — design doc §2, Blue: "Like the project", Varnell: "Perhaps it does know..."
— drafted with chapter 5.)

Owner 2026-11-14 fixes: Fuji doesn't know Varnell (the lens comes by courier from 'some research institute'; he's
only seen the man at the grave from his window in the dark); no 'somebody's daughter' (too revealing).
Notes for the owner: the Calibration Lens would be a new key item that does what the Silph Scope did (ghosts
in the tower can be seen and fought). The Clefairy echo sits on the top floor where FireRed had Mr. Fuji and
the Rockets.

---

## Chapter 5 — Celadon: the office, the report, Erika, Snorlax  · APPROVED (owner 2026-11-14)
Design doc: first visit to Varnell's public office in Celadon (only reachable through Lavender); the report-back
with Blue ("Like the project"); Erika; both Snorlax woken with the Poké Flute; Varnell's staff start acting cagey.

*(2026-11-21: 5.1–5.3 IN GAME — `data/scripts/aria_ch5.inc`, new map `CeladonCity_VarnellOffice`. Owner approved the
building and 13x11 layout; sign on the fence beside the path reads "Varnell Research Office".)*

**5.0 Extras (2026-11-21)**
> SIGN (Celadon, beside the office path): Varnell Research Office   *(owner wording)*
> THE DRAWING (office wall; optional, read from the tile under it): A child's drawing. A girl holding a Clefairy. /
> In the corner, in crayon: "aria".   *(APPROVED 2026-11-21 — owner: "Keep the drawing in Varnell's office with the
> proposed text.")*
> VARNELL (talked to after the scene): Erika's Gym is just down the street.   *(reuses his approved 5.2 line)*

**5.1 Varnell's office (Celadon) — first visit**
> RECEPTIONIST: Welcome to the Varnell Research Office. ...Oh! You're the trainer from Hoenn. The Director's
> expecting you. Go on through.
> VARNELL: {PLAYER}! Welcome, welcome. This is the public side of my work — where the visitors come, where the
> grant committees sit and nod.
> The real machine is somewhere quieter. Somewhere it can't hurt anyone if something goes wrong.
> You'll see it one day. When it's finished.
> BLUE: ...Hey.
> VARNELL: You know Blue, of course. He's been helping me here since — well. For a long time now.

**5.2 The report-back (design doc §2, owner-approved direction)**
> VARNELL: So. The tower. Tell me everything.
> (......)
> BLUE: It was weird. It kept saying "Aria." Like the project.
> Maybe the tears pulled it in like the other Pokémon that shouldn't be here... and it's reacting to the
> machine somehow?
> VARNELL: ......
> VARNELL: ...Perhaps it does know. The tower's readings were the highest we've ever recorded.
> If that echo was pulled through a tear, it may have sensed ARIA working — the one thing in Kanto that could
> put it back where it belongs. Maybe that's what it was asking us to do.
> VARNELL: Good work, both of you.
> BLUE: I'm going to check the readings out on Route 16. ...Later.
> (Blue leaves.)
> VARNELL: ......
> He won't tell you, so I will. When he lost to Red, he lost everything he thought he was.
> I gave him a desk and something to do with his hands. That's all. He did the rest.
> He's... he's the closest thing to a son I have left.
> ...Don't tell him I said that. He'd never let me hear the end of it.
> Erika's Gym is just down the street.

**5.3 Office staff (talk) — "cagey" (clues that only make sense later)**
> SCIENTIST: The Director won't let anyone else touch ARIA's settings. Not even me, and I built half the
> calibration rig.
> SCIENTIST: Shipments go out every week. Where to? ...You'd have to ask the Director.
> SCIENTIST: Sorry, that door's staff only. — No, I don't have the key either.

**5.4 Blue at the Snorlax (Route 16, west of Celadon), scripted as you walk up**  · IN GAME 2026-11-21 (`aria_ch5.inc`, VAR_ARIA_STORY 20 -> 21)
(Owner 2026-11-14: Blue meets you at the Snorlax.)
> BLUE: Oh, great. Not again.
> Yeah, this happens all the time in Kanto. Unfortunately the local Snorlax love these spots for a nap —
> right in the sun, right in the middle of the road.
> Last time one of them parked here for a month. They had to reroute the whole Cycling Road.
> ......You've got a Poké Flute? Where'd you get that?
> ...Fuji. Of course. That old man gives everything away.
> Well, go on. Play it. Just stand back when it wakes up. They're always cranky.
> (Snorlax wakes — battle, as in FireRed.)


## Hoenn League before Kanto is beaten (L1)  · DRAFT — waiting for owner approval

Owner (2026-11-14): title defenses stay locked until Kanto's story is beaten. Until then, a Champion who walks
the League again "can just walk in and talk to the Elite Four members and they don't challenge you, but they
talk to you like the champion you are". No battles; each door opens after the talk. In the Champion's Room
Wally is there (no challenger). After talking to him, the player is sent back to the League lobby like after a
title defense. (Once Kanto is beaten, the normal title-defense ladder starts.)

**Sidney**
> Hey, Champion! Relax, I'm not battling you today.
> League rules: no title matches while the Champion's off on outside business.
> Kanto, right? Word gets around up here.
> Go on through. And when you get back, I want a rematch that actually counts.

**Phoebe**
> Oh! The Champion, come to visit us!
> Grandma says the air on Mt. Pyre has felt thin lately. Like something far away is tugging at it.
> The spirits are restless too. I don't know what it means.
> Wherever you're headed, take care, okay?

**Glacia**
> Champion. There will be no battle today.
> The League has frozen every title match until your business abroad is settled.
> But remember: a Champion who stops training melts.
> Don't melt.

**Drake**
> Ha! Look at you, walking through here like you own the place. I suppose you do.
> A captain doesn't leave port without a reason.
> Whatever's calling you away, sail straight into it.
> Then come back and give us a real fight.

**Wally** (Champion's Room)
> {PLAYER}! I figured you'd come by.
> Nobody's allowed to challenge for the title while you're away, so it's just me up here, keeping your seat
> warm.
> Go do what you have to do. When you get back, I'll be first in line.

## Road blocks — Underground Path east–west (APPROVED 2026-11-29: owner "yes"; in game, S-BLOCK)
*(Owner chose option 2: League rangers, readings tied to the Lavender ghost. A ranger at each entrance, Routes 7
and 8. Closed until VAR_ARIA_STORY ≥ 19.)*

> RANGER: Sorry, the Underground Path is closed.
> RANGER: Our instruments have been going wild down there ever since the trouble at the Pokémon Tower started.
> Until it settles, nobody goes through.

*(In game: the ranger stands on the stairs at (7,4). From VAR 19 he stands aside at (8,6), at both entrances, and
says the line below. Ranger sprite: FireRed's policeman, the only uniform there is.)*

> RANGER: Readings dropped right off. Whatever was going on in that tower, it's quiet now. The path's open.

## Road blocks — the others (DRAFT 2026-11-29, for owner approval; in game as written, easy to change)
*(Text lives in `data/scripts/aria_blocks.inc`. FireRed people in gates have no name box.)*

**Saffron gates** (Routes 5, 6, 7, 8 — the guard stops you, and says the same if you talk to him; until ch. 6):
> GUARD: Sorry, Saffron's closed. The League put a cordon around the whole city.
> GUARD: Strange readings in the middle of town. Nobody without clearance goes in until they know what it is.

**Cycling Road** (Route 16 and Route 18 gates, bike or not; until ch. 7):
> GUARD: Excuse me! Wait up, please! *(FireRed's own line, kept)*
> GUARD: Sorry, Cycling Road's closed.
> GUARD: Part of the road came down in the tremors. The repair crews are still out there.

**Sea routes** (surfing south from Fuchsia on Route 19, or from Pallet on Route 21; until ch. 8):
> A Coast Guard boat pulls up beside you.
> COAST GUARD: Turn back, please! The sea routes are closed.
> COAST GUARD: The currents out here have been running the wrong way. Nobody goes out until we know why.

**Cinnabar** (the last stretch of Route 20 and Route 21 before the island; until after Seafoam):
> A Coast Guard boat pulls up beside you.
> COAST GUARD: …You can't go any closer! Cinnabar Island is under an eruption warning. Everyone's been evacuated.

