(function () {
  "use strict";

  /* ==========================================================
     Konstanta
     ========================================================== */

  const RANK_LABELS = {
    14: "A", 13: "K", 12: "Q", 11: "J",
    10: "10", 9: "9", 8: "8", 7: "7", 6: "6",
    5: "5", 4: "4", 3: "3", 2: "2",
  };

  const RANK_TO_NUM = { A: 14, K: 13, Q: 12, J: 11 };

  const RANK_FILE_NAMES = {
    14: "ace", 13: "king", 12: "queen", 11: "jack",
  };

  const SUIT_NORMALIZE = {
    s: "spades", h: "hearts", d: "diamonds", c: "clubs",
    spades: "spades", spade: "spades",
    hearts: "hearts", heart: "hearts",
    diamonds: "diamonds", diamond: "diamonds",
    clubs: "clubs", club: "clubs",
  };

  const SUIT_SYMBOLS = {
    spades: "♠", hearts: "♥", diamonds: "♦", clubs: "♣",
  };

  const SUIT_LABELS = {
    spades: "Sekop", hearts: "Hati", diamonds: "Wajik", clubs: "Keriting",
  };

  const STAGE_LABELS = {
    pre_flop: "Pra-Flop", flop: "Flop", turn: "Turn",
    river: "River", showdown: "Pertunjukan",
  };

  const ERROR_MESSAGES = {
    AUTHENTICATION_REQUIRED: "Silakan masuk untuk bermain.",
    STAGE_CONFLICT: "Tahap berubah. Keadaan meja disegarkan, coba lagi.",
    GAME_ALREADY_COMPLETED: "Permainan ini sudah selesai.",
    GAME_NOT_FOUND: "Permainan tidak ditemukan.",
    VALIDATION_ERROR: "Permintaan tidak valid.",
    FORBIDDEN: "Akses ditolak.",
    INTERNAL_ERROR: "Terjadi kesalahan server.",
  };

  const REQUEST_TIMEOUT_MS = 15000;

  /* ==========================================================
     Elemen DOM
     ========================================================== */

  const container = document.getElementById("poker-table");
  if (!container) return;

  const ids = {
    continueBtn: "continue-btn",
    loadingEl: "loading-indicator",
    errorEl: "error-banner",
    stageBadge: "stage-badge",
    playerCardsEl: "player-cards",
    cpuCardsEl: "cpu-cards",
    communityCardsEl: "community-cards",
    showdownPanel: "showdown-panel",
    winnerText: "winner-text",
    scoreDeltaText: "score-delta-text",
    playerHandLabel: "player-hand-label",
    cpuHandLabel: "cpu-hand-label",
  };

  const els = {};
  const missing = [];
  Object.keys(ids).forEach((key) => {
    els[key] = document.getElementById(ids[key]);
    if (!els[key]) missing.push(ids[key]);
  });

  if (missing.length) {
    console.error("Meja poker: elemen tidak ditemukan:", missing.join(", "));
    return;
  }

  const {
    continueBtn, loadingEl, errorEl, stageBadge,
    playerCardsEl, cpuCardsEl, communityCardsEl,
    showdownPanel, winnerText, scoreDeltaText,
    playerHandLabel, cpuHandLabel,
  } = els;

  errorEl.setAttribute("role", "alert");
  stageBadge.setAttribute("aria-live", "polite");

  /* ==========================================================
     Konfigurasi dari data-attribute
     ========================================================== */

  const cleanTemplateValue = (val) => val || "";
  const advanceUrl = cleanTemplateValue(container.dataset.advanceUrl);
  const sessionId = cleanTemplateValue(container.dataset.sessionId);
  const detailUrl = advanceUrl.replace(/\/advance\/?$/, "/");
  const cardsImgBase = cleanTemplateValue(container.dataset.cardsImgBase) || "/static/images/cards/";

  let isSubmitting = false;
  let currentStage = "";

  /* ==========================================================
     Utilitas
     ========================================================== */

  function getCsrfToken() {
    const cookie = document.cookie
      .split("; ")
      .find((row) => row.startsWith("csrftoken="));
    if (cookie) return decodeURIComponent(cookie.slice("csrftoken=".length));
    const input = document.querySelector("[name=csrfmiddlewaretoken]");
    return input ? input.value : "";
  }

  function setError(message) {
    errorEl.textContent = message || "";
    errorEl.classList.toggle("hidden", !message);
  }

  function setLoading(loading) {
    isSubmitting = loading;
    continueBtn.disabled =
      loading || !advanceUrl || continueBtn.dataset.finished === "true";
    continueBtn.setAttribute("aria-busy", String(loading));
    loadingEl.classList.toggle("hidden", !loading);
  }

  function setLabel(el, text) {
    el.textContent = text || "";
    el.classList.toggle("hidden", !text);
  }

  function createEl(tag, className, text) {
    const el = document.createElement(tag);
    if (className) el.className = className;
    if (text !== undefined) el.textContent = text;
    return el;
  }

  /* ==========================================================
     Render kartu
     ========================================================== */

  function createCorner(position, rankText, suitSymbol) {
    const corner = createEl("div", `card-corner ${position}`);
    corner.appendChild(createEl("span", "corner-rank", rankText));
    corner.appendChild(createEl("span", "corner-suit", suitSymbol));
    return corner;
  }

  function createCardBack() {
    const el = createEl("div", "playing-card card-back");
    el.setAttribute("aria-label", "Kartu tertutup");
    el.appendChild(createEl("div", "card-back-pattern"));
    return el;
  }

  function createCardArt(el, { rankName, suitKey, rankText, suitLabel }) {
    const base = cardsImgBase.replace(/\/?$/, "/");
    const wrapper = createEl("div", "card-center-art");
    const img = createEl("img", "card-art-img");
    img.src = `${base}${rankName}.${suitKey}.jpeg`;
    img.alt = `${rankText} dari ${suitLabel}`;

    img.addEventListener(
      "error",
      () => {
        el.classList.remove("has-full-art");
        wrapper.replaceChildren(
          createEl("div", "card-center-suit", SUIT_SYMBOLS[suitKey] || "")
        );
      },
      { once: true }
    );

    wrapper.appendChild(img);
    return wrapper;
  }

  function renderCard(card, forceFaceDown = false) {
    const isHidden = Boolean(
      forceFaceDown || card.face_down || !card.rank || !card.suit
    );
    if (isHidden) return createCardBack();

    const rawRank = String(card.rank).toUpperCase();
    const rankNum = RANK_TO_NUM[rawRank] || Number(card.rank);
    const rankText = RANK_LABELS[rankNum] || rawRank;
    const suitRaw = String(card.suit).toLowerCase();
    const suitKey = SUIT_NORMALIZE[suitRaw] || "";
    const suitSymbol = SUIT_SYMBOLS[suitKey] || "";
    const suitLabel = SUIT_LABELS[suitKey] || suitKey;
    const isRed = suitKey === "hearts" || suitKey === "diamonds";
    const rankName = RANK_FILE_NAMES[rankNum];
    const hasCustomArt = Boolean(rankName && suitKey);

    const classes = ["playing-card", isRed ? "suit-red" : "suit-black"];
    if (rankNum in RANK_LABELS) classes.push(`rank-${rankNum}`);
    if (hasCustomArt) classes.push("has-full-art");

    const el = createEl("div", classes.join(" "));
    el.setAttribute("aria-label", `${rankText} dari ${suitLabel}`);
    el.appendChild(createCorner("top-left", rankText, suitSymbol));
    el.appendChild(createCorner("bottom-right", rankText, suitSymbol));

    if (hasCustomArt) {
      el.appendChild(
        createCardArt(el, { rankName, suitKey, rankText, suitLabel })
      );
    } else {
      el.appendChild(createEl("div", "card-center-suit", suitSymbol));
    }
    return el;
  }

  function renderCardRow(targetEl, cards, forceFaceDown = false) {
    const fragment = document.createDocumentFragment();
    (cards || []).forEach((card) => {
      fragment.appendChild(renderCard(card || {}, forceFaceDown));
    });
    targetEl.replaceChildren(fragment);
  }

  /* ==========================================================
     Render state permainan
     ========================================================== */

  function renderShowdown(state) {
    const result = state.result || {};
    continueBtn.dataset.finished = "true";
    continueBtn.disabled = true;
    continueBtn.classList.add("hidden");

    winnerText.textContent = result.winner_label || result.outcome || "";
    scoreDeltaText.textContent =
      typeof result.points_earned === "number"
        ? `Skor: +${result.points_earned}`
        : "";
    setLabel(
      playerHandLabel,
      result.player_hand?.display_name
        ? `Kombinasi: ${result.player_hand.display_name}`
        : ""
    );
    setLabel(
      cpuHandLabel,
      result.cpu_hand?.display_name
        ? `Kombinasi CPU: ${result.cpu_hand.display_name}`
        : ""
    );
    showdownPanel.classList.remove("hidden");
  }

  function renderInProgress() {
    continueBtn.dataset.finished = "false";
    continueBtn.disabled = !advanceUrl;
    continueBtn.textContent = "Lanjut";
    continueBtn.classList.remove("hidden");
    showdownPanel.classList.add("hidden");
    playerHandLabel.classList.add("hidden");
    cpuHandLabel.classList.add("hidden");
  }

  function renderState(state) {
    const stage = state.stage || "";
    currentStage = stage;
    const isShowdown = Boolean(state.is_showdown || stage === "showdown");
    const label = state.stage_label || STAGE_LABELS[stage] || stage;

    stageBadge.textContent = label ? `Tahap: ${label}` : "Tahap: -";
    renderCardRow(playerCardsEl, state.player_cards, false);
    // Sebelum Showdown API tidak mengirim cpu_cards. Tampilkan dua kartu
    // tertutup agar kursi CPU tetap terlihat tanpa membocorkan isinya.
    const cpuCards = isShowdown
      ? state.cpu_cards
      : [{ face_down: true }, { face_down: true }];
    renderCardRow(cpuCardsEl, cpuCards, false);
    renderCardRow(communityCardsEl, state.community_cards, false);

    if (isShowdown) renderShowdown(state);
    else renderInProgress();
  }

  /* ==========================================================
     Request ke backend
     ========================================================== */

  async function refreshState() {
    if (!detailUrl) return null;
    const response = await fetch(detailUrl, { credentials: "same-origin" });
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) throw payload.error || {};
    return payload.data;
  }

  async function handleContinue() {
    if (isSubmitting || continueBtn.dataset.finished === "true") return;
    if (!advanceUrl) {
      setError("Endpoint permainan belum dikonfigurasi.");
      return;
    }

    setError("");
    setLoading(true);
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

    try {
      const response = await fetch(advanceUrl, {
        method: "POST",
        credentials: "same-origin",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCsrfToken(),
          "X-Requested-With": "XMLHttpRequest",
        },
        body: JSON.stringify({
          session_id: sessionId,
          expected_stage: currentStage,
        }),
        signal: controller.signal,
      });

      const payload = await response.json().catch(() => ({}));
      if (!response.ok) {
        const error = payload.error || {};
        if (error.code === "STAGE_CONFLICT") {
          const fresh = await refreshState();
          if (fresh) renderState(fresh);
        }
        throw error;
      }
      renderState(payload.data);
    } catch (err) {
      if (err && err.name === "AbortError") {
        setError("Permintaan terlalu lama. Silakan coba lagi.");
      } else {
        setError(
          ERROR_MESSAGES[err && err.code] ||
            (err && err.message) ||
            "Terjadi kesalahan jaringan."
        );
      }
    } finally {
      clearTimeout(timeoutId);
      setLoading(false);
    }
  }

  /* ==========================================================
     Inisialisasi
     ========================================================== */

  function readInitialState() {
    const node = document.getElementById("poker-initial-state");
    if (!node) return null;
    try {
      const parsed = JSON.parse(node.textContent);
      return parsed && typeof parsed === "object" && Object.keys(parsed).length
        ? parsed
        : null;
    } catch (_) {
      return null;
    }
  }

  continueBtn.addEventListener("click", handleContinue);
  const initial = readInitialState();
  if (initial) renderState(initial);
  else if (detailUrl) {
    refreshState().then(renderState).catch(() => setError("Gagal memuat keadaan meja."));
  }
})();
