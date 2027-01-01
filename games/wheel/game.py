import secrets
from pydantic import Field
from app.game_api import GameData


def check(ok):
    if not ok:
        raise ValueError("Invalid move")


class Game:
    class Settings(GameData):
        custom: bool = Field(default=False, title="Свои варианты / Custom entries")

    def start(self, c):
        self.phase = 0
        self.begin(c)

    def personal(self, pid, c):
        return {}

    def public_state(self, c):
        return {**self.state(c), "phase_id": str(self.phase)}

    def private_state(self, player_id, c):
        return {**self.personal(player_id, c), "phase": str(self.phase)}

    def handle_action(self, player_id, payload, c):
        check(player_id in c.players)
        self.move(player_id, payload.get("value"), c)

    def stop(self, c):
        pass

    def begin(self, c):
        self.entries = []
        self.index = None

    def move(self, p, x, c):
        if c.settings.custom:
            check(isinstance(x, list) and 2 <= len(x) <= 32)
            check(all(isinstance(s, str) and 1 <= len(s.strip()) <= 40 for s in x))
            self.entries = [s.strip() for s in x]
        else:
            check(x == "spin")
            self.entries = [v.display_name for v in c.players.values()]
        self.index = secrets.randbelow(len(self.entries))
        self.phase += 1

    def state(self, c):
        return {"custom": c.settings.custom, "entries": self.entries, "index": self.index}
