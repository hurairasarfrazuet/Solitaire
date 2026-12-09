const onLandingPage = document.body.classList.contains("landing-page");
const onGamePage = document.body.classList.contains("game-page");

if (onLandingPage) {
    document.getElementById("new-game-button").addEventListener("click", async () => {
        await fetch("/api/new", {method: "POST"});
        window.location.href = "/game";
    });

    document.getElementById("resume-button").addEventListener("click", async () => {
        await fetch("/api/resume", {method: "POST"});
        window.location.href = "/game";
    });
}

if (onGamePage) {
    const stock = document.getElementById("stock");
    const waste = document.getElementById("waste");
    const tableau = document.getElementById("tableau");
    const foundationSlots = [...document.querySelectorAll(".foundation-slot")];
    let selected = null;

    function clearSelection() {
        selected = null;
        document.querySelectorAll(".playing-card.selected").forEach(card => {
            card.classList.remove("selected");
        });
    }

    function cardElement(card, offset = 0) {
        if (!card.faceUp) {
            const back = document.createElement("img");
            back.className = "playing-card face-down";
            back.src = "/resources/cards/card-back.jpg";
            back.alt = "Face-down card";
            back.draggable = false;
            back.style.top = `${offset}px`;
            return back;
        }

        const image = document.createElement("img");
        image.className = "playing-card";
        image.src = `/resources/cards/${card.image}`;
        image.alt = `${card.rank} of ${card.suit}`;
        image.draggable = false;
        image.style.top = `${offset}px`;
        return image;
    }

    async function api(path, options = {}) {
        const response = await fetch(path, options);
        if (!response.ok) throw new Error(`Request failed: ${response.status}`);
        return response.json();
    }

    async function refresh() {
        const state = await api("/api/state");
        render(state);
    }

    function render(state) {
        const winOverlay = document.getElementById("win-overlay");
        if (winOverlay) {
            winOverlay.hidden = !state.won;
        }
        stock.replaceChildren();
        if (state.stockCount > 0) {
            const back = document.createElement("img");
            back.src = "/resources/cards/card-back.jpg";
            back.alt = "Face-down card";
            stock.appendChild(back);
            stock.style.borderStyle = "solid";
        } else {
            stock.style.borderStyle = "dashed";
        }

        waste.replaceChildren();
        const visibleWaste = state.waste.slice(-3);
        visibleWaste.forEach((card, index) => {
            const element = cardElement(card);
            element.style.left = `${index * 8}px`;
            element.dataset.source = "W";
            element.dataset.count = "1";
            waste.appendChild(element);
        });

        foundationSlots.forEach((slot, index) => {
            slot.replaceChildren();
            const foundation = state.foundations[index];
            if (foundation.cards.length) {
                const card = foundation.cards[foundation.cards.length - 1];
                slot.appendChild(cardElement(card));
            } else {
                const suitSymbol = ["♠", "♥", "♦", "♣"][index];
                const symbol = document.createElement("span");
                symbol.setAttribute("aria-hidden", "true");
                symbol.textContent = suitSymbol;
                slot.appendChild(symbol);
            }
            slot.dataset.destination = foundation.name;
            slot.onclick = () => moveTo(foundation.name);
        });

        tableau.replaceChildren();
        state.tableau.forEach(pile => {
            const column = document.createElement("div");
            column.className = `tableau-column${pile.cards.length ? "" : " empty"}`;
            column.dataset.destination = pile.name;
            column.onclick = () => moveTo(pile.name);

            pile.cards.forEach((card, index) => {
                const element = cardElement(card, index * 30);
                element.onclick = async event => {
                    event.stopPropagation();
                    if (selected && selected.source !== pile.name) {
                        await moveTo(pile.name);
                        return;
                    }
                    if (!card.faceUp) return;
                    clearSelection();
                    selected = {
                        source: pile.name,
                        count: pile.cards.length - index
                    };
                    for (let cardIndex = index; cardIndex < pile.cards.length; cardIndex++) {
                        const current = column.children[cardIndex];
                        if (current) current.classList.add("selected");
                    }
                };
                column.appendChild(element);
            });
            tableau.appendChild(column);
        });
    }

    async function moveTo(destination) {
        if (!selected) return;
        const result = await api("/api/move", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                source: selected.source,
                destination,
                count: selected.count
            })
        });
        if (!result.success) return;
        clearSelection();
        render(result.state);
    }

    stock.addEventListener("click", async () => {
        const result = await api("/api/draw", {method: "POST"});
        clearSelection();
        render(result.state);
    });

    document.getElementById("undo-button").addEventListener("click", async () => {
        const result = await api("/api/undo", {method: "POST"});
        clearSelection();
        render(result.state);
    });

    document.getElementById("redo-button").addEventListener("click", async () => {
        const result = await api("/api/redo", {method: "POST"});
        clearSelection();
        render(result.state);
    });

    waste.addEventListener("click", event => {
        if (!event.target.classList.contains("playing-card")) return;
        clearSelection();
        selected = {source: "W", count: 1};
        event.target.classList.add("selected");
    });

    document.addEventListener("click", event => {
        if (selected && !event.target.closest(".playing-card")) {
            clearSelection();
        }
    });

    let elapsed = 0;
    let paused = false;
    const timer = document.getElementById("timer");
    const timerId = window.setInterval(() => {
        if (paused) return;
        elapsed++;
        const minutes = String(Math.floor(elapsed / 60)).padStart(2, "0");
        const seconds = String(elapsed % 60).padStart(2, "0");
        timer.textContent = `${minutes}:${seconds}`;
    }, 1000);

    const pauseOverlay = document.getElementById("pause-overlay");
    const quitOverlay = document.getElementById("quit-overlay");
    document.getElementById("pause-button").addEventListener("click", () => {
        paused = true;
        pauseOverlay.hidden = false;
    });
    document.getElementById("resume-button").addEventListener("click", () => {
        paused = false;
        pauseOverlay.hidden = true;
    });
    document.getElementById("quit-button").addEventListener("click", () => {
        paused = true;
        quitOverlay.hidden = false;
    });
    document.getElementById("cancel-quit").addEventListener("click", () => {
        paused = false;
        quitOverlay.hidden = true;
    });
    document.getElementById("confirm-quit").addEventListener("click", () => {
        window.clearInterval(timerId);
        window.location.href = "/";
    });

    document.getElementById("new-win-game").addEventListener("click", async () => {
        await api("/api/new", {method: "POST"});
        window.location.reload();
    });

    refresh();
}