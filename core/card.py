"""Card model for Klondike Solitaire."""

SUITS = {'Spade': 0, 'Heart': 1, 'Diamond': 2, 'Club': 3}
SEQ = {'Ace': 1, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7,
       '8': 8, '9': 9, '10': 10, 'Jack': 11, 'Queen': 12, 'King': 13}
STATE = {'face-down': 0, 'face-up': 1}

SUIT_SYMBOLS = {'Spade': '♠', 'Heart': '♥', 'Diamond': '♦', 'Club': '♣'}
RANK_LABELS = {'Ace': 'A', 'Jack': 'J', 'Queen': 'Q', 'King': 'K'}


class Card:
    def __init__(self, suit, rank):
        if suit not in SUITS:
            raise ValueError(f"Unknown suit: {suit}")
        if rank not in SEQ:
            raise ValueError(f"Unknown rank: {rank}")
        self.suit = suit                  # 'Heart'
        self.rank = rank                  # 'King'
        self.value = SEQ[rank]            # 13  (used by all rule checks)
        self.color = 'red' if suit in ('Heart', 'Diamond') else 'black'
        self.state = STATE['face-down']
        self.image = f"{rank}_of_{suit}s.png"
        self.back = "card-back.jpg"

    @property
    def is_face_up(self):
        return self.state == STATE['face-up']

    def flip_up(self):
        self.state = STATE['face-up']

    def flip_down(self):
        self.state = STATE['face-down']

    def short(self):
        """Compact label such as 'K♠' or '10♥'."""
        return f"{RANK_LABELS.get(self.rank, self.rank)}{SUIT_SYMBOLS[self.suit]}"

    def __str__(self):
        side = 'up' if self.is_face_up else 'down'
        return f"{self.rank} of {self.suit} ({self.color}), face {side}"

    def __repr__(self):
        return f"Card({self.suit!r}, {self.rank!r})"
