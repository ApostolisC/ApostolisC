"""A snowball fight between two penguins, played out before it is drawn.

Both penguins decide for themselves, from random numbers: when to walk, when to throw, how
well they aim, whether they see a ball coming and what they do about it. A hit counts only
if the ball really meets the body. Three hits and it is over. The result is a set of
movements, one for every joint, which penguins.py draws.
"""

import math
import random

from .motion import BOUNCE, FALL, HOLD, LINEAR, OUT, RISE, SWING, Track

LIVES = 3
TICK = 1 / 60
GRAVITY = 760
BALL = 6.5  # radius
SHOULDER, HAND = (25, 42), 32  # where a flipper turns, and how far from there it holds a ball
REST = -14  # a flipper at rest stands off the body a little
CARRY = -66  # the turn of the flipper while it holds a ball


class Ball:
    """A snowball in the air. Its path is known from the moment it is thrown."""

    def __init__(self, start, x, y, target, height, seconds):
        self.start, self.x, self.y = start, x, y
        self.vx = (target - x) / seconds
        self.vy = (height - y) / seconds + GRAVITY * seconds / 2
        self.lands = start + (self.vy + math.sqrt(self.vy ** 2 + 2 * GRAVITY * (y - BALL / 2))) / GRAVITY

    def at(self, second):
        t = second - self.start
        return self.x + self.vx * t, self.y + self.vy * t - GRAVITY * t * t / 2

    def passes(self, x):
        """When it gets to x, and how high it is by then."""
        second = self.start + (x - self.x) / self.vx
        return second, self.at(second)[1]


