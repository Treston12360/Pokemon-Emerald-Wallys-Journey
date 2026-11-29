#!/usr/bin/env python3
"""Project Tandem T5 test scripts (WJPC_SCRIPT) for two games, A (asks) and B (answers).

python3 make_scripts.py FASTBOOT.txt OUTDIR   ->  trade_A/B.txt, edge_A/B.txt, battle_A/B.txt, teamup_A/B.txt
FASTBOOT.txt: the button presses from the title screen into the saved game (Continue).
A stands at Littleroot 10,9 facing B at 11,9 (a spot the town's walkers don't reach). "waitfor" keeps the two
games in step (sdl2.c test aid): locked = a question came up, free = back in the overworld, link = the trade
screen's link has the friend, nolink = it hasn't.
"""
import sys

fb = open(sys.argv[1]).read().strip().split('\n')
out = sys.argv[2]

def write(name, lines):
    open(f'{out}/{name}.txt', 'w').write('\n'.join(fb + lines) + '\n')

# a full trade (A gives its 1st Pokemon, B its 2nd), the trade screen again, both cancel, both walk
write('trade_A', ["wait 60", "warp 0 9 10 9", "waitfor free 20000", "wait 900", "winshot f/a00_friend.png",
    "press RIGHT 3", "wait 30", "press A 3", "wait 150", "winshot f/a01_menu.png",
    "press A 3", "wait 90", "winshot f/a02_asking.png",
    "waitfor link 20000", "wait 30", "winshot f/a03_standby.png", "wait 240", "winshot f/a04_trade_screen.png",
    "press A 3", "wait 60", "winshot f/a05_mon_menu.png", "press DOWN 3", "wait 20", "press A 3", "wait 120",
    "winshot f/a06_offered.png", "wait 360", "winshot f/a07_is_this_ok.png", "press A 3", "wait 60",
    "winshot f/a08_confirmed.png", "wait 300", "winshot f/a09_anim1.png", "wait 500", "winshot f/a10_anim2.png",
    "wait 600", "winshot f/a11_anim3.png", "wait 600", "winshot f/a12_anim4.png", "wait 900", "winshot f/a13_after.png",
    "wait 600", "winshot f/a14_menu_again.png",
    "press LEFT 3", "wait 20", "press UP 3", "wait 30", "winshot f/a15_on_cancel.png", "press A 3", "wait 40",
    "winshot f/a16_cancel_q.png", "press A 3", "wait 120", "winshot f/a17_waiting.png", "waitfor free 20000", "wait 60",
    "winshot f/a18_field.png", "press LEFT 20", "wait 60", "winshot f/a19_walked.png", "wait 60", "quit"])
write('trade_B', ["wait 60", "warp 0 9 11 9", "waitfor free 20000", "winshot f/b00.png",
    "waitfor locked 30000", "wait 150", "winshot f/b01_question.png", "press A 3", "wait 60", "winshot f/b02_answered.png",
    "waitfor link 20000", "wait 270", "winshot f/b03_trade_screen.png",
    "press RIGHT 3", "wait 20", "press A 3", "wait 60", "winshot f/b04_mon_menu.png", "press DOWN 3", "wait 20",
    "press A 3", "wait 120", "winshot f/b05_offered.png", "wait 360", "winshot f/b06_is_this_ok.png", "press A 3",
    "wait 60", "winshot f/b07_confirmed.png", "wait 300", "winshot f/b08_anim1.png", "wait 500", "winshot f/b09_anim2.png",
    "wait 600", "winshot f/b10_anim3.png", "wait 600", "winshot f/b11_anim4.png", "wait 900", "winshot f/b12_after.png",
    "wait 600", "winshot f/b13_menu_again.png", "wait 300",
    "press LEFT 3", "wait 20", "press UP 3", "wait 30", "press A 3", "wait 40", "press A 3", "wait 120",
    "winshot f/b14_cancelled.png", "waitfor free 20000", "wait 60", "winshot f/b15_field.png", "press DOWN 20", "wait 60",
    "winshot f/b16_walked.png", "wait 400000", "quit"])

