from itertools import islice

from .data_structures import Stack, Queue


class Pile:
    """A stack of cards. Names: T1-T7 tableau, F1-F4 foundations, S stock, W waste."""

    def __init__(self, name):
        self.name = name
        self.cards = Stack()

    def add_card(self, card):
        self.cards.push(card)

    def remove_card(self):
        return self.cards.pop()

    def top_card(self):
        return self.cards.peek()

    def is_empty(self):
        return self.cards.is_empty()

    def top_cards(self, count):
        """Top `count` cards listed bottom -> top, or None if count is invalid.

        Only for Stack-based piles (not the stock).
        """
        if count <= 0 or count > len(self):
            return None
        cards = list(islice(self.cards, count))   # a Stack iterates top first
        cards.reverse()
        return cards

    def __len__(self):
        return len(self.cards)


class FoundationPile(Pile):
    def __init__(self, suit, index):
        super().__init__(f"F{index + 1}")
        self.suit = suit


class StockPile(Pile):
    """Draw pile managed as a Queue (FIFO)."""

    def __init__(self):
        super().__init__("S")
        self.cards = Queue()

    def add_card(self, card):
        self.cards.enqueue(card)

    def add_card_front(self, card):
        self.cards.enqueue_front(card)

    def remove_card(self):
        return self.cards.dequeue()

    def top_card(self):
        return self.cards.peek()


class WastePile(Pile):
    def __init__(self):
        super().__init__("W")


class Tableau(Pile):
    def __init__(self, column):
        super().__init__(f"T{column + 1}")
        self.column = column
