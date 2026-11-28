#!/usr/bin/env python3
"""Scripts for run_online.sh: A makes an account and hosts (the server gives the code AAAAA in tests), B makes an
account (name: the player's name + A) and joins with the code; both walk a little and see each other; the host's
clock; A ends the game, B is told.  Usage: make_online_scripts.py FASTBOOT OUTDIR"""
import sys
fb = open(sys.argv[1]).read().rstrip('\n') + '\n'
out = sys.argv[2]

def menu_to_online():
    return 'press S 3\nwait 60\n' + 'press D 3\nwait 12\n' * 7 + 'wait 30\n'

def account(tag, extra_letter):
    s = menu_to_online()
    s += 'winshot f/%s01_online_icon.png\npress A 3\nwait 240\n' % tag
    s += 'winshot f/%s02_need_account.png\n' % tag
    s += 'press A 3\nwait 90\nwinshot f/%s03_how.png\npress A 3\nwait 60\npress A 3\nwait 150\n' % tag
    s += 'winshot f/%s04_name.png\n' % tag
    if extra_letter:
        s += 'press A 3\nwait 30\n'
    s += 'press S 3\nwait 30\npress A 3\nwait 150\n'
    s += 'winshot f/%s05_password.png\npress A 3\nwait 30\npress A 3\nwait 30\npress A 3\nwait 30\n' % tag
    s += 'winshot f/%s06_password_typed.png\npress S 3\nwait 30\npress A 3\nwait 240\n' % tag
    s += 'winshot f/%s07_account_ready.png\npress A 3\nwait 90\n' % tag
    s += 'winshot f/%s08_host_or_join.png\n' % tag
    return s

A = fb + 'waitfor free 20000\nwait 60\n' + account('a', False)
A += 'press A 3\nwait 240\nwinshot f/a09_code.png\npress A 3\nwait 60\npress A 3\nwait 60\n'
A += 'wait 1500\nwinshot f/a10_together.png\nstate clock 0\n'
A += 'wait 300\n' + menu_to_online() + 'press A 3\nwait 120\nwinshot f/a11_hosting_menu.png\npress A 3\nwait 200\n'
A += 'winshot f/a12_ended.png\npress A 3\nwait 300\nquit\n'
B = fb + 'waitfor free 20000\nwait 900\n' + account('b', True)
B += 'press D 3\nwait 20\npress A 3\nwait 300\nwinshot f/b09_code_screen.png\n'
# (6 presses for 5 letters: the 2nd goes to the keyboard turning to small letters)
B += 'press A 3\nwait 30\n' * 6 + 'winshot f/b10_code_typed.png\npress S 3\nwait 30\npress A 3\nwait 240\n'
B += 'winshot f/b11_joined.png\npress A 3\nwait 120\nwinshot f/b12_together.png\nstate clock 0\n'
B += 'wait 900\nwinshot f/b13_game_ended.png\npress A 3\nwait 120\nwinshot f/b14_after.png\nquit\n'
open(out + '/sA.txt', 'w').write(A)
open(out + '/sB.txt', 'w').write(B)
