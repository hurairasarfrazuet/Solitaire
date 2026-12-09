import unittest

from core.deck import Deck


class DeckTests(unittest.TestCase):
    def test_deck_contains_all_52_unique_cards(self):
        deck = Deck()

        self.assertEqual(len(deck), 52)
        self.assertEqual(
            len({(card.suit, card.rank) for card in deck.cards}),
            52,
        )

    def test_draw_removes_the_top_card(self):
        deck = Deck()
        top_card = deck.cards.peek()

        self.assertIs(deck.draw(), top_card)
        self.assertEqual(len(deck), 51)


if __name__ == "__main__":
    unittest.main()