class Penguin:
    def __init__(self, side, field, zone, dice):
        self.side, self.field, self.zone, self.dice = side, field, zone, dice  # side: 1 looks right, -1 looks left
        self.home = home = sum(zone) / 2 - side * 6
        self.x, self.up, self.turn, self.body = Track(home), Track(0), Track(0), Track((1, 1))
        self.feet = (Track(0), Track(0))
        self.arm, self.wing, self.shade = Track(0), Track(0), Track(0)
        self.ball, self.snow, self.stars, self.crown, self.alarm = Track(0), Track(0), Track(0), Track(0), Track(0)
        self.faces = [(0.0, "calm")]
        self.flights, self.lost, self.foot = [], [], 0
        self.new_match(0)

    def new_match(self, now):
        self.lives, self.free, self.safe = LIVES, now, now
        self.holding, self.hold_until, self.goal = False, 0, None
        self.throwing = self.flying = self.plan = None
        # everyone has better and worse days
        self.aim = self.dice.uniform(22, 44)
        self.eager = self.dice.uniform(0.5, 0.75)
        self.alert = self.dice.uniform(0.78, 0.96)

    def hand(self, now):
        """Where the ball is while the flipper holds it."""
        wide, tall = self.body.at(now)
        arm, lean = math.radians(self.arm.at(now) + REST), math.radians(self.turn.at(now))
        x, y = (SHOULDER[0] - math.sin(arm) * HAND) * wide, (SHOULDER[1] - math.cos(arm) * HAND) * tall
        return (self.x.at(now) + self.side * (x * math.cos(lean) + y * math.sin(lean)),
                self.up.at(now) + y * math.cos(lean) - x * math.sin(lean))

    def look(self, now, face, until=None):
        self.faces = [f for f in self.faces if f[0] < now] + [(now, face)] + ([(until, "calm")] if until else [])

    # ---- what a penguin can do -------------------------------------------------------

    def decide(self, now, foe):
        if self.goal is not None and abs(self.goal - self.x.at(now)) > 9:
            return self.step(now, self.goal)
        self.goal = None
        if self.holding:
            if now > self.hold_until and now > foe.safe and not self.flying:
                return self.throw(now, foe)
        elif self.dice.random() < self.eager:
            return self.scoop(now)
        if self.dice.random() < 0.8:
            self.goal = self.dice.uniform(*self.zone)
        else:
            self.settle(now)
            self.free = now + self.dice.uniform(0.15, 0.5)

    def step(self, now, goal, pace=0.21, stride=17):
        far = goal - self.x.at(now)
        self.x.move(now, (pace, self.x.at(now) + math.copysign(min(stride, abs(far)), far), LINEAR))
        self.foot = 1 - self.foot
        self.turn.move(now, (pace, 5.5 if self.foot else -5.5))
        self.feet[self.foot].move(now, (pace / 2, 8, RISE), (pace, 0, FALL))
        self.free = now + pace

    def settle(self, now):
        self.turn.move(now, (0.14, 0))

    def scoop(self, now):
        self.body.move(now, (0.17, (1.12, 0.8)), (0.27, (1.12, 0.8)), (0.55, (1, 1), BOUNCE))
        self.turn.move(now, (0.18, 15), (0.27, 15), (0.55, 0))
        self.arm.move(now, (0.18, 12), (0.27, 4), (0.55, CARRY, OUT))
        self.ball.move(now, (0.22, 0, HOLD), (0.36, 1, BOUNCE))
        self.holding, self.free = True, now + 0.58
        self.hold_until = now + 0.58 + self.dice.uniform(0, 1.3)

    def throw(self, now, foe):
        self.turn.move(now, (0.32, -13), (0.48, 15, SWING), (0.85, 0))
        self.body.move(now, (0.32, (0.96, 1.05)), (0.48, (1.06, 0.95), SWING), (0.8, (1, 1), BOUNCE))
        self.arm.move(now, (0.32, -120), (0.48, -46, SWING), (0.85, 0))
        self.wing.move(now, (0.32, 40), (0.48, 10, SWING), (0.8, 0))
        self.throwing, self.free = now + 0.445, now + 0.8

    def release(self, now, foe):
        self.throwing, self.holding = None, False
        self.ball.move(now, (0.001, 0, HOLD))
        x, y = self.hand(now)
        away = abs(foe.x.at(now) - x)
        self.flying = Ball(now, x, y, foe.x.at(now) + self.dice.gauss(0, self.aim), self.dice.uniform(14, 68),
                           max(0.55, 0.58 + away / 1080 + self.dice.gauss(0, 0.07)))
        self.flights.append([self.flying, None, None])
        if self.dice.random() < foe.alert:
            foe.notice(now + min(0.6, max(0.12, self.dice.gauss(0.27, 0.09))), self.flying)

    def notice(self, when, ball):
        """Judge a ball that is on its way, not always correctly, and plan what to do."""
        second, height = ball.passes(self.x.at(when))
        second, height = second + self.dice.gauss(0, 0.055), height + self.dice.gauss(0, 8)
        if height > 108 or height < -30:
            return
        low = height < 44
        move = self.dice.choices(("jump", "duck", "slide", "aside", "freeze"), (62, 4, 0, 24, 10) if low else (8, 46, 18, 18, 10))[0]
        early = {"jump": 0.4, "duck": 0.24, "slide": 0.36, "aside": 9, "freeze": 0}[move]
        if move != "freeze":
            self.plan = (max(when, second - early), move, second)
        if self.dice.random() < 0.55:
            self.alarm.move(when, (0.12, 1, BOUNCE), (0.55, 1), (0.7, 0))

    def dodge(self, now):
        _, move, meets = self.plan
        self.plan, self.goal = None, None
        getattr(self, move)(now, meets)

    def jump(self, now, _=0, high=78, air=0.66):
        self.settle(now)
        self.body.move(now, (0.09, (1.16, 0.8)), (0.2, (0.92, 1.1), OUT), (0.09 + air, (0.98, 1.04)),
                       (0.17 + air, (1.18, 0.8), OUT), (0.4 + air, (1, 1), BOUNCE))
        self.up.move(now, (0.09, 0), (0.09 + air / 2, high, RISE), (0.09 + air, 0, FALL))
        for foot in self.feet:
            foot.move(now, (0.09, 0), (0.25, -4), (0.09 + air, 0))
        self.wing.move(now, (0.09, 0), (0.24, 118, OUT), (0.09 + air, 20), (0.3 + air, 0))
        if not self.holding:
            self.arm.move(now, (0.09, 0), (0.24, -112, OUT), (0.09 + air, -20), (0.3 + air, 0))
        self.free = now + 0.2 + air

    def duck(self, now, meets):
        until = max(now + 0.3, meets + 0.14) - now
        self.settle(now)
        self.body.move(now, (0.12, (1.24, 0.53), OUT), (until, (1.24, 0.53)), (until + 0.26, (1, 1), BOUNCE))
        self.wing.move(now, (0.12, 62), (until, 62), (until + 0.2, 0))
        self.look(now, "tight", now + until + 0.1)
        self.free = now + until + 0.24

    def slide(self, now, meets):
        """Down on the belly and under the ball, if there is room for it."""
        here = self.x.at(now)
        far = min(66, 50 + (self.zone[1] - here if self.side > 0 else here - self.zone[0]))
        if far < 40:
            return self.duck(now, meets)
        self.turn.move(now, (0.17, 82, SWING), (0.7, 80), (1.02, -8), (1.2, 0))
        self.up.move(now, (0.17, 25), (0.7, 25), (0.86, 37, RISE), (1.04, 0, FALL))
        self.body.move(now, (1.03, (1, 1)), (1.1, (1.09, 0.91), OUT), (1.3, (1, 1), BOUNCE))
        self.x.move(now, (0.1, here + self.side * 8), (0.76, here + self.side * far, OUT))
        self.wing.move(now, (0.17, 150), (0.7, 160), (1.1, 0))
        self.arm.move(now, (0.17, -122), (0.7, -126), (1.1, CARRY if self.holding else 0))
        self.shade.move(now, (0.17, 44, SWING), (0.7, 44), (1.02, 0))
        self.look(now, "happy", now + 0.8)
        self.free = now + 1.2

    def aside(self, now, _):
        low, high = self.zone
        here = self.x.at(now)
        way = self.dice.choice((-1, 1))
        if not low <= here + way * 52 <= high:
            way = -way
        self.goal = here + way * 52
        self.step(now, self.goal, 0.15, 19)

    # ---- what can happen to it ---------------------------------------------------------

    def meets(self, x, y, now):
        """Does a ball at this point touch the body, in the pose it is in?"""
        wide, tall = self.body.at(now)
        lean = math.radians(self.turn.at(now))
        cx = self.x.at(now) + self.side * math.sin(lean) * 48 * tall
        cy = self.up.at(now) + math.cos(lean) * 48 * tall
        half, high = 29 * wide, 48 * tall
        if abs(lean) > 0.8:
            half, high = high, half
        return ((x - cx) / (half + BALL)) ** 2 + ((y - cy) / (high + BALL)) ** 2 < 1

    def hit(self, now):
        self.lives -= 1
        self.lost.append((now, self.lives))
        if self.holding:
            self.ball.move(now, (0.08, 0))
        self.holding, self.throwing, self.plan, self.goal = False, None, None, None
        self.snow.move(now, (0.05, 1, OUT), (1.0, 1), (1.5, 0))
        self.alarm.move(now, (0.05, 0))
        here, back = self.x.at(now), self.recoil(now)
        if self.lives:
            self.x.move(now, (0.36, max(self.zone[0] - 10, min(self.zone[1] + 10, here - self.side * 24)), OUT))
            self.turn.move(now, (back, -21, OUT), (back + 0.23, 8), (back + 0.47, 0))
            self.body.move(now, (0.07, (0.84, 1.1), OUT), (0.24, (1.1, 0.9)), (0.5, (1, 1), BOUNCE))
            self.arm.move(now, (0.1, -112, OUT), (0.55, 0))
            self.wing.move(now, (0.1, 130, OUT), (0.55, 0))
            self.drop(now)
            self.look(now, "hurt", now + 0.95)
            self.free = now + self.dice.uniform(0.75, 1.05)
            self.safe = now + 1.35

    def recoil(self, now):
        """How long a hit takes to throw it back: longer if it was diving forward."""
        return 0.09 + max(0, self.turn.at(now)) / 400

    def drop(self, now):
        high = self.up.at(now)
        if high > 1:
            self.up.move(now, (math.sqrt(2 * high / 1400), 0, FALL))

    def fall_over(self, now):
        """Onto its back, or onto its belly if there is no room behind."""
        here = self.x.at(now)
        room = here if self.side > 0 else self.field - here
        self.way = way = -1 if room > 124 else 1
        self.x.move(now, (0.5, here - self.side * 14, OUT))
        if way < 0:
            self.turn.move(now, (0.46, -92, SWING), (0.6, -80, OUT), (0.76, -88))
        else:
            self.turn.move(now, (self.recoil(now), -16, OUT), (0.46, 94, SWING), (0.6, 82, OUT), (0.76, 88))
        self.up.move(now, (0.18, self.up.at(now) * 0.6 + 26, OUT), (0.46, 24, FALL))
        self.body.move(now, (0.08, (0.86, 1.1), OUT), (0.46, (1, 1)), (0.54, (1.06, 0.94)), (0.76, (1, 1)))
        self.arm.move(now, (0.3, -122), (0.6, -78 if way < 0 else -122, OUT))
        self.wing.move(now, (0.3, 150), (0.6, 8, OUT))
        self.shade.move(now, (0.46, 46 * way, SWING))
        self.crown.move(now, (0.5, 0, HOLD), (0.501, 70 * way * self.side))
        for i, foot in enumerate(self.feet):
            foot.move(now, *((0.9 + 0.28 * k + 0.14 * i, 5 if k % 2 else -3) for k in range(6)), (2.9, 0))
        self.look(now, "out")
        self.stars.move(now, (0.6, 0), (0.85, 1))
        self.free = math.inf

    def get_up(self, now):
        self.stars.move(now, (0.25, 0))
        self.crown.move(now, (0.3, self.crown.at(now), HOLD), (0.301, 0))
        self.turn.move(now, (0.4, -9 * self.way), (0.62, 5 * self.way), (0.8, 0))
        self.up.move(now, (0.2, 32, OUT), (0.4, 0, FALL))
        for part in (self.arm, self.wing, self.shade):
            part.move(now, (0.35, 0))
        self.look(now + 0.3, "calm")
        self.free = now + 0.85

    def cheer(self, now):
        self.settle(now)
        self.drop(now)
        self.look(now, "happy", now + 2.75)
        self.holding, self.goal, self.plan, self.throwing = False, None, None, None
        self.ball.move(now, (0.1, 0))
        hop = 0.58
        self.up.move(now + 0.3, *(s for k in range(4) for s in ((k * hop + hop / 2, 30, RISE), (k * hop + hop, 0, FALL))))
        self.body.move(now + 0.2, (0.1, (1.1, 0.88)), *(s for k in range(4) for s in (
            (0.1 + k * hop + 0.16, (0.95, 1.06), OUT), (0.1 + k * hop + hop, (1.1, 0.88)))), (0.1 + 4 * hop + 0.25, (1, 1), BOUNCE))
        self.turn.move(now + 0.3, *((k * hop + hop / 2, 7 if k % 2 else -7) for k in range(4)), (4 * hop, 0))
        self.arm.move(now, (0.3, -124, OUT), *((0.3 + 0.29 * k, -96 if k % 2 else -126) for k in range(1, 8)), (2.9, 0))
        self.wing.move(now, (0.3, 124, OUT), *((0.3 + 0.29 * k, 96 if k % 2 else 126) for k in range(1, 8)), (2.9, 0))
        self.free = now + 3.0

    def go_home(self, now):
        """Walk back to the start, at a pace that fits."""
        while abs(self.home - self.x.at(now)) > 0.5:
            self.step(now, self.home, 0.19, 20)
            now = self.free
        self.settle(now)
        return now


