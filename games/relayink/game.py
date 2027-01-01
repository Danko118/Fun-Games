from pydantic import Field
from app.game_api import GameData


def check(ok):
    if not ok:
        raise ValueError("Invalid move")


class Game:
    class Settings(GameData):
        seconds: int = Field(default=60, ge=15, le=180, title="Шаг / Step (s)")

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
        self.step = 0
        self.chains = [[] for _ in self.ids]
        self.sent = {}
        self.slide = -1
        c.set_timer(c.settings.seconds)

    def chain(self, p):
        return self.chains[(self.ids.index(p) - self.step) % len(self.ids)]

    def move(self, p, x, c):
        check(self.slide < 0 and p not in self.sent)
        if self.step % 2:
            check(isinstance(x, list) and 1 <= len(x) <= 100)
            total = 0
            for stroke in x:
                check(isinstance(stroke, list) and 2 <= len(stroke) <= 2048)
                total += len(stroke)
                check(total <= 4000)
                for pair in stroke:
                    check(isinstance(pair, list) and len(pair) == 2 and
                          all(type(v) in (float, int) and 0 <= v <= 1 for v in pair))
        else:
            check(isinstance(x, str) and 1 <= len(x.strip()) <= 100)
            x = x.strip()
        self.sent[p] = x
        self.points[p] += 1
        if len(self.sent) == len(self.ids):
            self.on_timeout(c)

    def on_timeout(self, c):
        self.phase += 1
        if self.slide < 0:
            for p in self.ids:
                self.chain(p).append([p, self.sent.get(p)])
            self.sent.clear()
            self.step += 1
            if self.step < len(self.ids):
                c.set_timer(c.settings.seconds)
                return
        self.slide += 1
        if self.slide == len(self.ids) ** 2:
            self.done = True
        else:
            c.set_timer(4)

    def personal(self, p, c):
        return {"sent": p in self.sent,
                "previous": self.chain(p)[-1][1] if self.step and self.slide < 0 else None}

    def state(self, c):
        state = {"count": len(self.sent), "step": self.step, "slide": self.slide}
        if self.slide >= 0 and not self.done:
            i, j = divmod(self.slide, len(self.ids))
            state.update(chain=i+1, page=j+1, entry=self.chains[i][j])
        return state
