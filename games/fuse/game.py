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
Pair = Annotated[list[Text], Field(min_length=2, max_length=2)]


class Game:
    class Settings(GameData):
        lives: int = Field(default=2, ge=1, le=5, title="Жизни / Lives")

    class Environment(GameData):
        items: list[Pair] = Field(min_length=1)

    def start(self, c):
        self.ids = list(c.players)
        self.points = dict.fromkeys(self.ids, 0)
        self.phase = 0
        self.done = False
        self.begin(c)

    def personal(self, pid, c):
        return {}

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
        self.life = dict.fromkeys(self.ids, c.settings.lives)
        self.blast = None
        self.turn = secrets.choice(self.ids)
        self.questions = shuffled(c.environment.items)
        self.tick = 0
        self.reset(c)

    def reset(self, c):
        self.left = 9 + secrets.randbelow(17)
        self.blast = None
        self.phase += 1
        c.set_timer(1)

    def advance(self):
        i = self.ids.index(self.turn)
        self.turn = next(p for p in self.ids[i+1:] + self.ids[:i+1] if self.life[p])
        self.tick += 1
        self.phase += 1

    def move(self, p, x, c):
        check(p == self.turn and x == "pass" and not self.blast)
        self.advance()

    def on_timeout(self, c):
        if self.blast:
            self.advance()
            self.reset(c)
            return
        self.left -= 1
        if self.left:
            c.set_timer(1)
            return
        self.blast = self.turn
        self.life[self.turn] -= 1
        self.phase += 1
        alive = [p for p in self.ids if self.life[p]]
        if len(alive) == 1:
            self.points[alive[0]] = 1
            self.done = True
        else:
            c.set_timer(3)

    def state(self, c):
        return {"turn": self.turn, "life": self.life, "blast": self.blast,
                "question": self.questions[self.tick % len(self.questions)]}
