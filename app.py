import json
import os
import random
import uuid
from datetime import datetime, timezone
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_from_directory, session

from core.game import Game


app = Flask(__name__, template_folder="ui", static_folder="ui")
app.config["SECRET_KEY"] = os.environ.get("SOLITAIRE_SECRET_KEY", "dev-only-change-me")

game_objects = {}
game_records = {}
DATA_FILE = Path(__file__).resolve().parent / "data" / "games.json"


def load_saved_games():
    if not DATA_FILE.exists():
        return {}
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return {}


def save_saved_games(saved_games):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = DATA_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(saved_games, indent=2), encoding="utf-8")
    temporary.replace(DATA_FILE)


def timestamp():
    return datetime.now(timezone.utc).isoformat()


def replay_game(record):
    game = Game(draw_count=record.get("draw_count", 1), seed=record["seed"])
    cursor = record.get("cursor", len(record.get("timeline", [])))
    for action in record.get("timeline", [])[:cursor]:
        if action["kind"] == "draw":
            game.draw_from_stock()
        elif action["kind"] == "move":
            game.move(action["source"], action["destination"], action.get("count", 1))
    return game


def persist_game(game_id):
    saved_games = load_saved_games()
    saved_games[game_id] = game_records[game_id]
    save_saved_games(saved_games)


def create_game():
    game_id = str(uuid.uuid4())
    seed = random.SystemRandom().randrange(1, 2 ** 32)
    game_objects[game_id] = Game(seed=seed)
    game_records[game_id] = {
        "id": game_id,
        "seed": seed,
        "draw_count": 1,
        "cursor": 0,
        "timeline": [],
        "updated_at": timestamp(),
    }
    persist_game(game_id)
    return game_id


def get_game():
    game_id = session.get("game_id")
    if not game_id or game_id not in game_objects:
        saved_games = load_saved_games()
        if saved_games:
            game_id = max(saved_games, key=lambda item: saved_games[item].get("updated_at", ""))
            record = saved_games[game_id]
            game_records[game_id] = record
            game_objects[game_id] = replay_game(record)
        else:
            game_id = create_game()
        session["game_id"] = game_id
    return game_objects[game_id]


def card_data(card):
    if card is None:
        return None
    rank = card.rank.lower()
    suit = f"{card.suit.lower()}s"
    return {
        "rank": card.rank,
        "suit": card.suit,
        "faceUp": card.is_face_up,
        "image": f"{rank}_of_{suit}.png",
    }


def pile_cards(pile):
    if hasattr(pile, "top_cards"):
        return [card_data(card) for card in (pile.top_cards(len(pile)) or [])]
    return [card_data(card) for card in pile.cards]


def serialize_game(game):
    waste_cards = [card_data(card) for card in game.waste.top_cards(len(game.waste)) or []]
    return {
        "stockCount": len(game.stock),
        "waste": waste_cards,
        "foundations": [
            {
                "name": pile.name,
                "suit": pile.suit,
                "cards": pile_cards(pile),
            }
            for pile in game.foundations
        ],
        "tableau": [
            {
                "name": pile.name,
                "cards": pile_cards(pile),
            }
            for pile in game.tableau
        ],
        "won": game.is_won(),
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/game")
def game_page():
    get_game()
    return render_template("game.html")


@app.route("/resources/cards/<path:filename>")
def card_resource(filename):
    return send_from_directory("resources/cards", filename)


@app.route("/api/state")
def state():
    return jsonify(serialize_game(get_game()))


@app.route("/api/new", methods=["POST"])
def new_game():
    game_id = create_game()
    session["game_id"] = game_id
    return jsonify({
        "game_id": game_id,
        "state": serialize_game(game_objects[game_id]),
    })


@app.route("/api/resume", methods=["POST"])
def resume():
    saved_games = load_saved_games()
    if not saved_games:
        game_id = create_game()
    else:
        game_id = max(saved_games, key=lambda item: saved_games[item].get("updated_at", ""))
        record = saved_games[game_id]
        game_records[game_id] = record
        game_objects[game_id] = replay_game(record)
    session["game_id"] = game_id
    record = game_records[game_id]
    return jsonify({
        "game_id": game_id,
        "moves": record["timeline"][:record["cursor"]],
        "state": serialize_game(game_objects[game_id]),
    })


@app.route("/api/draw", methods=["POST"])
def draw():
    game = get_game()
    success = game.draw_from_stock()
    if success:
        game_id = session["game_id"]
        record = game_records[game_id]
        record["timeline"] = record["timeline"][:record["cursor"]]
        record["timeline"].append({"kind": "draw"})
        record["cursor"] = len(record["timeline"])
        record["updated_at"] = timestamp()
        persist_game(game_id)
    return jsonify({"success": success, "state": serialize_game(game)})


@app.route("/api/move", methods=["POST"])
def move():
    data = request.get_json(silent=True) or {}
    source = data.get("source")
    destination = data.get("destination")
    count = data.get("count", 1)
    try:
        count = int(count)
    except (TypeError, ValueError):
        count = 1

    game = get_game()
    success = game.move(source, destination, count)
    if success:
        game_id = session["game_id"]
        record = game_records[game_id]
        record["timeline"] = record["timeline"][:record["cursor"]]
        record["timeline"].append({
            "kind": "move",
            "source": source,
            "destination": destination,
            "count": count,
        })
        record["cursor"] = len(record["timeline"])
        record["updated_at"] = timestamp()
        persist_game(game_id)
    return jsonify({"success": success, "state": serialize_game(game)})


@app.route("/api/undo", methods=["POST"])
def undo():
    game = get_game()
    success = game.undo()
    if success:
        game_id = session["game_id"]
        record = game_records[game_id]
        record["cursor"] = max(0, record["cursor"] - 1)
        record["updated_at"] = timestamp()
        persist_game(game_id)
    return jsonify({"success": success, "state": serialize_game(game)})


@app.route("/api/redo", methods=["POST"])
def redo():
    game = get_game()
    success = game.redo()
    if success:
        game_id = session["game_id"]
        record = game_records[game_id]
        record["cursor"] = min(len(record["timeline"]), record["cursor"] + 1)
        record["updated_at"] = timestamp()
        persist_game(game_id)
    return jsonify({"success": success, "state": serialize_game(game)})


@app.route("/api/hint")
def hint():
    game = get_game()
    move_hint = game.hint()
    if move_hint:
        source, destination, count = move_hint
        return jsonify({"hint": {"source": source, "destination": destination, "count": count}})
    return jsonify({"hint": None})


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
