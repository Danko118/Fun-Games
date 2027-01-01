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
        seconds: int = Field(default=60, ge=10, le=180, title="Секунды / Seconds")

    class Environment(GameData):
        items: list[Row] = Field(min_length=1)
        jobs: list[Row] = Field(min_length=1)
        ages: list[Row] = Field(min_length=1)
        health: list[Row] = Field(min_length=1)
        hobbies: list[Row] = Field(min_length=1)
        gear: list[Row] = Field(min_length=1)
        secrets: list[Row] = Field(min_length=1)

    def start(self, c):
        self.ids = list(c.players)
        self.points = dict.fromkeys(self.ids, 0)
        self.phase = self.round = 0
        self.done = False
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
        self.limit = len(self.ids) - 2
        self.alive = self.ids.copy()
        self.crisis = self.deck[0]
        self.profiles = {p: [] for p in self.ids}
        for field in ("jobs", "ages", "health", "hobbies", "gear", "secrets"):
            bag = shuffled(getattr(c.environment, field))
            for i, p in enumerate(self.ids):
                self.profiles[p].append(bag[i % len(bag)])
        self.opened = {p: [] for p in self.ids}

    def begin(self, c):
        self.revealed = set()
        self.ballots = {}
        self.out = None
        self.change(c, "reveal" if self.round < 6 else "talk", c.settings.seconds)

    def personal(self, p):
        return {"profile": self.profiles[p], "opened": self.opened[p],
                "sent": p in (self.revealed if self.mode == "reveal" else self.ballots)}

    def state(self, c):
        return {"crisis": self.crisis, "alive": self.alive, "out": self.out,
                "traits": {p: [self.profiles[p][i] for i in self.opened[p]] for p in self.alive},
                "count": len(self.revealed if self.mode == "reveal" else self.ballots)}

    def move(self, p, x, c):
        check(p in self.alive)
        if self.mode == "reveal":
            check(p not in self.revealed and type(x) is int and 0 <= x < 6 and x not in self.opened[p])
            self.opened[p].append(x)
            self.revealed.add(p)
            if len(self.revealed) == len(self.alive):
                self.on_timeout(c)
        else:
            check(self.mode == "vote" and p not in self.ballots and x in self.alive and x != p)
            self.ballots[p] = x
            if len(self.ballots) == len(self.alive):
                self.on_timeout(c)

    def on_timeout(self, c):
        if self.mode == "reveal":
            for p in self.alive:
                if p not in self.revealed:
                    self.opened[p].append(next(i for i in range(6) if i not in self.opened[p]))
            self.change(c, "talk", c.settings.seconds)
        elif self.mode == "talk":
            self.change(c, "vote", 30)
        elif self.mode == "vote":
            targets = list(self.ballots.values())
            high = max(map(targets.count, self.alive))
            self.out = secrets.choice([p for p in self.alive if targets.count(p) == high])
            self.alive.remove(self.out)
            if len(self.alive) == 2:
                for p in self.alive:
                    self.points[p] = 1
            self.change(c, "show", 9)
        else:
            self.next_round(c)
