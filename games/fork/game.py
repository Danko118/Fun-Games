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
        rounds: int = Field(default=6, ge=1, le=16, title="Раунды / Rounds")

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
        self.answers = {}
        self.question = self.deck[self.round % len(self.deck)]
        self.change(c, "choose", 45)

    def personal(self, p):
        return {"sent": p in self.answers}

    def state(self, c):
        out = {"question": self.question, "count": len(self.answers)}
        if self.mode == "show":
            out.update(tally=self.tally, majority=self.majority)
        return out

    def move(self, p, x, c):
        check(self.mode == "choose" and p not in self.answers)
        check(isinstance(x, list) and len(x) == 2 and all(type(i) is int for i in x))
        check(x[0] in (0, 1) and x[1] in (0, 1, 2))
        self.answers[p] = x
        if len(self.answers) == len(self.ids):
            self.on_timeout(c)

    def on_timeout(self, c):
        if self.mode == "show":
            return self.next_round(c)
        picks = [x[0] for x in self.answers.values()]
        a, b = self.tally = [picks.count(i) for i in (0, 1)]
        self.majority = 2 if a == b else int(b > a)
        for p, (_, prediction) in self.answers.items():
            self.points[p] += int(prediction == self.majority)
        self.change(c, "show", 8)