# B says No; A asks again and stops waiting (B answers after: "stopped waiting"); A asks a third time, B says yes and
# quits in the trade screen: A's "connection was lost" screen
write('edge_A', ["wait 60", "warp 0 9 10 9", "waitfor free 20000", "wait 900",
    "press RIGHT 3", "wait 30", "press A 3", "wait 150", "press A 3", "wait 90", "winshot f/e01_asking.png",
    "wait 400", "winshot f/e02_said_no.png", "press A 3", "wait 60", "waitfor free 3000", "wait 200",
    "press A 3", "wait 150", "press A 3", "wait 120", "winshot f/e03_asking2.png", "press B 3", "wait 60",
    "winshot f/e04_stopped_waiting.png", "waitfor free 3000", "wait 600",
    "press A 3", "wait 150", "press A 3", "waitfor link 20000", "wait 240", "winshot f/e05_trade_screen.png",
    "wait 900", "winshot f/e06_friend_left.png", "wait 300", "winshot f/e07_error.png", "press A 3",
    "waitfor free 6000", "wait 120", "winshot f/e08_back.png", "press LEFT 20", "wait 60", "winshot f/e09_walked.png",
    "press START 3", "wait 90", "winshot f/e10_menu.png", "press B 3", "wait 60", "quit"])
write('edge_B', ["wait 60", "warp 0 9 11 9", "waitfor free 20000",
    "waitfor locked 30000", "wait 150", "winshot f/f01_question.png", "press DOWN 3", "wait 20", "press A 3", "wait 60",
    "winshot f/f02_said_no.png", "waitfor free 3000", "waitfor locked 30000", "wait 150", "winshot f/f03_question2.png",
    "wait 250", "press A 3", "wait 90", "winshot f/f04_gave_up.png", "press A 3", "wait 60", "waitfor free 3000",
    "waitfor locked 30000", "wait 150", "press A 3", "waitfor link 20000", "wait 300", "winshot f/f05_trade_screen.png",
    "wait 120", "quit"])

# T6a: a Single Battle - A's first Pokemon set to 50 HP before; turn 1 A uses its 2nd move, B its 1st; A then runs
# (gives up); after it, "state hp" in state.log must read as before (50, and the friend's as it was). Fixed waits:
# run with run_t6.sh (WJPC_TEST_WINDOW_NOBATTLE, so battle frames aren't drawn - seconds each on the test machine)
write('battle_A', ["wait 60", "warp 0 9 10 9", "waitfor free 20000", "state hp 0 50", "state hp 0", "state hp 1", "wait 900",
    "press RIGHT 3", "wait 30", "press A 3", "wait 150", "press DOWN 3", "wait 20", "press DOWN 3", "wait 20",
    "press A 3", "wait 90", "press A 3", "wait 90",
    "waitfor link 20000", "waitfor action 20000", "wait 120", "press A 3", "wait 120", "press RIGHT 3", "wait 60",
    "press A 3", "wait 1500"]
    + ["press RIGHT 3", "wait 30", "press DOWN 3", "wait 30", "press A 3", "wait 600"] * 3
    + ["waitfor free 20000", "wait 120", "state hp 0", "state hp 1", "winshot f/c12_field.png", "wait 60", "quit"])
write('battle_B', ["wait 60", "warp 0 9 11 9", "waitfor free 20000", "state hp 0",
    "waitfor locked 30000", "wait 150", "press A 3", "wait 60",
    "waitfor link 20000", "waitfor action 20000", "wait 120", "press A 3", "wait 120", "press A 3",
    "wait 1500", "press A 3", "wait 120", "press A 3",
    "waitfor free 20000", "wait 120", "state hp 0", "winshot f/d12_field.png", "wait 400000", "quit"])