def play(field, dice, matches=3):
    """Some matches in a row. Ends exactly as it began, so that it can start over."""
    edge, inner = 62, field * 0.37
    left = Penguin(1, field, (edge, inner), dice)
    right = Penguin(-1, field, (field - inner, field - edge), dice)
    both = (left, right)
    now, results, begins = 0.9, [], []
    for penguin in both:
        penguin.free = now + dice.uniform(0, 0.7)
    for _ in range(matches):
        begins.append(now)
        winner = None
        while not winner:
            now += TICK
            for penguin, foe in dice.sample((both, both[::-1]), 2):
                if penguin.throwing and now >= penguin.throwing:
                    penguin.release(now, foe)
                elif now >= penguin.free:
                    if penguin.plan and now >= penguin.plan[0]:
                        penguin.dodge(now)
                    elif not penguin.plan or penguin.plan[0] - now > 0.3 and penguin.goal:
                        penguin.decide(now, foe)
                ball = penguin.flying
                if ball:
                    x, y = ball.at(now)
                    end = None
                    if abs(x - foe.x.at(now)) < 95 and now > foe.safe and foe.meets(x, y, now):
                        end = "hit"
                    elif foe.flying and math.dist((x, y), foe.flying.at(now)) < 1.4 * BALL:
                        foe.flights[-1][1:], foe.flying = (now, "crash"), None
                        end = "crash"
                    elif now >= ball.lands:
                        end = "ground"
                    if end:
                        penguin.flights[-1][1:], penguin.flying = (now, end), None
                    if end == "hit":
                        foe.hit(now)
                        if not foe.lives:
                            winner = penguin
                            break
        loser = right if winner is left else left
        loser.fall_over(now)
        if loser.flying:
            loser.flights[-1][1:], loser.flying = (loser.flying.lands, "ground"), None
        winner.cheer(max(now + 0.45, winner.free if winner.up.at(now + 0.45) > 1 else 0))
        results.append((now, both.index(winner)))
        loser.get_up(now + 3.6)
        winner.free = max(winner.free, now + 3.7)
        now = max(p.go_home(p.free) for p in both) + 0.5
        for penguin in both:
            penguin.new_match(now)
            penguin.free = now + dice.uniform(0, 0.7)
    return {"penguins": both, "results": results, "begins": begins, "period": now, "field": field}


def series(field, shortest=54, longest=96, seed=None):
    """Matches that last long enough to watch and not so long that nobody sees the end."""
    dice = random.Random(seed) if seed is not None else random.SystemRandom()
    for _ in range(400):
        fight = play(field, dice)
        if shortest <= fight["period"] <= longest:
            return fight
    return fight
