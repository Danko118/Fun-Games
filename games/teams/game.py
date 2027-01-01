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


class Game:
    class Settings(GameData):
        count: int = Field(default=2, ge=2, le=16, title="Команды / Teams")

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
        self.shuffle(c)

    def shuffle(self, c):
        ids = shuffled(c.players)
        n = min(len(ids), c.settings.count)
        self.groups = [ids[i::n] for i in range(n)]
        self.phase += 1

    def move(self, p, x, c):
        check(x == "shuffle")
        self.shuffle(c)

    def on_player_event(self, pid, event, c):
        if event in ("left", "kicked"):
            self.shuffle(c)

    def state(self, c):
        return {"groups": self.groups}
