"""No-limit tournament with play chips. Card names match Fun's shared deck."""
import secrets
from collections import Counter
from itertools import combinations

from pydantic import Field
from app.game_api import GameData

RANKS = "2 3 4 5 6 7 8 9 10 j q k a".split()
SUITS = ("clubs", "diamonds", "hearts", "spades")
BIG = 10


def five(cards):
    values = [RANKS.index(card.split("-")[1]) + 2 for card in cards]
    flush = len({card.split("-")[0] for card in cards}) == 1
    groups = sorted(((n, v) for v, n in Counter(values).items()), reverse=True)
    counts, ranks = zip(*groups)
    straight = 0
    if len(ranks) == 5:
        if ranks[0] - ranks[-1] == 4:
            straight = ranks[0]
        elif ranks == (14, 5, 4, 3, 2):
            straight = 5
    if straight and flush:
        return (8, straight)
    if counts[0] == 4:
        return (7, *ranks)
    if counts == (3, 2):
        return (6, *ranks)
    if flush:
        return (5, *ranks)
    if straight:
        return (4, straight)
    if counts[0] == 3:
        return (3, *ranks)
    if counts[:2] == (2, 2):
        return (2, *ranks)
    return (int(counts[0] == 2), *ranks)


def best(cards):
    return max(five(combo) for combo in combinations(cards, 5))


def split_pots(paid, scores, order):
    """Settle contribution layers. Odd chips start left of the button."""
    awards = dict.fromkeys(order, 0)
    pots = []
    previous = 0
    for level in sorted(set(paid.values()) - {0}):
        contributors = [p for p in order if paid[p] >= level]
        eligible = [p for p in contributors if p in scores]
        amount = (level - previous) * len(contributors)
        previous = level
        if not eligible or len(contributors) == 1:
            for p in contributors:
                awards[p] += amount // len(contributors)
            continue
        top = max(scores[p] for p in eligible)
        winners = [p for p in eligible if scores[p] == top]
        share, extra = divmod(amount, len(winners))
        for i, p in enumerate(winners):
            awards[p] += share + int(i < extra)
        pots.append({"amount": amount, "winners": winners})
    return awards, pots


