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
        rounds: int = Field(default=3, ge=1, le=16, title="Раунды / Rounds")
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
        pair = self.deck[self.round % len(self.deck)]
        self.common, self.odd = shuffled([pair[:2], pair[2:]])
        self.outsider = secrets.choice(self.ids)
        self.ballots = {}
        self.change(c, "talk", c.settings.seconds)

    def personal(self, p):
        return {"word": self.odd if p == self.outsider else self.common, "sent": p in self.ballots}

    def state(self, c):
        if self.mode == "show":
            return {"odd": self.odd, "common": self.common, "outsider": self.outsider,
                    "caught": self.caught}
        return {"count": len(self.ballots)}

    def move(self, p, x, c):
        check(self.mode == "vote" and p not in self.ballots and x in self.ids and p != x)
        self.ballots[p] = x
        if len(self.ballots) == len(self.ids):
            self.on_timeout(c)

    def on_timeout(self, c):
        if self.mode == "talk":
            self.change(c, "vote", 30)
        elif self.mode == "vote":
            self.caught = list(self.ballots.values()).count(self.outsider) > len(self.ids) // 2
            for p in self.ids:
                self.points[p] += int((p != self.outsider) == self.caught)
            self.change(c, "show", 9)
        else:
            self.next_round(c)