# T6b: Team Up - on Route 102, A at 25,14 above Bug Catcher Rick (25,15; his "beaten" flag cleared), B at 24,14. A faces B,
# Team Up > B yes (partners); A talks to Rick, B gets "join the battle?" > yes: the team-up battle; A sets both foes to
# 1 HP, both leads use Swift (both foes, never misses: the targets shown, A) - won in one turn; then each game's Exp. lines (A presses
# through them). state.log: levels and Exp. before and after, Rick's flag (1 on A only). Run with run_t6.sh.
tu_after = sum([["press A 3", "wait 100", "winshot f/%s%02d.png" % ("{}", k)] for k in range(16)], [])
tu_after_b = [x.replace("press A", "press B") for x in tu_after]   # (B: B Button - "no" to the four-move question)
write('teamup_A', ["wait 60", "warp 0 17 25 14", "waitfor free 20000", "state trainer 615 0", "state setmove 0 129",
    "partylevel 0 52",
    "state level 0", "state exp 0", "state level 1", "state exp 1", "wait 900", "winshot f/t00_together.png",
    "press LEFT 3", "wait 30", "press A 3", "wait 150", "winshot f/t01_menu.png",
    "press DOWN 3", "wait 20", "press DOWN 3", "wait 20", "press DOWN 3", "wait 20", "winshot f/t02_on_teamup.png",
    "press A 3", "wait 90", "winshot f/t03_asking.png", "wait 1200", "winshot f/t04_partners.png",
    "press A 3", "wait 90", "press A 3", "wait 90", "waitfor free 3000", "wait 60",
    "press DOWN 3", "wait 30", "press A 3", "wait 240", "winshot f/t05_rick_intro.png", "press A 3", "wait 120",
    "press A 3", "wait 90",
    "winshot f/t06_calling.png", "waitfor link 30000", "waitfor action 30000", "battlerhp 1 1", "battlerhp 3 1",
    "wait 60", "winshot f/t07_battle.png", "press A 3", "wait 120", "press A 3", "wait 120", "winshot f/t07b_targets.png",
    "press A 3"] + sum([["wait 60", "winshot f/t2%02d.png" % k] for k in range(30)], []) + [
    "waitfor nolink 60000", "wait 600", "winshot f/t08_back.png"]
    + [x.format("t1") for x in tu_after]
    + ["state level 0", "state exp 0", "state level 1", "state exp 1", "state trainer 615", "wait 60", "quit"])
write('teamup_B', ["wait 60", "warp 0 17 24 14", "waitfor free 20000", "state setmove 0 129", "partylevel 0 52",
    "state trainer 615 0",
    "state level 0", "state exp 0", "state trainer 615",
    "waitfor locked 30000", "wait 150", "winshot f/u01_teamup_q.png", "press A 3", "wait 90", "press A 3", "wait 90",
    "winshot f/u02_teamup_yesno.png", "press A 3", "wait 240", "winshot f/u03_partners.png", "press A 3", "wait 90",
    "press A 3", "wait 90", "waitfor free 3000",
    "waitfor locked 30000", "wait 150", "winshot f/u04_join_q.png", "press A 3", "wait 90", "winshot f/u05_join_yesno.png",
    "press A 3", "waitfor link 30000", "waitfor action 30000", "wait 30", "winshot f/u06_battle.png",
    "press A 3", "wait 120", "press A 3", "wait 120", "press A 3"] + sum([["wait 60", "winshot f/u2%02d.png" % k] for k in range(30)], []) + [
    "waitfor nolink 60000", "wait 600", "winshot f/u07_back.png"]
    + [x.format("u1") for x in tu_after_b]
    + ["state level 0", "state exp 0", "state trainer 615", "wait 400000", "quit"])

# T6b, a loss: as teamup_A/B, but everyone's Pokemon but the lead have 0 HP and both leads use Memento (the user faints)
# - the trainer wins; both pay as for a normal loss ("You gave ... to the winner") and black out.
# state.log: money before and after (both less), Rick's flag (0 on both).
tl_turns = ["press A 3", "wait 120", "press A 3", "wait 120", "press A 3", "wait 400"] * 6
tl_start_a = ["wait 60", "warp 0 17 25 14", "waitfor free 20000", "state trainer 615 0", "state setmove 0 262"] + \
    ["state hp %d 0" % i for i in range(1, 6)] + ["state money 0", "wait 900",
    "press LEFT 3", "wait 30", "press A 3", "wait 150", "press DOWN 3", "wait 20", "press DOWN 3", "wait 20", "press DOWN 3",
    "wait 20", "press A 3", "wait 1290", "press A 3", "wait 90", "press A 3", "wait 90", "waitfor free 3000", "wait 60",
    "press DOWN 3", "wait 30", "press A 3", "wait 240", "press A 3", "wait 120", "press A 3", "wait 90",
    "waitfor link 30000", "waitfor action 30000", "wait 60"]