class Game:
    class Settings(GameData):
        hands: int = Field(default=8, ge=1, le=50, title="Раздачи / Hands")
        chips: int = Field(default=500, ge=50, le=5000, title="Фишки / Chips")
        seconds: int = Field(default=35, ge=10, le=120, title="Ход, сек / Turn (s)")

    def start(self, c):
        self.ids = list(c.players)
        self.stack = dict.fromkeys(self.ids, c.settings.chips)
        self.button = secrets.choice(self.ids)
        self.number = self.phase = 0
        self.done = False
        self.deal(c)

    def after(self, p):
        i = self.ids.index(p) + 1
        return self.ids[i:] + self.ids[:i]

    def deal(self, c):
        self.number += 1
        self.street = 0
        self.board = []
        self.show = {}
        self.pots = []
        self.last = None
        self.deck = [f"{s}-{r}" for s in SUITS for r in RANKS]
        secrets.SystemRandom().shuffle(self.deck)
        self.live = [p for p in self.after(self.button) if self.stack[p]]
        self.holes = {p: [self.deck.pop(), self.deck.pop()] for p in self.live}
        self.paid = dict.fromkeys(self.ids, 0)
        self.new_street()
        self.small, self.big = (self.live[::-1] if len(self.live) == 2 else self.live[:2])
        self.pay(self.small, BIG // 2)
        self.pay(self.big, BIG)
        self.price = BIG
        self.advance(self.big, c)

    def new_street(self):
        self.bets = dict.fromkeys(self.ids, 0)
        self.price = 0
        self.increment = BIG
        self.acted = {}

    def pay(self, p, amount):
        amount = min(self.stack[p], amount)
        self.stack[p] -= amount
        self.bets[p] += amount
        self.paid[p] += amount

    def advance(self, previous, c):
        self.phase += 1
        while len(self.live) > 1:
            active = [p for p in self.live if self.stack[p]]
            if len(active) == 1:
                self.price = max(self.bets.values())
            pending = [p for p in active if self.bets[p] < self.price
                       or (len(active) > 1 and p not in self.acted)]
            if pending:
                self.actor = next(p for p in self.after(previous) if p in pending)
                c.set_timer(c.settings.seconds)
                return
            if self.street == 3:
                break
            self.street += 1
            self.new_street()
            self.deck.pop()  # Burn.
            self.board.extend(self.deck.pop() for _ in range(3 if self.street == 1 else 1))
            previous = self.button
        self.settle(c)

    def settle(self, c):
        self.actor = None
        self.street = 4
        scores = {p: (0,) for p in self.live}
        if len(self.live) > 1:
            scores = {p: best(self.holes[p] + self.board) for p in self.live}
            self.show = {p: {"cards": self.holes[p], "rank": scores[p][0]} for p in self.live}
        awards, self.pots = split_pots(self.paid, scores, self.after(self.button))
        for p in self.ids:
            self.stack[p] += awards[p]
        c.set_timer(10)

    def limits(self, p):
        cap = self.bets[p] + self.stack[p]
        can_raise = (cap > self.price and any(q != p and self.stack[q] for q in self.live)
                     and (p not in self.acted or self.price - self.acted[p] >= self.increment))
        return {"call": min(self.stack[p], self.price - self.bets[p]),
                "minimum": min(cap, self.price + self.increment) if can_raise else None,
                "maximum": cap}

    def handle_action(self, p, payload, c):
        if p != self.actor or self.done:
            raise ValueError("Not your turn")
        move = payload.get("move")
        limits = self.limits(p)
        if move == "fold":
            self.live.remove(p)
        elif move == "call":
            self.pay(p, limits["call"])
            self.acted[p] = self.price
        elif move == "raise":
            target = payload.get("to")
            if (type(target) is not int or limits["minimum"] is None
                    or not limits["minimum"] <= target <= limits["maximum"]):
                raise ValueError("Invalid raise")
            self.pay(p, target - self.bets[p])
            self.increment = max(self.increment, target - self.price)
            self.price = target
            self.acted[p] = target
        else:
            raise ValueError("Invalid action")
        label = "check" if move == "call" and not limits["call"] else move
        self.last = [p, label, self.bets[p]]
        self.advance(p, c)

    def on_timeout(self, c):
        if self.actor is not None:
            move = "call" if self.price == self.bets[self.actor] else "fold"
            self.handle_action(self.actor, {"move": move}, c)
        elif self.number >= c.settings.hands or sum(bool(n) for n in self.stack.values()) <= 1:
            self.done = True
        else:
            self.button = next(p for p in self.after(self.button) if self.stack[p])
            self.deal(c)

    def public_state(self, c):
        return {"phase_id": str(self.phase), "turn": self.actor, "board": self.board,
                "number": self.number, "limit": c.settings.hands, "street": self.street,
                "live": self.live, "stack": self.stack, "bets": self.bets, "last": self.last,
                "pot": sum(self.paid.values()), "pots": self.pots, "show": self.show,
                "dealer": self.button, "small": self.small, "big": self.big}

    def private_state(self, p, c):
        return {"phase": str(self.phase), "hand": self.holes.get(p, []),
                "options": self.limits(p) if p == self.actor else None}

    def on_player_event(self, pid, event, c):
        if event in ("left", "kicked"):
            self.aborted = self.done = True

    def get_results(self, c):
        if self.done:
            top = max(self.stack.values())
            winners = [] if getattr(self, "aborted", False) else [p for p in c.players if self.stack[p] == top]
            return {"winners": winners, "points": {p: int(p in winners) for p in c.players}}

    def stop(self, c):
        pass
