"""Throw-in Durak, one uncovered attack at a time."""
import secrets

from pydantic import Field
from app.game_api import GameData

RANKS = "6 7 8 9 10 j q k a".split()
SUITS = ("clubs", "diamonds", "hearts", "spades")


def suit(card):
    return card.split("-")[0]


def rank(card):
    return RANKS.index(card.split("-")[1])


def beats(card, target, trump):
    if suit(card) == suit(target):
        return rank(card) > rank(target)
    return suit(card) == trump


class Game:
    class Settings(GameData):
        seconds: int = Field(default=30, ge=10, le=120, title="Ход, сек / Turn (s)")
        first_five: bool = Field(default=False, title="Первый отбой до пяти / First attack limited to five")

    def start(self, c):
        self.ids = list(c.players)
        self.deck = [f"{s}-{r}" for s in SUITS for r in RANKS]
        secrets.SystemRandom().shuffle(self.deck)
        self.trump = suit(self.deck[0])
        self.hands = {p: [] for p in self.ids}
        for _ in range(6):
            for p in self.ids:
                self.hands[p].append(self.deck.pop())
        trumps = [(rank(card), p) for p in self.ids for card in self.hands[p] if suit(card) == self.trump]
        self.phase = self.number = 0
        self.done = False
        self.loser = None
        self.begin(min(trumps)[1] if trumps else secrets.choice(self.ids), c)

    def cycle(self, p):
        i = self.ids.index(p)
        return self.ids[i:] + self.ids[:i]

    def begin(self, attacker, c):
        self.number += 1
        self.attacker = attacker
        self.defender = next(p for p in self.cycle(attacker)[1:] if self.hands[p])
        self.limit = min(5 if self.number == 1 and c.settings.first_five else 6,
                         len(self.hands[self.defender]))
        self.table = []
        self.taking = False
        self.passed = set()
        self.turn(attacker, "attack", c)

    def turn(self, p, mode, c):
        self.actor, self.mode = p, mode
        self.phase += 1
        c.set_timer(c.settings.seconds if mode != "throw" else min(c.settings.seconds, 12))

    def legal(self, p):
        if p != self.actor:
            return []
        if self.mode == "defend":
            return [x for x in self.hands[p] if beats(x, self.table[-1][0], self.trump)]
        if self.mode == "attack":
            return self.hands[p][:]
        ranks = {rank(x) for pair in self.table for x in pair}
        return [x for x in self.hands[p] if rank(x) in ranks]

    def throw_or_finish(self, c):
        if len(self.table) < self.limit:
            for p in self.cycle(self.attacker):
                if p != self.defender and p not in self.passed and self.hands[p]:
                    self.turn(p, "throw", c)
                    return
        self.mode = "taken" if self.taking else "beaten"
        self.actor = None
        self.phase += 1
        c.set_timer(3)

    def handle_action(self, p, payload, c):
        if self.done or p != self.actor:
            raise ValueError("Not your turn")
        move = payload.get("move")
        if move == "take" and self.mode == "defend":
            self.taking = True
            self.throw_or_finish(c)
        elif move == "pass" and self.mode == "throw":
            self.passed.add(p)
            self.throw_or_finish(c)
        elif move == "play" and payload.get("card") in self.legal(p):
            card = payload["card"]
            self.hands[p].remove(card)
            self.passed.clear()
            if self.mode == "defend":
                self.table[-1].append(card)
                self.throw_or_finish(c)
            else:
                self.table.append([card])
                if self.taking:
                    self.throw_or_finish(c)
                else:
                    self.turn(self.defender, "defend", c)
        else:
            raise ValueError("Illegal move")

    def refill(self, c):
        if self.taking:
            self.hands[self.defender].extend(card for pair in self.table for card in pair)
        self.table.clear()
        order = [p for p in self.cycle(self.attacker) if p != self.defender]
        for p in order + [self.defender]:
            while len(self.hands[p]) < 6 and self.deck:
                self.hands[p].append(self.deck.pop())
        remaining = [p for p in self.cycle(self.defender) if self.hands[p]]
        if len(remaining) <= 1 or self.number >= 150:
            self.mode = "end"
            self.loser = remaining[0] if len(remaining) == 1 else None
            self.phase += 1
            c.set_timer(6)
        else:
            self.begin(remaining[1] if self.taking else remaining[0], c)

    def on_timeout(self, c):
        if self.mode == "end":
            self.done = True
        elif self.actor is None:
            self.refill(c)
        elif self.mode == "attack":
            card = min(self.legal(self.actor), key=lambda x: (suit(x) == self.trump, rank(x)))
            self.handle_action(self.actor, {"move": "play", "card": card}, c)
        else:
            move = "take" if self.mode == "defend" else "pass"
            self.handle_action(self.actor, {"move": move}, c)

    def public_state(self, c):
        return {"phase_id": str(self.phase), "turn": self.actor, "mode": self.mode,
                "trump": self.trump, "bottom": self.deck[0] if self.deck else None,
                "deck": len(self.deck), "number": self.number, "limit": self.limit,
                "attacker": self.attacker, "defender": self.defender, "taking": self.taking,
                "table": self.table, "loser": self.loser,
                "counts": {p: len(self.hands[p]) for p in c.players}}

    def private_state(self, p, c):
        hand = sorted(self.hands[p], key=lambda x: (suit(x) == self.trump, suit(x), rank(x)))
        return {"phase": str(self.phase), "hand": hand, "legal": self.legal(p)}

    def on_player_event(self, pid, event, c):
        if event in ("left", "kicked"):
            self.loser = None
            self.done = True

    def get_results(self, c):
        if self.done:
            winners = [p for p in c.players if self.loser and p != self.loser]
            return {"winners": winners, "points": {p: int(p in winners) for p in c.players}}

    def stop(self, c):
        pass
