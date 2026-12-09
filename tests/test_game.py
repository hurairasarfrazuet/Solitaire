import random
import unittest

from card import Card, SEQ
from data_structures import Stack
from deck import Deck
from game import Game
from rules import KlondikeRules


def empty(game):
    """Remove every card so a test can build an exact position."""
    for pile in game.piles.values():
        while not pile.is_empty():
            pile.remove_card()
    game.undo_stack = Stack()
    game.redo_stack = Stack()


def card(suit, rank, up=True):
    c = Card(suit, rank)
    if up:
        c.flip_up()
    return c


def snapshot(game):
    return {name: [(c.short(), c.state) for c in pile.cards]
            for name, pile in game.piles.items()}


def bottom_to_top(pile):
    return [c.short() for c in (pile.top_cards(len(pile)) or [])]


class DeckAndDealTests(unittest.TestCase):
    def test_deck_has_52_unique_cards_and_a_jack(self):
        deck = Deck()
        self.assertEqual(len(deck), 52)
        self.assertEqual(len({(c.suit, c.rank) for c in deck.cards}), 52)
        self.assertIn('Jack', SEQ)
        self.assertNotIn('Joker', SEQ)

    def test_deal(self):
        game = Game(seed=1)
        for i, pile in enumerate(game.tableau):
            self.assertEqual(len(pile), i + 1)
            cards = pile.top_cards(len(pile))
            self.assertTrue(cards[-1].is_face_up)
            self.assertFalse(any(c.is_face_up for c in cards[:-1]))
        self.assertEqual(len(game.stock), 24)
        self.assertEqual(len(game.waste), 0)
        self.assertTrue(all(len(f) == 0 for f in game.foundations))
        self.assertEqual(len(game.card_location), 52)


class RuleTests(unittest.TestCase):
    def test_empty_column_takes_only_kings(self):
        self.assertTrue(KlondikeRules.can_place_on_tableau(card('Heart', 'King'), None))
        self.assertFalse(KlondikeRules.can_place_on_tableau(card('Heart', 'Queen'), None))

    def test_alternating_descending(self):
        black8 = card('Spade', '8')
        self.assertTrue(KlondikeRules.can_place_on_tableau(card('Heart', '7'), black8))
        self.assertFalse(KlondikeRules.can_place_on_tableau(card('Club', '7'), black8))
        self.assertFalse(KlondikeRules.can_place_on_tableau(card('Heart', '6'), black8))

    def test_foundation_needs_matching_suit(self):
        game = Game(seed=1)
        spade_f, heart_f = game.foundations[0], game.foundations[1]
        ace_h = card('Heart', 'Ace')
        self.assertFalse(KlondikeRules.can_place_on_foundation(ace_h, spade_f))
        self.assertTrue(KlondikeRules.can_place_on_foundation(ace_h, heart_f))
        self.assertFalse(KlondikeRules.can_place_on_foundation(card('Heart', '2'), heart_f))

    def test_empty_foundation_list_is_not_a_win(self):
        self.assertFalse(KlondikeRules.is_winning_condition_met([]))

    def test_win(self):
        game = Game(seed=1)
        self.assertFalse(game.is_won())
        empty(game)
        for pile in game.foundations:
            for rank in SEQ:
                pile.add_card(card(pile.suit, rank))
        self.assertTrue(game.is_won())


class MoveTests(unittest.TestCase):
    def setUp(self):
        self.g = Game(seed=1)
        empty(self.g)
        self.t = {p.name: p for p in self.g.tableau}

    def test_run_keeps_its_order(self):
        self.t['T1'].add_card(card('Spade', '8'))
        self.t['T2'].add_card(card('Heart', '7'))
        self.t['T2'].add_card(card('Club', '6'))
        self.assertTrue(self.g.move('T2', 'T1', 2))
        self.assertEqual(bottom_to_top(self.t['T1']), ['8♠', '7♥', '6♣'])

    def test_flip_after_tableau_move(self):
        hidden = card('Diamond', '3', up=False)
        self.t['T1'].add_card(card('Spade', '8'))
        self.t['T2'].add_card(hidden)
        self.t['T2'].add_card(card('Heart', '7'))
        self.assertTrue(self.g.move('T2', 'T1'))
        self.assertTrue(hidden.is_face_up)

    def test_flip_after_tableau_to_foundation(self):
        hidden = card('Diamond', '3', up=False)
        self.t['T1'].add_card(hidden)
        self.t['T1'].add_card(card('Spade', 'Ace'))
        self.assertTrue(self.g.move('T1', 'F1'))
        self.assertTrue(hidden.is_face_up)

    def test_foundation_suit_enforced(self):
        self.t['T1'].add_card(card('Heart', 'Ace'))
        self.assertFalse(self.g.move('T1', 'F1'))   # F1 = Spade
        self.assertTrue(self.g.move('T1', 'F2'))    # F2 = Heart

    def test_king_to_empty_column_only(self):
        self.t['T1'].add_card(card('Heart', 'King'))
        self.t['T2'].add_card(card('Spade', 'Queen'))
        self.assertFalse(self.g.move('T2', 'T3'))
        self.t['T3'].add_card(card('Club', '9'))
        self.t['T3'].remove_card()
        self.assertTrue(self.g.move('T1', 'T4'))

    def test_face_down_cards_cannot_move(self):
        self.t['T1'].add_card(card('Spade', '8'))
        self.t['T2'].add_card(card('Heart', '7', up=False))
        self.assertFalse(self.g.move('T2', 'T1'))

    def test_waste_card_can_join_a_run_later(self):
        self.t['T1'].add_card(card('Heart', '7'))
        self.t['T2'].add_card(card('Spade', '8'))
        self.g.stock.add_card(card('Club', '6', up=False))
        self.g.draw_from_stock()
        self.assertTrue(self.g.move('W', 'T1'))
        self.assertTrue(self.g.move('T1', 'T2', 2))
        self.assertEqual(bottom_to_top(self.t['T2']), ['8♠', '7♥', '6♣'])

    def test_foundation_to_tableau(self):
        self.g.foundations[1].add_card(card('Heart', 'Ace'))
        self.g.foundations[1].add_card(card('Heart', '2'))
        self.t['T1'].add_card(card('Spade', '3'))
        self.assertTrue(self.g.move('F2', 'T1'))

    def test_illegal_requests(self):
        self.t['T1'].add_card(card('Spade', '8'))
        self.assertFalse(self.g.move('T1', 'T1'))
        self.assertFalse(self.g.move('T1', 'T2', 0))
        self.assertFalse(self.g.move('T1', 'T2', 5))
        self.assertFalse(self.g.move('T1', 'S'))
        self.assertFalse(self.g.move('S', 'T1'))
        self.assertFalse(self.g.move('T1', 'ZZ'))


