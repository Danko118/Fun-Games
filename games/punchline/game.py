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
        rounds: int = Field(default=5, ge=1, le=16, title="Раунды / Rounds")

    class Environment(GameData):
        items: list[Pair] = Field(min_length=1)
        answers: list[Pair] = Field(min_length=5)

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
        self.prompts = shuffled(c.environment.items)
        self.round = 0
        self.deal(c)

    def deal(self, c):
        self.judge = self.ids[self.round % len(self.ids)]
        self.hands = {p: shuffled(c.environment.answers)[:5] for p in self.ids if p != self.judge}
        self.played = {}
        self.order = []
        self.winner = None
        self.mode = "play"
        c.set_timer(60)

    def move(self, p, x, c):
        if self.mode == "play":
            check(p in self.hands and p not in self.played)
            if isinstance(x, str):
                text = " ".join(x.split())
                check(1 <= len(text) <= 180 and any(ch.isprintable() and not ch.isspace() for ch in text))
                # Keep the same bilingual shape as a card for every viewer.
                self.played[p] = [text, text]
            else:
                check(type(x) is int and 0 <= x < len(self.hands[p]))
                self.played[p] = self.hands[p][x]
            if len(self.played) == len(self.hands):
                self.on_timeout(c)
        else:
            check(type(x) is int)
            check(self.mode == "judge" and p == self.judge and 0 <= x < len(self.order))
            self.winner = self.order[x]
            self.points[self.winner] += 1
            self.reveal(c)

    def reveal(self, c):
        self.phase += 1
        self.mode = "show"
        c.set_timer(6)

    def on_timeout(self, c):
        self.phase += 1
        if self.mode == "play" and self.played:
            self.order = shuffled(self.played)
            self.mode = "judge"
            c.set_timer(40)
        elif self.mode == "show":
            self.round += 1
            if self.round >= c.settings.rounds:
                self.done = True
            else:
                self.deal(c)
        else:
            self.reveal(c)

    def state(self, c):
        return {"mode": self.mode, "judge": self.judge, "winner": self.winner,
                "round": self.round + 1, "count": len(self.played),
                "prompt": self.prompts[self.round % len(self.prompts)],
                "choices": [self.played[p] for p in self.order],
                "answer": self.played.get(self.winner)}

    def personal(self, p, c):
        return {"hand": self.hands.get(p, []) if p not in self.played else []}