write('teamlose_A', tl_start_a + tl_turns + sum([["wait 60", "winshot f/l2%02d.png" % k] for k in range(12)], []) + [
    "waitfor nolink 60000", "wait 900", "winshot f/l08_back.png"]
    + [x.format("l1") for x in tu_after]
    + ["state money 0", "state trainer 615", "state hp 0", "wait 60", "quit"])
write('teamlose_B', ["wait 60", "warp 0 17 24 14", "waitfor free 20000", "state setmove 0 262", "state trainer 615 0"]
    + ["state hp %d 0" % i for i in range(1, 6)] + ["state money 0",
    "waitfor locked 30000", "wait 150", "press A 3", "wait 90", "press A 3", "wait 90", "press A 3", "wait 240",
    "press A 3", "wait 90", "press A 3", "wait 90", "waitfor free 3000",
    "waitfor locked 30000", "wait 150", "press A 3", "wait 90", "press A 3", "waitfor link 30000", "waitfor action 30000",
    "wait 30"] + tl_turns + sum([["wait 60", "winshot f/m2%02d.png" % k] for k in range(12)], []) + [
    "waitfor nolink 60000", "wait 900", "winshot f/m08_back.png"]
    + [x.format("m1") for x in tu_after]
    + ["state money 0", "state trainer 615", "state hp 0", "wait 400000", "quit"])

# T6b, a rematch (Brennan 2026-11-28 02:40: team-up rematches): Youngster Calvin (Route 102, 33,14, rematch made ready
# with "state rematch"); A at 33,15 below him, B at 32,15. As teamup_A/B otherwise (Swift, both foes at 1 HP).
# state.log: Calvin's rematch flag (A: back to 0 after a won rematch; B: untouched), Exp.
tr_a = ["wait 60", "warp 0 17 33 15", "waitfor free 20000", "state trainer 318 1", "state rematch 318 1",
    "state setmove 0 129", "state exp 0", "wait 900",
    "press LEFT 3", "wait 30", "press A 3", "wait 150", "press DOWN 3", "wait 20", "press DOWN 3", "wait 20", "press DOWN 3",
    "wait 20", "press A 3", "wait 1290", "press A 3", "wait 90", "press A 3", "wait 90", "waitfor free 3000", "wait 60",
    "press UP 3", "wait 30", "press A 3", "wait 240", "winshot f/r05_calvin.png", "press A 3", "wait 120", "press A 3",
    "wait 120", "winshot f/r06_calling.png", "press A 3", "wait 120",
    "waitfor link 30000", "waitfor action 30000", "battlerhp 1 1", "battlerhp 3 1", "wait 60", "winshot f/r07_battle.png",
    "press A 3", "wait 120", "press A 3", "wait 120", "press A 3", "wait 120", "press A 3", "wait 120", "press A 3"] + \
    sum([["wait 60", "winshot f/r2%02d.png" % k] for k in range(30)], []) + [
    "waitfor nolink 60000", "wait 600", "winshot f/r08_back.png"]
write('teamrematch_A', tr_a + [x.format("r1") for x in tu_after]
    + ["state rematch 318", "state exp 0", "state trainer 318", "wait 60", "quit"])
write('teamrematch_B', ["wait 60", "warp 0 17 32 15", "waitfor free 20000", "state setmove 0 129", "state exp 0",
    "state rematch 318",
    "waitfor locked 30000", "wait 150", "press A 3", "wait 90", "press A 3", "wait 90", "press A 3", "wait 240",
    "press A 3", "wait 90", "press A 3", "wait 90", "waitfor free 3000",
    "waitfor locked 30000", "wait 150", "winshot f/s04_join_q.png", "press A 3", "wait 90", "press A 3",
    "waitfor link 30000", "waitfor action 30000", "wait 30", "press A 3", "wait 120", "press A 3", "wait 120", "press A 3",
    "wait 120", "press A 3", "wait 120", "press A 3"]
    + sum([["wait 60", "winshot f/s2%02d.png" % k] for k in range(30)], []) + [
    "waitfor nolink 60000", "wait 600", "winshot f/s07_back.png"]
    + [x.format("s1") for x in tu_after]
    + ["state rematch 318", "state exp 0", "wait 400000", "quit"])

