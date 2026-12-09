from dataclasses import dataclass

from .pile import Pile

MOVE = "move"        # cards moved between tableau / waste / foundation
DRAW = "draw"        # cards drawn from stock to waste
RECYCLE = "recycle"  # whole waste turned back into the stock


@dataclass
class Move:
    """A record of something that happened, used for undo/redo."""
    source: Pile
    destination: Pile
    count: int = 1
    flipped: bool = False     # did this move flip a card face-up in `source`?
    kind: str = MOVE
