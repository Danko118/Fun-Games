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
        rounds: int = Field(default=8, ge=1, le=16, title="Раунды / Rounds")
        reveal: bool = Field(default=False, title="Открытые ответы / Show names")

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
        self.suggestions = {}

    def begin(self, c):
        self.answers = {}
        self.question = self.deck[self.round % len(self.deck)]
        if self.suggestions:
            value = secrets.choice(list(self.suggestions.values()))
            self.question = [value, value]
        self.suggestions.clear()
        self.change(c, "choose", 40)

    def personal(self, p):
        return {"sent": p in self.answers, "suggested": p in self.suggestions}

    def state(self, c):
        out = {"question": self.question, "count": len(self.answers), "reveal": c.settings.reveal}
        if self.mode == "show":
            out["tally"] = [list(self.answers.values()).count(i) for i in (0, 1)]
            if c.settings.reveal:
                out["names"] = {p: v for p, v in self.answers.items() if v != 2}
        return out

    def move(self, p, x, c):
        check(self.mode == "choose")
        if isinstance(x, str):
            check(p not in self.suggestions and self.round + 1 < self.limit)
            self.suggestions[p] = text(x)
            return
        check(p not in self.answers and type(x) is int and x in (0, 1, 2))
        self.answers[p] = x
        if len(self.answers) == len(self.ids):
            self.on_timeout(c)

    def on_timeout(self, c):
        if self.mode == "show":
            self.next_round(c)
        else:
            self.change(c, "show", 8)