# T6b, the connection breaks: as teamup_A/B up to the first turn; then B's game quits. A: "The connection to your friend
# was lost." > A > back where it stood, free to walk; Rick not beaten (state.log 0), the lead's HP as the battle left it.
tb_start_a = ["wait 60", "warp 0 17 25 14", "waitfor free 20000", "state trainer 615 0", "state hp 0", "wait 900",
    "press LEFT 3", "wait 30", "press A 3", "wait 150", "press DOWN 3", "wait 20", "press DOWN 3", "wait 20", "press DOWN 3",
    "wait 20", "press A 3", "wait 1290", "press A 3", "wait 90", "press A 3", "wait 90", "waitfor free 3000", "wait 60",
    "press DOWN 3", "wait 30", "press A 3", "wait 240", "press A 3", "wait 120", "press A 3", "wait 90",
    "waitfor link 30000", "waitfor action 30000", "wait 60", "winshot f/b07_battle.png"]
write('teambreak_A', tb_start_a + ["waitfor nolink 30000", "wait 300", "winshot f/b08_lost.png", "wait 600",
    "winshot f/b09_error.png", "press A 3", "waitfor free 6000", "wait 120", "winshot f/b10_back.png",
    "press LEFT 20", "wait 60", "winshot f/b11_walked.png", "press RIGHT 20", "wait 60", "winshot f/b12_walked_right.png", "press UP 20", "wait 60", "winshot f/b13_walked_up.png", "state trainer 615", "state hp 0", "wait 60", "quit"])
write('teambreak_B', ["wait 60", "warp 0 17 24 14", "waitfor free 20000",
    "waitfor locked 30000", "wait 150", "press A 3", "wait 90", "press A 3", "wait 90", "press A 3", "wait 240",
    "press A 3", "wait 90", "press A 3", "wait 90", "waitfor free 3000",
    "waitfor locked 30000", "wait 150", "press A 3", "wait 90", "press A 3", "waitfor link 30000", "waitfor action 30000",
    "wait 120", "quit"])

# T6b, an evolution after a team-up: as teamup_A/B, but A's lead is its 3rd Pokemon (Morgrem, evolves at 42) set one
# Exp. point short of Lv. 42 - after the battle: grew to Lv. 42, then the evolution scene (A only: B would stop it).
te_a = [x for x in open(out + '/teamup_A.txt').read().strip().split('\n')][len(fb):]
te_a = [("partyswap 0 2\npartylevel 0 41\nstate setmove 0 129" if x == "state setmove 0 129" else x) for x in te_a
        if x != "partylevel 0 52"]
te_a = "\n".join(te_a).replace("f/t", "f/e").split("\n")
te_a = [x for x in te_a if not x.startswith("quit")] + sum([["press A 3", "wait 150", "winshot f/e3%02d.png" % k] for k in range(16)], []) + [
    "state party 0", "state level 0", "wait 60", "quit"]
write('teamevo_A', te_a)
write('teamevo_B', open(out + '/teamup_B.txt').read().strip().split('\n')[len(fb):])

# Brennan 2026-11-28 20:07 "crashed during tandem battles with trainer whenever choosing moves to use and move between
# the pokemon to target": as teamup_A/B (Rick keeps his HP), but B's lead knows Tackle (one target) and B moves the
# target cursor RIGHT/LEFT/UP/DOWN before choosing; B wears another outfit (Ethan) - A's picture of its partner must
# show it (the friend's outfit in battles). Then a second turn the same way. Run with run_t6.sh / run_t6_linux.sh.
tg_tgt = sum([["press %s 3" % k, "wait 40", "winshot f/{}%02d.png" % n] for n, k in
              enumerate(["RIGHT", "RIGHT", "LEFT", "LEFT", "UP", "DOWN", "RIGHT", "LEFT"])], [])
write('tg_A', ["wait 60", "warp 0 17 25 14", "waitfor free 20000", "state trainer 615 0", "state setmove 0 129",
    "wait 900", "press LEFT 3", "wait 30", "press A 3", "wait 150",
    "press DOWN 3", "wait 20", "press DOWN 3", "wait 20", "press DOWN 3", "wait 20",
    "press A 3", "wait 1290", "press A 3", "wait 90", "press A 3", "wait 90", "waitfor free 3000", "wait 60",
    "press DOWN 3", "wait 30", "press A 3", "wait 240", "press A 3", "wait 120", "press A 3", "wait 90",
    "waitfor link 30000"] + sum([["wait 25", "winshot f/gi%02d.png" % k] for k in range(24)], []) + [
    "waitfor action 30000", "wait 60", "winshot f/g00_battle.png",
    "press A 3", "wait 120", "press A 3", "wait 120", "press A 3", "wait 60", "winshot f/g01_chosen.png"]
    + sum([["wait 60", "winshot f/g1%02d.png" % k] for k in range(40)], [])
    + ["press A 3", "wait 120", "press A 3", "wait 120", "press A 3"]
    + sum([["wait 60", "winshot f/g2%02d.png" % k] for k in range(40)], []) + ["quit"])
