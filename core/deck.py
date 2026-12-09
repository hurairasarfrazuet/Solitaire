import random

from .card import Card, SUITS, SEQ


class Deck:
    """The 52 cards, stored in a list before shuffling and dealing."""

    def __init__(self, seed=None):
        self.seed = seed
        self.cards = [Card(suit, rank) for suit in SUITS for rank in SEQ]

    def shuffle(self):
        if self.seed is None:
            random.shuffle(self.cards)
        else:
            random.Random(self.seed).shuffle(self.cards)

    def build(self):
        """Create a fresh 52-card deck and shuffle it."""
        self.cards = [Card(suit, rank) for suit in SUITS for rank in SEQ]
        self.shuffle()

    def draw(self):
        return self.cards.pop() if self.cards else None

    def is_empty(self):
        return not self.cards

    def __len__(self):
        return len(self.cards)
