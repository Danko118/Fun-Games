import secrets
from typing import Annotated

from pydantic import Field
from app.game_api import GameData


def check(ok):
    if not ok:
        raise ValueError("Invalid move")


def shuffled(items):
    items = list(items)
    secrets.SystemRandom().shuffle(items)
    return items


Word = Annotated[str, Field(min_length=1, max_length=180)]
Row = Annotated[list[Word], Field(min_length=4, max_length=4)]


class Game:
    class Settings(GameData):
        rounds: int = Field(default=1, ge=1, le=4, title="Круги / Cycles")

    class Environment(GameData):
        items: list[Row] = Field(min_length=1)

    def start(self, c):
        self.ids = list(c.players)
        self.points = dict.fromkeys(self.ids, 0)
        self.phase = self.round = 0
        self.done = False
        self.limit = c.settings.rounds
        self.deck = shuffled(c.environment.items)
        self.setup(c)
        self.begin(c)

    def change(self, c, mode, seconds):
        self.phase += 1
        self.mode = mode
        c.set_timer(seconds)

    def next_round(self, c):
        self.round += 1
        if self.round >= self.limit:
            self.done = True
        else:
            self.begin(c)

    def public_state(self, c):
        return {"phase_id": str(self.phase), "mode": self.mode, "points": self.points,
                "turn": min(self.round + 1, self.limit), "limit": self.limit, **self.state(c)}

    def private_state(self, p, c):
        return {"phase": str(self.phase), **self.personal(p)}

    def handle_action(self, p, payload, c):
        check(p in c.players and not self.done)
        self.move(p, payload.get("value"), c)

    def get_results(self, c):
        if not self.done:
            return None
        points = {p: self.points[p] for p in c.players}
        best = max(points.values(), default=0)
        return {"points": points, "winners": [p for p in points if best and points[p] == best]}

    def on_player_event(self, pid, event, c):
        if event in ("left", "kicked"):
            self.points.pop(pid, None)
            self.done = True

    def stop(self, c):
        pass


    def setup(self, c):
        self.order = shuffled(self.ids)
        self.limit *= len(self.ids)

    def begin(self, c):
        self.actor = self.order[self.round % len(self.ids)]
        self.task = None
        self.ballots = {}
        self.success = False
        self.change(c, "pick", 30)

    def personal(self, p):
        return {"sent": p in self.ballots}

    def state(self, c):
        return {"actor": self.actor, "task": self.task, "count": len(self.ballots),
                "success": self.success}

    def move(self, p, x, c):
        if p == self.actor and x == "pass" and self.mode != "show":
            self.task = None
            self.change(c, "show", 3)
        elif self.mode == "pick":
            check(p == self.actor and x in ("truth", "dare"))
            row = self.deck[self.round % len(self.deck)]
            self.task = row[:2] if x == "truth" else row[2:]
            self.change(c, "perform", 90)
        elif self.mode == "perform":
            check(p == self.actor and x == "done")
            self.change(c, "confirm", 25)
        else:
            check(self.mode == "confirm" and p != self.actor and p not in self.ballots)
            check(type(x) is bool)
            self.ballots[p] = x
            if len(self.ballots) == len(self.ids) - 1:
                self.on_timeout(c)

    def on_timeout(self, c):
        if self.mode == "show":
            return self.next_round(c)
        if self.mode == "confirm":
            self.success = sum(self.ballots.values()) > (len(self.ids)-1) // 2
            self.points[self.actor] += int(self.success)
        else:
            self.task = None
        self.change(c, "show", 5)
