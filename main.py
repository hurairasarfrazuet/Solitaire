"""Text interface for the Klondike game. Run:  python main.py"""
import sys

from core.game import Game

HELP = """Commands:
  d              draw from stock (recycles the waste when the stock is empty)
  m SRC DST [N]  move N cards (default 1), e.g.  m T3 T5 2   m W F1   m T1 F2
  u / r          undo / redo
  h              hint
  n              new game
  q              quit
Piles: T1-T7 tableau, F1-F4 foundations (Spade, Heart, Diamond, Club), W waste, S stock"""


def label(card):
    return card.short() if card.is_face_up else "##"


def render(game):
    waste = game.waste.top_cards(min(3, len(game.waste))) or []
    print(f"\nStock: {len(game.stock)} cards   Waste: "
          f"{' '.join(c.short() for c in waste) or '--'}")
    found = []
    for pile in game.foundations:
        top = pile.top_card()
        found.append(f"{pile.name}[{pile.suit}]: {top.short() if top else '--'}")
    print("Foundations:  " + "   ".join(found))
    print()
    for pile in game.tableau:
        cards = pile.top_cards(len(pile)) or []
        print(f"{pile.name}: " + (" ".join(label(c) for c in cards) or "(empty)"))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    game = Game()
    print(HELP)
    while True:
        render(game)
        if game.is_won():
            print("\nYou won! Alhamdulillah.")
            break
        try:
            parts = input("\n> ").strip().split()
        except EOFError:
            break
        if not parts:
            continue
        cmd = parts[0].lower()
        if cmd == "q":
            break
        elif cmd == "d":
            if not game.draw_from_stock():
                print("Nothing to draw.")
        elif cmd == "m" and len(parts) in (3, 4):
            try:
                count = int(parts[3]) if len(parts) == 4 else 1
            except ValueError:
                print("N must be a number.")
                continue
            if not game.move(parts[1], parts[2], count):
                print("Illegal move.")
        elif cmd == "u":
            if not game.undo():
                print("Nothing to undo.")
        elif cmd == "r":
            if not game.redo():
                print("Nothing to redo.")
        elif cmd == "h":
            hint = game.hint()
            if hint:
                src, dst, n = hint
                print(f"Hint: m {src} {dst} {n}")
            else:
                print("No tableau/foundation moves - try drawing (d).")
        elif cmd == "n":
            game.new_game()
        else:
            print(HELP)


if __name__ == "__main__":
    main()
