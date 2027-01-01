from typing import Annotated
import secrets
from pydantic import Field
from app.game_api import GameData


def check(ok):
    if not ok:
        raise ValueError("Invalid move")


def shuffled(items):
    items = list(items)
    secrets.SystemRandom().shuffle(items)
    return items


Text = Annotated[str, Field(min_length=1, max_length=180)]
Pair = Annotated[list[Text], Field(min_length=4, max_length=4)]


class Game:
    class Settings(GameData):
        rounds: int = Field(default=5, ge=1, le=10, title="Раунды / Rounds")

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
        self.questions = shuffled(c.environment.items)
        self.round = 0
        self.titles = []
        self.votes = {}
        self.showing = False
        c.set_timer(40)

    def move(self, p, x, c):
        check(not self.showing and p not in self.votes and x in self.ids and p != x)
        self.votes[p] = x
        if len(self.votes) == len(self.ids):
            self.on_timeout(c)

    def on_timeout(self, c):
        self.phase += 1
        if self.showing:
            self.round += 1
            if self.round == c.settings.rounds:
                self.done = True
                return
            self.votes.clear()
            self.showing = False
            c.set_timer(40)
            return
        votes = list(self.votes.values())
        top = max(map(votes.count, self.ids))
        winners = [p for p in self.ids if top and votes.count(p) == top]
        for p in winners:
            self.points[p] += 1
        self.titles.append([self.question(), winners])
        self.showing = True
        c.set_timer(10 if self.round + 1 == c.settings.rounds else 5)

    def question(self):
        return self.questions[self.round % len(self.questions)]

    def state(self, c):
        return {"question": self.question(), "titles": self.titles, "show": self.showing,
                "round": self.round + 1, "count": len(self.votes)}

    def personal(self, p, c):
        return {"voted": p in self.votes}
