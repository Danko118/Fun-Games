import unittest
from pathlib import Path
from types import SimpleNamespace

from app.game_api import GameResult
from app.games import GameRegistry
from app.models import StartGameRequest


class Pack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = GameRegistry(Path(__file__).resolve().parents[1] / "games")
        cls.registry.load_all()

    def start(self, key, size=4, environment_id=None, **settings):
        plugin = self.registry.plugins[key]
        _, options, env = plugin.configure(StartGameRequest(settings=settings, environment_id=environment_id))
        self.ids = list("abcdefghijklmnopqrstuvwxyz")[:size]
        self.ctx = SimpleNamespace(
            players={p: SimpleNamespace(display_name=p) for p in self.ids},
            settings=options, environment=env, set_timer=lambda s: setattr(self, "seconds", s))
        self.game = plugin.game_class()
        self.game.start(self.ctx)
        return self.game

    def act(self, p, x):
        self.game.handle_action(p, {"value": x}, self.ctx)

    def advance(self):
        self.game.on_timeout(self.ctx)

    def state(self):
        return self.game.public_state(self.ctx)

    def result(self):
        value = GameResult.model_validate(self.game.get_results(self.ctx))
        self.assertEqual(set(value.points), set(self.ctx.players))
        return value

    def test_optional_environments(self):
        for key in ("crown", "punchline"):
            regular = self.registry.plugins[key]
            self.assertNotIn(key + "_18", self.registry.plugins)
            self.assertEqual(regular.configure(StartGameRequest())[0], "party")
            self.assertTrue(regular.environments["after_dark"][0].name.startswith("18+ "))
            self.start(key, environment_id="after_dark", rounds=1)
            data = self.ctx.environment
            for field, rows in data.model_dump().items():
                original = getattr(regular.environments["party"][1], field)
                self.assertEqual(len(rows), 64 if field == "answers" else 32)
                for col in zip(*rows):
                    self.assertEqual(len(set(col)), len(rows))
                self.assertFalse(any(row in original for row in rows))
            if key == "punchline":
                self.assertTrue(all(a.count("___") == 1 for row in data.items for a in row))
                self.act("b", "Custom answer")
                self.act("c", 1)
                self.act("d", 0)
                self.act("a", self.state()["choices"].index(["Custom answer"] * 2))
            else:
                for voter, target in zip("abcd", "babb"):
                    self.act(voter, target)
            self.advance()
            self.assertEqual(self.result().winners, ["b"])

    def test_decoy(self):
        g = self.start("decoy", rounds=1)
        self.assertNotIn("outsider", self.state())
        self.assertNotEqual(g.odd, g.common)
        self.assertRaises(ValueError, self.act, "a", "b")
        self.advance()
        for p in self.ids:
            if p != g.outsider:
                self.act(p, g.outsider)
        self.advance()
        self.assertTrue(self.state()["caught"])
        self.advance()
        self.assertNotIn(g.outsider, self.result().winners)

    def test_predict_tie(self):
        self.start("fork", rounds=1)
        self.assertRaises(ValueError, self.act, "a", [1, False])
        self.act("a", [0, 2])
        self.assertRaises(ValueError, self.act, "a", [1, 0])
        self.act("b", [0, 0])
        self.act("c", [1, 1])
        self.assertNotIn("tally", self.state())
        self.act("d", [1, 0])
        self.assertEqual(self.state()["tally"], [2, 2])
        self.advance()
        self.assertEqual(self.result().winners, ["a"])

    def test_never_anonymity(self):
        self.start("never", rounds=2)
        self.act("a", "my question")
        for p, answer in zip(self.ids, [0, 2, 1, 1]):
            self.act(p, answer)
        self.assertNotIn("names", self.state())
        self.assertEqual(self.state()["tally"], [1, 2])
        self.advance()
        self.assertEqual(self.state()["question"], ["my question"] * 2)
        self.advance()
        self.advance()
        self.assertEqual(self.result().winners, [])
        self.start("never", reveal=True)
        self.act("a", 0)
        self.act("b", 2)
        self.advance()
        self.assertEqual(self.state()["names"], {"a": 0})

    def test_who_said_it(self):
        g = self.start("whosaid", rounds=1)
        self.assertRaises(ValueError, self.act, "a", "   ")
        for p in self.ids:
            self.act(p, "reply " + p)
        for author in g.order:
            self.assertNotIn("author", self.state())
            for p in self.ids:
                self.act(p, author)
            self.assertEqual(self.state()["author"], author)
            self.advance()
        self.assertEqual(self.result().points, dict.fromkeys(self.ids, 3))

    def test_describe(self):
        g = self.start("describe", rounds=1)
        for p in g.order:
            self.act(p, "start")
            other = next(q for q in self.ids if p != q)
            self.assertNotIn("word", self.state())
            self.assertNotIn("word", g.private_state(other, self.ctx))
            self.assertRaises(ValueError, self.act, other, "hit")
            self.act(p, "hit")
            self.act(p, "skip")
            self.advance()
            self.advance()
        self.assertEqual(self.result().points, dict.fromkeys(self.ids, 2))

    def test_reflex(self):
        g = self.start("reflex", rounds=1)
        self.act("a", "hold")
        self.act("a", "release")
        self.assertRaises(ValueError, self.act, "a", "hold")
        for p in "bcd":
            self.act(p, "hold")
        for _ in range(10):
            if g.mode == "go":
                break
            self.advance()
        for p in "cdb":
            self.act(p, "release")
        self.assertEqual(self.state()["early"], ["a"])
        self.advance()
        self.assertEqual(self.result().winners, ["c"])

    def test_dare(self):
        g = self.start("dare", rounds=1)
        actor = g.actor
        self.act(actor, "truth")
        self.act(actor, "done")
        self.assertRaises(ValueError, self.act, actor, True)
        for p in g.order[1:]:
            self.act(p, True)
        self.advance()
        for p in g.order[1:]:
            self.act(p, "pass")
            self.advance()
        self.assertEqual(self.result().winners, [actor])

    def test_shelter(self):
        g = self.start("shelter")
        self.assertEqual(len(g.private_state("a", self.ctx)["profile"]), 6)
        for i, target in enumerate("ab"):
            for p in g.alive.copy():
                self.act(p, i)
            self.assertNotIn("profile", self.state())
            self.advance()
            self.assertRaises(ValueError, self.act, target, target)
            for p in g.alive.copy():
                self.act(p, target if p != target else "d")
            self.assertNotIn(target, self.state()["alive"])
            self.advance()
        self.assertEqual(self.result().winners, ["c", "d"])

    def test_second_pack_timeouts(self):
        for key in ("decoy", "fork", "never", "whosaid", "describe", "reflex", "dare", "shelter"):
            plugin = self.registry.plugins[key]
            self.assertEqual(len(plugin.environments), {"reflex": 0, "shelter": 1}.get(key, 2))
            for env in list(plugin.environments) or [None]:
                g = self.start(key, environment_id=env)
                for _ in range(100):
                    self.state()
                    if g.done:
                        break
                    self.advance()
                self.result()

    def test_inventory(self):
        self.assertEqual(len(self.registry.plugins), 18)
        for key, plugin in self.registry.plugins.items():
            self.assertIn("assets/cover.svg", plugin.files)
            self.assertTrue(plugin.rules)
            self.start(key)
            self.assertTrue(self.state()["phase_id"])
            self.assertRaises(ValueError, self.act, "outsider", 1)

    def test_pass_and_blast(self):
        game = self.start("fuse", 2, lives=1)
        p = game.turn
        self.assertNotIn("left", self.state())
        self.act(p, "pass")
        self.assertRaises(ValueError, self.act, p, "pass")
        while not game.done:
            self.advance()
        self.assertEqual(self.result().winners, [p])

    def test_secret_and_vote(self):
        g = self.start("spy")
        self.assertNotIn("place", self.state())
        self.assertEqual(sum(not g.private_state(p, self.ctx)["secret"] for p in self.ids), 1)
        self.assertRaises(ValueError, self.act, "a", "b")
        self.advance()
        self.assertRaises(ValueError, self.act, "a", "a")
        for p in self.ids:
            if p != g.spy:
                self.act(p, g.spy)
        self.advance()
        self.assertEqual(self.state()["spy"], g.spy)
        self.advance()
        self.assertNotIn(g.spy, self.result().winners)

    def test_cards(self):
        g = self.start("punchline", rounds=2)
        self.assertRaises(ValueError, self.act, "a", 0)
        self.assertRaises(ValueError, self.act, "b", True)
        for p in "bcd":
            self.assertFalse(self.state()["choices"])
            self.act(p, 0)
        self.assertNotIn("order", self.state())
        self.assertRaises(ValueError, self.act, "c", 1)
        winner = g.order[1]
        self.act("a", 1)
        self.advance()
        self.assertEqual(g.judge, "b")
        self.advance()
        self.advance()
        self.assertEqual(self.result().winners, [winner])

    def test_custom_answer(self):
        g = self.start("punchline", rounds=1)
        for invalid in ("", "   ", "a" * 181, ["a"], None, True):
            self.assertRaises(ValueError, self.act, "b", invalid)
        self.assertRaises(ValueError, self.act, "a", "Judge")
        self.act("b", "  свой  ответ  ")
        self.assertEqual(self.state()["choices"], [])
        self.assertEqual(g.private_state("b", self.ctx)["hand"], [])
        self.assertRaises(ValueError, self.act, "b", 0)
        self.act("c", 1)
        self.act("d", "a" * 180)
        idx = self.state()["choices"].index(["свой ответ"] * 2)
        self.assertIsNone(self.state()["winner"])
        self.assertRaises(ValueError, self.act, "a", "0")
        self.act("a", idx)
        self.advance()
        self.assertEqual(self.result().winners, ["b"])

    def test_chain(self):
        g = self.start("relayink")
        line = [[[0, 0], [1, 1]]]
        for p in self.ids:
            self.act(p, p)
        self.assertEqual(g.private_state("a", self.ctx)["previous"], "d")
        self.assertRaises(ValueError, self.act, "b", [[[0, 0], [2, 1]]])
        for step in (1, 2, 3):
            self.assertNotIn("entry", self.state())
            for p in self.ids:
                self.act(p, line if step % 2 else p)
        for i in range(16):
            p, content = self.state()["entry"]
            self.assertEqual(p, self.ids[(i // 4 + i % 4) % 4])
            self.assertEqual(content, line if i % 2 else p)
            self.advance()
        self.assertEqual(self.result().points, dict.fromkeys(self.ids, 4))

    def test_crown_tie(self):
        self.start("crown", rounds=1)
        self.act("a", "c")
        self.assertRaises(ValueError, self.act, "a", "d")
        self.act("b", "d")
        self.assertNotIn("votes", self.state())
        self.advance()
        self.advance()
        self.assertEqual(self.result().winners, ["c", "d"])

    def test_dice(self):
        self.start("fun_dice", count=12)
        self.act("a", "roll")
        self.assertEqual(len(self.state()["values"]), 12)
        self.assertTrue(all(1 <= n <= 6 for n in self.state()["values"]))

    def test_custom_wheel(self):
        self.start("wheel", custom=True)
        for invalid in ([" "], ["a", ""], ["x"] * 33):
            self.assertRaises(ValueError, self.act, "b", invalid)
        self.act("a", ["yes", "no"])
        self.assertIn(self.state()["index"], [0, 1])

    def test_teams(self):
        self.start("teams", 11, count=3)
        self.act("a", "shuffle")
        groups = self.state()["groups"]
        self.assertEqual(sorted(map(len, groups)), [3, 4, 4])
        self.assertCountEqual(sum(groups, []), self.ids)

    def test_timeout_and_exit(self):
        for key in ("fuse", "spy", "punchline", "relayink", "crown"):
            g = self.start(key)
            for _ in range(500):
                if g.done:
                    break
                self.advance()
            self.result()
            g = self.start(key)
            self.ctx.players.pop("b")
            g.on_player_event("b", "kicked", self.ctx)
            self.result()
