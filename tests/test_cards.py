import random
import unittest
from pathlib import Path
from types import SimpleNamespace

from app.games import GameRegistry
from app.models import StartGameRequest
from games.poker.game import best, split_pots
from games.durak.game import beats, THROW_IN, TRANSFER


class CardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = GameRegistry(Path(__file__).resolve().parents[1] / "games")
        cls.registry.load_all()

    def start(self, key, size=4, **settings):
        plugin = self.registry.plugins[key]
        _, options, _ = plugin.configure(StartGameRequest(settings=settings))
        self.c = SimpleNamespace(players=dict.fromkeys("abcdef"[:size]), settings=options,
                                 set_timer=lambda seconds: None)
        self.g = plugin.game_class()
        self.g.start(self.c)
        return self.g

    def move(self, move, **kw):
        self.g.handle_action(self.g.actor, dict(move=move, **kw), self.c)

    def test_combinations(self):
        def score(*values):
            return best([v + "-" + r for v, r in zip(
                ["clubs", "hearts", "diamonds", "spades", "hearts", "clubs", "diamonds"], values)])
        self.assertEqual(score("a","2","3","4","5","7","j"), (4,5))
        self.assertEqual(score("k","k","a","a","a","k","7"), (6,14,13))
        self.assertEqual(score("a","a","k","k","q","q","2"), (2,14,13,12))
        self.assertEqual(score("q","q","q","q","3","8","a"), (7,12,14))
        self.assertEqual(best(["clubs-"+r for r in ("10","j","q","k","a","2","3")]), (8,14))
        self.assertGreater(score("q","q","7","9","2","10","3"),score("q","q","7","9","2","8","3"))

    def test_side_pots_folded_money_and_refund(self):
        result, pots = split_pots(dict(a=20,b=60,c=120,d=60),
                                  dict(a=(5,), b=(4,), c=(1,)), "abcd")
        self.assertEqual(result, dict(a=80,b=120,c=60,d=0))
        self.assertEqual([p["amount"] for p in pots], [80,120])
        result, _ = split_pots(dict(a=5,b=5,c=5), dict(a=(2,),b=(2,)), "bca")
        self.assertEqual(result, dict(a=7,b=8,c=0))

    def test_heads_up(self):
        g = self.start("poker", 2, hands=1)
        self.assertEqual(g.button, g.small)
        self.assertEqual(g.actor, g.small)
        self.assertRaises(ValueError, g.handle_action, g.big, {"move":"call"}, self.c)
        self.assertRaises(ValueError, self.move, "raise", to=19)
        self.assertRaises(ValueError, self.move, "raise", to=501)
        self.move("call")
        self.move("call")
        self.assertEqual(g.actor, g.big)
        self.assertEqual(len(g.board), 3)
        self.assertEqual(g.show, {})
        self.move("fold")
        self.assertEqual(g.stack[g.small], 510)
        self.assertEqual(g.show, {})
        g.on_timeout(self.c)
        self.assertEqual(g.get_results(self.c)["winners"], [g.small])

    def test_short_raise(self):
        g = self.start("poker", 3)
        first = g.actor
        self.move("raise", to=40)
        g.stack[g.actor] = 45
        self.move("raise", to=50)
        self.move("call")
        self.assertEqual(g.actor, first)
        self.assertIsNone(g.limits(first)["minimum"])
        self.assertRaises(ValueError, self.move, "raise", to=100)
        self.move("call")
        self.assertEqual(g.street, 1)

    def test_poker_simulations(self):
        rng = random.Random(735)
        for size in range(2, 7):
            for _ in range(8):
                g = self.start("poker", size, hands=10, chips=100)
                for _ in range(1200):
                    if g.done:
                        break
                    if g.actor is None:
                        self.assertEqual(sum(g.stack.values()), 100*size)
                        self.assertTrue(set(g.show) <= set(g.live))
                        g.on_timeout(self.c)
                        continue
                    self.assertEqual(sum(g.stack.values())+sum(g.paid.values()), 100*size)
                    opt = g.limits(g.actor)
                    if opt["minimum"] and rng.random() < 0.32:
                        self.move("raise", to=rng.randint(opt["minimum"], opt["maximum"]))
                    elif rng.random() < 0.15:
                        self.move("fold")
                    else:
                        self.move("call")
                self.assertTrue(g.done)

    def test_durak_settings(self):
        for size in ("36", "52"):
            for variant in (THROW_IN, TRANSFER):
                g = self.start("durak", 6, variant=variant, deck_size=size)
                cards = sum(g.hands.values(), []) + g.deck
                self.assertEqual(len(set(cards)), int(size))
                self.assertEqual(len(g.deck), int(size) - 36)
                self.assertEqual("clubs-2" in cards, size == "52")
                self.assertEqual(g.public_state(self.c)["transfer"], variant == TRANSFER)
                self.assertTrue(beats("clubs-3", "clubs-2", "diamonds"))
        g = self.start("durak")
        self.assertEqual(g.size, 36)
        self.assertFalse(g.transfer)
        g.hands[g.attacker] = ["clubs-6"]
        g.hands[g.defender] = ["hearts-6"]
        self.move("play", card="clubs-6")
        self.assertRaises(ValueError, self.move, "transfer", card="hearts-6")

    def test_chain_transfer_and_cover(self):
        g = self.start("durak", variant=TRANSFER, deck_size="52")
        a, b, d, e = g.cycle(g.attacker)
        g.trump = "spades"
        g.hands = {a:["clubs-2","hearts-k"], b:["spades-2","hearts-5"],
                   d:["diamonds-2","diamonds-4"], e:["clubs-3","spades-3","diamonds-3","hearts-2"]}
        self.move("play", card="clubs-2")
        self.assertIn("spades-2", g.legal(b))
        self.assertEqual(g.transfer_options(b), (d, ["spades-2"]))
        self.assertNotIn("transfers", g.public_state(self.c))
        self.assertRaises(ValueError, self.move, "transfer", card="hearts-5")
        self.move("transfer", card="spades-2")
        self.assertEqual(g.limit, 2)
        self.move("transfer", card="diamonds-2")
        self.assertEqual((g.attacker, g.actor, g.limit), (d, e, 4))
        g.hands[a] += ["hearts-4","hearts-8","hearts-9"]
        self.move("play", card="clubs-3")
        self.assertRaises(ValueError, self.move, "transfer", card="hearts-2")
        self.assertEqual(g.public_state(self.c)["target"], 1)
        self.move("play", card="spades-3")
        self.move("play", card="diamonds-3")
        self.assertEqual(g.mode, "throw")
        self.assertTrue(all(len(pair) == 2 for pair in g.table))
        while g.mode == "throw":
            self.move("pass")
        g.on_timeout(self.c)
        self.assertEqual(g.attacker, e)

    def test_transfer_capacity_and_take(self):
        g = self.start("durak", 2, variant=TRANSFER)
        a,b = g.actor,g.defender
        g.hands = {a:["clubs-8","clubs-q"], b:["hearts-8","spades-k"]}
        self.move("play", card="clubs-8")
        self.assertRaises(ValueError,self.move,"transfer",card="hearts-8")
        g.hands[a].append("clubs-9")
        self.move("transfer",card="hearts-8")
        self.assertEqual(g.actor,a)
        self.move("take")
        self.assertEqual(g.mode,"taken")
        g.on_timeout(self.c)
        self.assertTrue({"clubs-8","hearts-8"} <= set(g.hands[a]))
        self.assertEqual(g.actor,b)

    def test_trumps(self):
        self.assertTrue(beats("clubs-6", "hearts-a", "clubs"))
        self.assertTrue(beats("hearts-a", "hearts-k", "clubs"))
        self.assertFalse(beats("hearts-a", "clubs-6", "clubs"))
        self.assertFalse(beats("hearts-a", "diamonds-6", "clubs"))

    def test_throw_in_and_take(self):
        g = self.start("durak", 3)
        a,b,d = g.cycle(g.actor)
        g.trump = "spades"
        g.hands = {a:["clubs-6","hearts-10"], b:["clubs-7","clubs-q","hearts-6"], d:["clubs-a","diamonds-7"]}
        self.move("play", card="clubs-6")
        self.assertRaises(ValueError, self.move, "play", card="hearts-6")
        self.move("play", card="clubs-7")
        self.assertRaises(ValueError, self.move, "play", card="hearts-10")
        self.move("pass")
        self.move("play", card="diamonds-7")
        self.move("take")
        self.move("pass")
        self.move("pass")
        self.assertEqual(g.mode, "taken")
        g.on_timeout(self.c)
        self.assertEqual(g.actor, d)
        self.assertTrue({"clubs-6","clubs-7","diamonds-7"} <= set(g.hands[b]))

    def test_successful_defense_and_draw(self):
        g = self.start("durak", 2)
        a,b = g.actor, g.defender
        g.deck = []
        g.hands = {a:["clubs-6"], b:["clubs-7"]}
        self.move("play", card="clubs-6")
        self.move("play", card="clubs-7")
        g.on_timeout(self.c)
        self.assertEqual(g.mode,"end")
        g.on_timeout(self.c)
        self.assertEqual(g.get_results(self.c)["winners"], [])

    def test_durak_simulations(self):
        from itertools import product
        for size, variant, deck in product(range(2, 7), (THROW_IN, TRANSFER), ("36", "52")):
            g = self.start("durak", size, first_five=True, variant=variant, deck_size=deck)
            self.assertEqual(g.limit, 5)
            previous = int(deck)
            for _ in range(4000):
                if g.done:
                    break
                cards = g.deck + sum(g.hands.values(), []) + sum(g.table, [])
                self.assertLessEqual(len(cards), previous)
                self.assertEqual(len(cards), len(set(cards)))
                self.assertLessEqual(len(g.table), g.limit)
                previous = len(cards)
                _, transfers = g.transfer_options(g.actor)
                if transfers:
                    self.move("transfer", card=transfers[0])
                elif g.actor is not None and g.legal(g.actor):
                    self.move("play", card=g.legal(g.actor)[0])
                else:
                    g.on_timeout(self.c)
            self.assertTrue(g.done)
