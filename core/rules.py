"""Klondike rules (pure checks, no game state):
1. Tableau: descending value, alternating color; only a King on an empty column.
2. Foundation: same suit as the pile, ascending from Ace to King.
3. Win: all four foundations hold 13 cards.
"""

ACE, KING = 1, 13
CARDS_PER_SUIT = 13
NUM_FOUNDATIONS = 4


class KlondikeRules:
    @staticmethod
    def can_place_on_tableau(card, top_card):
        """Can `card` go on a tableau column whose top card is `top_card` (None = empty)?"""
        if card is None:
            return False
        if top_card is None:
            return card.value == KING
        return card.color != top_card.color and card.value == top_card.value - 1

    @staticmethod
    def can_place_on_foundation(card, foundation):
        """Can `card` go on this FoundationPile (matching suit, next value up)?"""
        if card is None or card.suit != foundation.suit:
            return False
        top = foundation.top_card()
        return card.value == (ACE if top is None else top.value + 1)

    @staticmethod
    def is_valid_run(cards):
        """`cards` ordered bottom -> top: alternating color, each one lower."""
        return all(a.color != b.color and a.value == b.value + 1
                   for a, b in zip(cards, cards[1:]))

    @staticmethod
    def is_winning_condition_met(foundations):
        return (len(foundations) == NUM_FOUNDATIONS
                and all(len(f) == CARDS_PER_SUIT for f in foundations))