class StockTests(unittest.TestCase):
    def setUp(self):
        self.g = Game(seed=1)
        empty(self.g)
        self.cards = [card('Spade', r, up=False) for r in ('2', '3', '4')]
        for c in self.cards:
            self.g.stock.add_card(c)

    def test_draw_then_recycle_keeps_order(self):
        for _ in range(3):
            self.assertTrue(self.g.draw_from_stock())
        self.assertEqual(self.g.waste.top_card(), self.cards[2])
        self.assertTrue(self.g.stock.is_empty())
        self.assertTrue(self.g.draw_from_stock())          # recycle
        self.assertTrue(self.g.waste.is_empty())
        self.assertFalse(any(c.is_face_up for c in self.cards))
        self.g.draw_from_stock()
        self.assertEqual(self.g.waste.top_card(), self.cards[0])

    def test_draw_three(self):
        g = Game(draw_count=3, seed=1)
        empty(g)
        for c in self.cards:
            g.stock.add_card(c)
        g.draw_from_stock()
        self.assertEqual(len(g.waste), 3)
        self.assertEqual(g.waste.top_card(), self.cards[2])

    def test_nothing_to_draw(self):
        empty(self.g)
        self.assertFalse(self.g.draw_from_stock())


class UndoRedoTests(unittest.TestCase):
    def setUp(self):
        self.g = Game(seed=1)
        empty(self.g)

    def test_undo_redo_move_with_flip(self):
        hidden = card('Diamond', '3', up=False)
        self.g.tableau[0].add_card(card('Spade', '8'))
        self.g.tableau[1].add_card(hidden)
        self.g.tableau[1].add_card(card('Heart', '7'))
        self.g.tableau[1].add_card(card('Club', '6'))
        before = snapshot(self.g)
        self.assertTrue(self.g.move('T2', 'T1', 2))
        after = snapshot(self.g)
        self.assertTrue(self.g.undo())
        self.assertEqual(snapshot(self.g), before)
        self.assertFalse(hidden.is_face_up)
        self.assertTrue(self.g.redo())
        self.assertEqual(snapshot(self.g), after)

    def test_undo_draw_and_recycle(self):
        for r in ('2', '3', '4'):
            self.g.stock.add_card(card('Spade', r, up=False))
        start = snapshot(self.g)
        for _ in range(4):                  # 3 draws + 1 recycle
            self.g.draw_from_stock()
        for _ in range(4):
            self.assertTrue(self.g.undo())
        self.assertEqual(snapshot(self.g), start)

    def test_new_action_clears_redo(self):
        self.g.tableau[0].add_card(card('Spade', 'Ace'))
        self.g.move('T1', 'F1')
        self.g.undo()
        self.g.stock.add_card(card('Club', '5', up=False))
        self.g.draw_from_stock()
        self.assertFalse(self.g.redo())

    def test_nothing_to_undo_or_redo(self):
        self.assertFalse(self.g.undo())
        self.assertFalse(self.g.redo())


class HintTests(unittest.TestCase):
    def test_hint_finds_move(self):
        g = Game(seed=1)
        empty(g)
        g.tableau[0].add_card(card('Spade', '8'))
        g.tableau[1].add_card(card('Heart', '7'))
        self.assertEqual(g.hint(), ('T2', 'T1', 1))
        empty(g)
        self.assertIsNone(g.hint())


class FuzzTests(unittest.TestCase):
    def test_random_play_keeps_invariants_and_undo_restores_start(self):
        rng = random.Random(7)
        for seed in range(6):
            g = Game(draw_count=rng.choice([1, 3]), seed=seed)
            start = snapshot(g)
            for _ in range(400):
                legal = g.legal_moves()
                r = rng.random()
                if legal and r < 0.6:
                    s, d, n = rng.choice(legal)
                    self.assertTrue(g.move(s, d, n))
                elif r < 0.85:
                    g.draw_from_stock()
                elif r < 0.95:
                    g.undo()
                else:
                    g.redo()
                total = sum(len(p) for p in g.piles.values())
                self.assertEqual(total, 52)
                self.assertEqual(len(g.card_location), 52)
            while g.undo():
                pass
            self.assertEqual(snapshot(g), start)


if __name__ == "__main__":
    unittest.main()
