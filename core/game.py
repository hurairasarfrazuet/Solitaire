import random

from .card import SUITS
from .data_structures import Stack
from .deck import Deck
from .move import Move, MOVE, DRAW, RECYCLE
from .pile import FoundationPile, StockPile, Tableau, WastePile
from .rules import KlondikeRules


class Game:
    """Owns the piles and performs every move, so undo/redo has one place to hook in."""

    def __init__(self, draw_count=1, seed=None):
        if draw_count not in (1, 3):
            raise ValueError("draw_count must be 1 or 3")
        self.draw_count = draw_count
        self.seed = seed
        self.new_game()

    # ------------------------------------------------------------------ setup
    def new_game(self):
        deck = Deck(seed=self.seed)
        deck.build()

        self.tableau = [Tableau(column) for column in range(7)]
        self.stock = StockPile()
        self.waste = WastePile()
        self.foundations = [FoundationPile(suit, i) for i, suit in enumerate(SUITS)]

        # name -> pile (T1-T7, F1-F4, S, W) and card -> pile name
        self.piles = {p.name: p for p in
                      [*self.tableau, *self.foundations, self.stock, self.waste]}
        self.card_location = {}

        self.undo_stack = Stack()
        self.redo_stack = Stack()

        for column, pile in enumerate(self.tableau):
            for row in range(column + 1):
                card = deck.draw()
                if row == column:
                    card.flip_up()
                self._add(pile, card)

        while not deck.is_empty():
            self._add(self.stock, deck.draw())

    # ---------------------------------------------------------------- queries
    def is_won(self):
        return KlondikeRules.is_winning_condition_met(self.foundations)

    def locate(self, card):
        return self.card_location.get(card)

    def legal_moves(self):
        """All legal (source, destination, count) moves between piles, as names."""
        moves = []
        sources = [self.waste, *self.tableau, *self.foundations]
        destinations = [*self.foundations, *self.tableau]
        for source in sources:
            max_count = len(source) if isinstance(source, Tableau) else 1
            for destination in destinations:
                for count in range(1, max_count + 1):
                    if not self._is_legal(source, destination, count):
                        continue
                    # skip pointless "move a whole column onto an empty column"
                    if (isinstance(source, Tableau) and destination.is_empty()
                            and len(source) == count):
                        continue
                    moves.append((source.name, destination.name, count))
        return moves

    def hint(self):
        moves = self.legal_moves()
        return moves[0] if moves else None

    # ------------------------------------------------------------ player actions
    def draw_from_stock(self):
        """Draw 1 or 3 cards to the waste; when the stock is empty, recycle the waste."""
        if self.stock.is_empty():
            count = len(self.waste)
            if count == 0:
                return False
            self._recycle_waste()
            self._record(Move(self.waste, self.stock, count, kind=RECYCLE))
        else:
            count = self._draw_cards(self.draw_count)
            self._record(Move(self.stock, self.waste, count, kind=DRAW))
        return True

    def move(self, source, destination, count=1):
        """Move `count` cards; piles may be objects or names like 'T3', 'F1', 'W'."""
        source = self._resolve(source)
        destination = self._resolve(destination)
        if not self._is_legal(source, destination, count):
            return False
        self._transfer(source, destination, count)
        flipped = self._flip_exposed(source)
        self._record(Move(source, destination, count, flipped, MOVE))
        return True

    def undo(self):
        move = self.undo_stack.pop()
        if move is None:
            return False
        self._revert(move)
        self.redo_stack.push(move)
        return True

    def redo(self):
        move = self.redo_stack.pop()
        if move is None:
            return False
        self._apply(move)
        self.undo_stack.push(move)
        return True

    # ---------------------------------------------------------------- internals
    def _resolve(self, ref):
        if isinstance(ref, str):
            return self.piles.get(ref.upper())
        return ref

    def _add(self, pile, card):
        pile.add_card(card)
        self.card_location[card] = pile.name

    def _record(self, move):
        self.undo_stack.push(move)
        self.redo_stack = Stack()          # a new action invalidates redo

    def _is_legal(self, source, destination, count=1):
        if source is None or destination is None or source is destination:
            return False
        if isinstance(source, StockPile) or isinstance(destination, (StockPile, WastePile)):
            return False
        if not isinstance(source, Tableau) and count != 1:
            return False
        cards = source.top_cards(count)            # bottom -> top of the run
        if cards is None or not all(c.is_face_up for c in cards):
            return False
        if isinstance(destination, FoundationPile):
            return count == 1 and KlondikeRules.can_place_on_foundation(cards[0], destination)
        return (KlondikeRules.is_valid_run(cards)
                and KlondikeRules.can_place_on_tableau(cards[0], destination.top_card()))

    def _transfer(self, source, destination, count):
        """Move `count` cards keeping their order (reverse once, reverse again)."""
        temp = Stack()
        for _ in range(count):
            temp.push(source.remove_card())
        while not temp.is_empty():
            self._add(destination, temp.pop())

    @staticmethod
    def _flip_exposed(pile):
        top = pile.top_card()
        if top is not None and not top.is_face_up:
            top.flip_up()
            return True
        return False

    def _draw_cards(self, count):
        count = min(count, len(self.stock))
        for _ in range(count):
            card = self.stock.remove_card()
            card.flip_up()
            self._add(self.waste, card)
        return count

    def _recycle_waste(self):
        """Turn the waste over: the first card drawn originally is drawn first again."""
        temp = Stack()
        while not self.waste.is_empty():
            temp.push(self.waste.remove_card())
        while not temp.is_empty():
            card = temp.pop()
            card.flip_down()
            self._add(self.stock, card)

    def _apply(self, move):
        if move.kind == DRAW:
            self._draw_cards(move.count)
        elif move.kind == RECYCLE:
            self._recycle_waste()
        else:
            self._transfer(move.source, move.destination, move.count)
            self._flip_exposed(move.source)

    def _revert(self, move):
        if move.kind == DRAW:
            for _ in range(move.count):
                card = self.waste.remove_card()
                card.flip_down()
                self.stock.add_card_front(card)
                self.card_location[card] = self.stock.name
        elif move.kind == RECYCLE:
            for _ in range(move.count):
                card = self.stock.remove_card()
                card.flip_up()
                self._add(self.waste, card)
        else:
            if move.flipped:
                move.source.top_card().flip_down()
            self._transfer(move.destination, move.source, move.count)
