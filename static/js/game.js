(() => {
    "use strict";

    const root = document.getElementById("game-app");
    if (!root) return;

    const ZERO_ID = "00000000-0000-0000-0000-000000000000";
    const STAGES = ["pre_flop", "flop", "turn", "river", "showdown"];
    const SUIT_SYMBOL = { C: "♣", D: "♦", H: "♥", S: "♠" };
    const SUIT_NAME = { C: "Keriting", D: "Wajik", H: "Hati", S: "Sekop" };
    const STAGE_LABEL = {
        pre_flop: "Pra-Flop",
        flop: "Flop",
        turn: "Turn",
        river: "River",
        showdown: "Pertunjukan",
    };
    const RED_SUITS = ["D", "H"];
    const MESSAGES = {
        AUTHENTICATION_REQUIRED: "Silakan masuk untuk bermain.",
        STAGE_CONFLICT: "Tahap berubah. Keadaan meja disegarkan, coba lagi.",
        GAME_ALREADY_COMPLETED: "Permainan ini sudah selesai.",
        GAME_NOT_FOUND: "Permainan tidak ditemukan.",
        VALIDATION_ERROR: "Permintaan tidak valid.",
        FORBIDDEN: "Akses ditolak.",
        INTERNAL_ERROR: "Terjadi kesalahan server.",
    };

    const els = {
        status: document.getElementById("game-status"),
        statusText: document.getElementById("game-status-text"),
        stageTrack: document.getElementById("stage-track"),
        playerCards: document.getElementById("player-cards"),
        cpuCards: document.getElementById("cpu-cards"),
        communityCards: document.getElementById("community-cards"),
        playerHand: document.getElementById("player-hand"),
        cpuHand: document.getElementById("cpu-hand"),
        result: document.getElementById("result"),
        resultTitle: document.getElementById("result-title"),
        resultDetail: document.getElementById("result-detail"),
        error: document.getElementById("game-error"),
        advance: document.getElementById("advance-button"),
        newGame: document.getElementById("new-game-button"),
    };

    const csrfToken = () => {
        const match = document.cookie.match(/(?:^|;\s*)csrftoken=([^;]*)/);
        return match ? decodeURIComponent(match[1]) : "";
    };

    const detailUrl = (id) => root.dataset.detailUrl.replace(ZERO_ID, id);
    const advanceUrl = (id) => `${detailUrl(id)}advance/`;

    let state = null;
    let busy = false;

    function setStatus(text, tone = "") {
        els.statusText.textContent = text;
        els.status.className = `status${tone ? ` status--${tone}` : ""}`;
    }

    function showError(message) {
        els.error.textContent = message;
        els.error.hidden = !message;
    }

    function makeCard(card, hidden = false) {
        const el = document.createElement("div");
        if (hidden) {
            el.className = "playing-card playing-card--back";
            el.setAttribute("role", "img");
            el.setAttribute("aria-label", "Kartu CPU tersembunyi");
            return el;
        }
        el.className = "playing-card";
        if (RED_SUITS.includes(card.suit)) el.classList.add("playing-card--red");
        el.setAttribute("role", "img");
        el.setAttribute("aria-label", `${card.rank} dari ${SUIT_NAME[card.suit] || card.suit}`);

        const rank = document.createElement("span");
        rank.className = "playing-card__rank";
        rank.textContent = card.rank;
        const suit = document.createElement("span");
        suit.className = "playing-card__suit";
        suit.setAttribute("aria-hidden", "true");
        suit.textContent = SUIT_SYMBOL[card.suit] || card.suit;
        el.append(rank, suit);
        return el;
    }

    function renderCards(target, cards, slots = 0) {
        target.replaceChildren();
        (cards || []).forEach((card) => target.append(makeCard(card)));
        for (let i = (cards || []).length; i < slots; i += 1) {
            const slot = document.createElement("div");
            slot.className = "card-slot";
            slot.setAttribute("aria-hidden", "true");
            target.append(slot);
        }
    }

    function renderStages(stage) {
        const index = STAGES.indexOf(stage);
        els.stageTrack.querySelectorAll("[data-stage]").forEach((item) => {
            const at = STAGES.indexOf(item.dataset.stage);
            item.classList.toggle("is-done", at < index);
            item.classList.toggle("is-current", at === index);
            if (at === index) item.setAttribute("aria-current", "step");
            else item.removeAttribute("aria-current");
        });
    }

    function render(data) {
        state = data;
        const finished = data.status === "completed";

        renderCards(els.playerCards, data.player_cards, 2);
        renderCards(els.communityCards, data.community_cards, 5);
        if (finished) renderCards(els.cpuCards, data.cpu_cards, 2);
        else els.cpuCards.replaceChildren(makeCard(null, true), makeCard(null, true));
        renderStages(data.stage);

        els.playerHand.textContent = "";
        els.cpuHand.textContent = "";
        els.result.hidden = true;

        if (finished && data.result) {
            const result = data.result;
            els.playerHand.textContent = result.player_hand?.display_name || "";
            els.cpuHand.textContent = result.cpu_hand?.display_name || "";
            els.resultTitle.textContent = result.winner_label || result.winner || "";
            els.resultDetail.textContent = `Kamu: ${els.playerHand.textContent} · CPU: ${els.cpuHand.textContent}`;
            els.result.hidden = false;
        }

        els.advance.hidden = finished;
        els.advance.disabled = finished || busy;
        els.advance.textContent = data.next_stage
            ? `Lanjut ke ${STAGE_LABEL[data.next_stage] || data.next_stage}`
            : "Lanjut";
        setStatus(
            finished ? "Permainan selesai" : `Tahap: ${data.stage_label || data.stage}`,
            finished ? "success" : "",
        );
    }

    async function request(url, options = {}) {
        const response = await fetch(url, {
            credentials: "same-origin",
            ...options,
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": csrfToken(),
                ...(options.headers || {}),
            },
        });
        let payload = {};
        try {
            payload = await response.json();
        } catch (_) {
            // Biarkan error ditangani lewat status di bawah.
        }
        if (!response.ok) {
            const error = payload.error || {};
            const failure = new Error(error.message || `HTTP ${response.status}`);
            failure.code = error.code || "";
            failure.status = response.status;
            throw failure;
        }
        return payload.data;
    }

    function withBusy(task) {
        if (busy) return;
        busy = true;
        showError("");
        setStatus("Memproses...");
        els.advance.disabled = true;
        els.newGame.disabled = true;
        Promise.resolve(task())
            .catch((exc) => {
                if (exc.code === "STAGE_CONFLICT" && state) {
                    showError(MESSAGES[exc.code]);
                    return request(detailUrl(state.id))
                        .then(render)
                        .catch((retry) => showError(MESSAGES[retry.code] || retry.message));
                }
                showError(MESSAGES[exc.code] || exc.message);
                setStatus(statusTextForState(), "error");
            })
            .finally(() => {
                busy = false;
                els.newGame.disabled = false;
                if (state) render(state);
            });
    }

    function statusTextForState() {
        if (!state) return "Menyiapkan meja...";
        return state.status === "completed"
            ? "Permainan selesai"
            : `Tahap: ${state.stage_label || state.stage}`;
    }

    function startGame() {
        withBusy(() => request(root.dataset.listUrl, { method: "POST", body: "{}" }).then(render));
    }

    function advanceGame() {
        if (!state) return;
        withBusy(() => request(advanceUrl(state.id), {
            method: "POST",
            body: JSON.stringify({ expected_stage: state.stage }),
        }).then(render));
    }

    els.advance.addEventListener("click", advanceGame);
    els.newGame.addEventListener("click", startGame);
    startGame();
})();
