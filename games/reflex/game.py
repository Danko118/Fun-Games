import time
import secrets

from pydantic import Field
from app.game_api import GameData


def check(ok):
    if not ok:
        raise ValueError("Invalid move")


class Game:
    class Settings(GameData):
        rounds: int = Field(default=5, ge=1, le=16, title="Раунды / Rounds")


    def start(self, c):
        self.ids = list(c.players)
        self.points = dict.fromkeys(self.ids, 0)
        self.phase = self.round = 0
        self.done = False
        self.limit = c.settings.rounds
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
        self.held = set()
        self.early = set()
        self.times = {}
        self.ticks = secrets.randbelow(5) + 3
        self.change(c, "ready", 8)

    def state(self, c):
        out = {"count": len(self.held)}
        if self.mode == "show":
            out.update(times=self.times, early=sorted(self.early), first=self.first)
        return out

    def personal(self, p):
        return {"held": p in self.held, "early": p in self.early}

    def move(self, p, x, c):
        if x == "hold":
            check(self.mode == "ready" and p not in self.held and p not in self.early)
            self.held.add(p)
            if len(self.held) == len(self.ids):
                self.on_timeout(c)
            return
        check(x == "release" and p in self.held)
        self.held.remove(p)
        if self.mode == "go":
            self.times[p] = round((time.monotonic() - self.green) * 1000)
            if not self.held:
                self.on_timeout(c)
        else:
            self.early.add(p)

    def on_timeout(self, c):
        if self.mode == "show":
            return self.next_round(c)
        if self.mode == "go" or not self.held:
            self.first = next(iter(self.times), None)
            if self.first:
                self.points[self.first] += 1
            self.held.clear()
            self.change(c, "show", 5)
            return
        self.ticks -= 1
        # Keep the phase ID stable throughout a single hold/release gesture.
        if self.ticks:
            self.mode = secrets.choice(["wait", "wait", "fake"])
            c.set_timer(0.75)
        else:
            self.green = time.monotonic()
            self.mode = "go"
            c.set_timer(3)
