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
Row = Annotated[list[Word], Field(min_length=2, max_length=2)]


class Game:
    class Settings(GameData):
        rounds: int = Field(default=1, ge=1, le=4, title="Круги / Cycles")
        seconds: int = Field(default=60, ge=10, le=180, title="Секунды / Seconds")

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
        self.teams = [self.order[i::2] for i in range(2)]
        self.limit *= len(self.ids)
        self.cursor = 0

    def begin(self, c):
        self.leader = self.order[self.round % len(self.ids)]
        self.team = next(t for t in self.teams if self.leader in t)
        self.hits = 0
        self.change(c, "ready", 15)

    def state(self, c):
        return {"leader": self.leader, "groups": self.teams, "hits": self.hits}

    def personal(self, p):
        if p == self.leader and self.mode == "play":
            return {"word": self.deck[self.cursor % len(self.deck)]}
        return {}

    def move(self, p, x, c):
        check(p == self.leader)
        if self.mode == "ready" and x == "start":
            self.change(c, "play", c.settings.seconds)
            return
        check(self.mode == "play" and x in ("hit", "skip"))
        if x == "hit":
            for member in self.team:
                self.points[member] += 1
            self.hits += 1
        self.cursor += 1
        self.phase += 1

    def on_timeout(self, c):
        if self.mode == "ready":
            self.change(c, "play", c.settings.seconds)
        elif self.mode == "play":
            self.cursor += 1
            self.change(c, "show", 5)
        else:
            self.next_round(c)
