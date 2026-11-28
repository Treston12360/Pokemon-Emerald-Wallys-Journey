#!/usr/bin/env python3
"""Project Tandem, online from the menus (protocol 9): accounts (name + password), games with codes, the host's clock.
Talks to a running server program as three players and checks the answers. Prints PASS/FAIL per check.
Usage: test_online.py HOST:PORT BUILD     (BUILD: the game build the server runs, as in its window/log)
The password hash is made like the game makes it (src/platform/tandem_net.c PasswordHash)."""
import hashlib, socket, struct, sys, time

ADDR, BUILD = sys.argv[1], sys.argv[2]
HOST, PORT = ADDR.split(':')[0], int(ADDR.split(':')[1])
PROTOCOL = 9
M = dict(HELLO=1, WELCOME=2, REFUSE=3, PEER=4, TEXT=5, PING=6, PONG=7, BYE=8, STATE=9, CARD=10, P2P=11,
         SAVE_STATE=12, ACCOUNT=18, ACCOUNT_REPLY=19, ROOM=20, ROOM_REPLY=21, CLOCK=22)
fails = 0


def check(what, ok):
    global fails
    print(('PASS ' if ok else 'FAIL ') + what)
    fails += 0 if ok else 1


def txt(b):
    return b.split(b'\0')[0].decode(errors='replace')


class P:
    def __init__(self, name, key=''):
        self.s = socket.create_connection((HOST, PORT))
        self.s.settimeout(0.2)
        self.buf = b''
        self.got = []
        self.send(M['HELLO'], struct.pack('<H', PROTOCOL) + BUILD.encode().ljust(40, b'\0') + name.encode().ljust(16, b'\0')
                  + b'\0' * 16 + key.encode().ljust(40, b'\0'))
        self.slot = self.wait('WELCOME')[0]

    def send(self, t, p):
        self.s.sendall(struct.pack('<HB', len(p) + 1, t) + p)

    def pump(self, secs=0.3):
        end = time.time() + secs
        while time.time() < end:
            try:
                d = self.s.recv(65536)
                if not d:
                    break
                self.buf += d
            except socket.timeout:
                pass
            while len(self.buf) >= 2:
                n = struct.unpack('<H', self.buf[:2])[0]
                if len(self.buf) < 2 + n:
                    break
                t, p = self.buf[2], self.buf[3:2 + n]
                self.buf = self.buf[2 + n:]
                if t == M['PING']:
                    self.send(M['PONG'], p)
                else:
                    self.got.append((t, p))

    def wait(self, kind, secs=3):
        end = time.time() + secs
        while time.time() < end:
            for i, (t, p) in enumerate(self.got):
                if t == M[kind]:
                    del self.got[i]
                    return p
            self.pump(0.2)
        return None

    def drop(self, kind):
        self.pump(0.3)
        self.got = [g for g in self.got if g[0] != M[kind]]

    def account(self, op, name, pw):
        h = hashlib.sha256(('WallysJourney|' + name.lower() + '|' + pw).encode()).digest()
        self.send(M['ACCOUNT'], bytes([op]) + name.encode().ljust(16, b'\0') + h)
        r = self.wait('ACCOUNT_REPLY')
        return (r[0] == 1, txt(r[1:41]), txt(r[41:])) if r else (False, '', 'no answer')

    def room(self, op, code=''):
        self.send(M['ROOM'], bytes([op]) + code.encode().ljust(8, b'\0'))
        r = self.wait('ROOM_REPLY')
        return (r[0], r[1] == 1, txt(r[2:10]), txt(r[10:26]), txt(r[26:])) if r else (None, False, '', '', 'no answer')


u = 'T%d' % (int(time.time()) % 100000)   # (a new name each run)
a = P(u + 'a')
ok, keyA, why = a.account(1, u + 'a', 'pw1')
check('new account', ok and len(keyA) == 32)
ok, _, why = P(u + 'x').account(1, u + 'A', 'zzz')
check('the same name again (other letter case) - refused: ' + why, not ok)
b = P(u + 'b')
ok, keyB, why = b.account(1, u + 'b', 'pw2')
check('second account', ok)
check('their save state comes after signing in', b.wait('SAVE_STATE') is not None)
c = P(u + 'c')
ok, _, why = c.account(2, u + 'a', 'wrong')
check('sign in, wrong password - refused: ' + why, not ok)
ok, _, why = c.account(2, u + 'a', 'pw1')
check('sign in while that account is online - refused: ' + why, not ok)
what, ok, code, host, why = c.room(1)
check('a game without an account - refused: ' + why, not ok)

what, ok, code, host, why = a.room(1)
check('host a game: code ' + code, ok and what == 1 and len(code) == 5 and host == u + 'a')
what, ok, _, _, why = b.room(2, 'ZZZZZ')
check('join a wrong code - refused: ' + why, not ok)
a.send(M['CLOCK'], struct.pack('<qi', int(time.time()) + 3600, -21600))
time.sleep(0.3)
what, ok, code2, host, why = b.room(2, code.lower())
check('join with the code (small letters too)', ok and what == 2 and code2 == code and host == u + 'a')
p = b.wait('PEER')
check('the joiner hears of the host', p is not None and p[0] == a.slot and p[1] == 1)
p = a.wait('PEER')
check('the host hears of the joiner', p is not None and p[0] == b.slot and p[1] == 1)
p = b.wait('CLOCK')
check("the joiner gets the host's clock", p is not None and struct.unpack('<q', p[:8])[0] - int(time.time()) in range(3590, 3610))
# places pass only inside the game
st = bytes([a.slot]) + b'\x01' * 23
a.send(M['STATE'], st)
check('a place passes to the one in the game', b.wait('STATE') is not None)
c.s.close()   # (the server holds 3 players at once)
time.sleep(0.5)
c2 = P(u + 'c')
ok, _, _ = c2.account(1, u + 'c', 'pw3')
c2.drop('PEER')
a.send(M['STATE'], st)
check('...and not to one outside it', c2.wait('STATE', 1) is None)
# a member leaves
what, ok, _, _, _ = b.room(0)
check('leave the game', ok and what == 0)
p = a.wait('PEER')
check('the host hears they left', p is not None and p[0] == b.slot and p[1] == 0)
# the host leaves: the game ends for the others
what, ok, code, _, _ = a.room(1)
what, ok, _, _, _ = b.room(2, code)
b.drop('PEER')
a.s.close()
r = b.wait('ROOM_REPLY', 20)
check('the host goes - the game ends for the joiner: ' + (txt(r[26:]) if r else 'nothing'), r is not None and r[0] == 0)
# sign in on another PC with name + password (a was closed)
c2.s.close()
time.sleep(0.5)
d = P('whoever')
ok, keyD, why = d.account(2, u + 'a', 'pw1')
check('sign in with name + password: the same key', ok and keyD == keyA)
print('== %d failed' % fails)
sys.exit(1 if fails else 0)
