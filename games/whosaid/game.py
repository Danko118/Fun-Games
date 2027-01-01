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


def text(value):
    check(isinstance(value, str))
    value = " ".join(value.split())
    check(1 <= len(value) <= 160 and any(ch.isalnum() or ch.isprintable() for ch in value))
    return value


Word = Annotated[str, Field(min_length=1, max_length=180)]
Row = Annotated[list[Word], Field(min_length=2, max_length=2)]


class Game:
    class Settings(GameData):
        rounds: int = Field(default=2, ge=1, le=16, title="Раунды / Rounds")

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

    def setup(self, c):
        pass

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

    def begin(self, c):
        self.question = self.deck[self.round % len(self.deck)]
        self.replies = {}
        self.guesses = {}
        self.order = []
        self.index = 0
        self.change(c, "write", 60)

    def personal(self, p):
        return {"sent": p in (self.replies if self.mode == "write" else self.guesses)}

    def state(self, c):
        out = {"question": self.question}
        if self.mode == "write":
            out["count"] = len(self.replies)
        elif self.order:
            author = self.order[self.index]
            out.update(reply=self.replies[author], number=self.index+1, total=len(self.order))
            if self.mode == "show":
                out["author"] = author
        return out

    def move(self, p, x, c):
        if self.mode == "write":
            check(p not in self.replies)
            self.replies[p] = text(x)
            if len(self.replies) == len(self.ids):
                self.on_timeout(c)
        else:
            # Even the author guesses, so the controls do not reveal identity.
            check(self.mode == "guess" and p not in self.guesses and x in self.ids)
            self.guesses[p] = x
            if len(self.guesses) == len(self.ids):
                self.on_timeout(c)

    def on_timeout(self, c):
        if self.mode == "write":
            self.order = shuffled(self.replies)
            if len(self.order) < 2:
                self.order.clear()
                self.change(c, "show", 4)
                return
        elif self.mode == "guess":
            author = self.order[self.index]
            for p, target in self.guesses.items():
                self.points[p] += int(p != author and target == author)
            self.change(c, "show", 5)
            return
        else:
            if self.index + 1 >= len(self.order):
                return self.next_round(c)
            self.index += 1
        self.guesses.clear()
        self.change(c, "guess", 20)
