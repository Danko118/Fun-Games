from typing import Annotated
import secrets
from pydantic import Field
from app.game_api import GameData


def check(ok):
    if not ok:
        raise ValueError("Invalid move")


Text = Annotated[str, Field(min_length=1, max_length=180)]
Pair = Annotated[list[Text], Field(min_length=2, max_length=2)]


class Game:
    class Settings(GameData):
        seconds: int = Field(default=120, ge=15, le=600, title="Обсуждение / Discussion (s)")

    class Environment(GameData):
        items: list[Pair] = Field(min_length=1)

    def start(self, c):
        self.ids = list(c.players)
        self.points = dict.fromkeys(self.ids, 0)
        self.phase = 0
        self.done = False
        self.begin(c)

    def public_state(self, c):
        return {**self.state(c), "phase_id": str(self.phase), "points": self.points}

    def private_state(self, player_id, c):
        return {**self.personal(player_id, c), "phase": str(self.phase)}

    def handle_action(self, player_id, payload, c):
        check(player_id in c.players and not self.done)
        self.move(player_id, payload.get("value"), c)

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
        self.spy = secrets.choice(self.ids)
        self.place = secrets.choice(c.environment.items)
        self.votes = {}
        self.mode = "talk"
        c.set_timer(c.settings.seconds)

    def personal(self, p, c):
        return {"secret": None if p == self.spy else self.place, "voted": p in self.votes}

    def move(self, p, x, c):
        check(self.mode == "vote" and p not in self.votes and x in self.ids and x != p)
        self.votes[p] = x
        if len(self.votes) == len(self.ids):
            self.on_timeout(c)

    def on_timeout(self, c):
        self.phase += 1
        if self.mode == "talk":
            self.mode = "vote"
            c.set_timer(40)
        elif self.mode == "vote":
            self.mode = "show"
            caught = list(self.votes.values()).count(self.spy) > len(self.ids) // 2
            for p in self.ids:
                self.points[p] = int((p != self.spy) == caught)
            c.set_timer(10)
        else:
            self.done = True

    def state(self, c):
        state = {"mode": self.mode, "count": len(self.votes)}
        if self.mode == "show":
            state.update(spy=self.spy, place=self.place)
        return state