write('tg_B', ["wait 60", "warp 0 17 24 14", "waitfor free 20000", "state setmove 0 33", "state outfit 0 5",
    "state trainer 615 0",
    "waitfor locked 30000", "wait 150", "press A 3", "wait 90", "press A 3", "wait 90", "press A 3", "wait 240",
    "press A 3", "wait 90", "press A 3", "wait 90", "waitfor free 3000",
    "waitfor locked 30000", "wait 150", "press A 3", "wait 90", "press A 3",
    "waitfor link 30000", "waitfor action 30000", "wait 30", "winshot f/h00_battle.png",
    "press A 3", "wait 120", "winshot f/h01_moves.png", "press A 3", "wait 60", "winshot f/h02_targets.png"]
    + [x.format("h1") for x in tg_tgt] + ["press A 3"]
    + sum([["wait 60", "winshot f/h3%02d.png" % k] for k in range(40)], [])
    + ["press A 3", "wait 120", "press A 3", "wait 60"] + [x.format("h4") for x in tg_tgt] + ["press A 3"]
    + sum([["wait 60", "winshot f/h5%02d.png" % k] for k in range(40)], []) + ["wait 400000", "quit"])

# Brennan 2026-11-28 20:07/20:08: a friend at a faster game speed jumped about on my screen - "yes do it that way" (they
# walk faster to catch up). A stands in Littleroot (10,9) at the normal 60 frames a second and takes a picture every 4
# frames; B (9,9, beside A) walks left and right 3 tiles at a time - run B with no WJPC_TEST_PACE (as fast as the PC goes, like
# fast forward): run_t6_linux.sh with NOPACE_B=1.
write('walk_A', ["wait 60", "warp 0 9 10 9", "waitfor free 20000", "wait 400"]
    + sum([["wait 4", "winshot f/w%03d.png" % k] for k in range(150)], []) + ["quit"])
write('walk_B', ["wait 60", "warp 0 9 9 9", "waitfor free 20000", "wait 200"]
    + ["press LEFT 48", "press RIGHT 48"] * 200 + ["quit"])

# Team-up latency (Brennan 2026-11-28 20:07/22:53): lat_A/B - as tg_A/B up to the battle, then each turn FIGHT,
# "waitfor moves" (how long until the move list), a move (A: Swift and its shown targets; B: Tackle and a target);
# the "waitfor ... met at frame" lines in out.log give FIGHT->moves and turn lengths. vid_B: B takes a picture every
# 2 frames from pressing FIGHT. Run with run_t6_linux.sh LAG=40 (80 ms there and back), and EXTRA=WJPC_TANDEM_SLOW_BLOCKS=1
# for the old 14-bytes-a-frame blocks.
tga = open(out + '/tg_A.txt').read().strip().split('\n')
tgb = open(out + '/tg_B.txt').read().strip().split('\n')
la = tga[:tga.index('waitfor link 30000') + 1][len(fb):] + ["state setmove 0 129"]
for t in range(3):
    la += ["waitfor action 30000", "press A 3", "waitfor moves 600", "press A 3", "wait 20", "press A 3", "wait 30"]
write('lat_A', la + ["wait 600", "quit"])
lb = tgb[:tgb.index('waitfor link 30000') + 1][len(fb):]
vb = lb + ["waitfor action 30000", "wait 30", "winshot f/v000.png", "press A 1"] + sum([["wait 2", "winshot f/v%03d.png" % k] for k in range(1, 60)], []) + ["wait 600", "quit"]
for t in range(3):
    lb += ["waitfor action 30000", "press A 3", "waitfor moves 600", "press A 3", "wait 20", "press A 3", "wait 30"]
write('lat_B', lb + ["wait 600", "quit"])
write('vid_B', vb)
