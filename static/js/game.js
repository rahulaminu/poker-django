(function () {
  "use strict";

  /* ==========================================================
     Konstanta
     ========================================================== */

  const RANK_LABELS = {
    14: "A",
    13: "K",
    12: "Q",
    11: "J",
    10: "10",
    9: "9",
    8: "8",
    7: "7",
    6: "6",
    5: "5",
    4: "4",
    3: "3",
    2: "2",
  };

  const RANK_TO_NUM = { A: 14, K: 13, Q: 12, J: 11 };

  // Hanya kartu bergambar (A, K, Q, J) yang punya art khusus
  const RANK_FILE_NAMES = {
    14: "ace",
    13: "king",
    12: "queen",
    11: "jack",
  };

  const SUIT_NORMALIZE = {
    spades: "spades",
    spade: "spades",
    hearts: "hearts",
    heart: "hearts",
    diamonds: "diamonds",
    diamond: "diamonds",
    clubs: "clubs",
    club: "clubs",
  };

  const SUIT_SYMBOLS = {
    spades: "♠",
    hearts: "♥",
    diamonds: "♦",
    clubs: "♣",
  };

  const REQUEST_TIMEOUT_MS = 15000;

  // Fixture tampilan statis sebelum backend terhubung
  const PREVIEW_FIXTURE = {
    stage: "Pre-Flop",
    player_cards: [
      { rank: 14, suit: "spades" },
      { rank: 13, suit: "hearts" },
    ],
    cpu_cards: [{ face_down: true }, { face_down: true }],
    community_cards: [],
    is_showdown: false,
  };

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
    console.error("Poker table: elemen berikut tidak ditemukan:", missing.join(", "));
    return;
  }

  const {
    continueBtn,
    loadingEl,
    errorEl,
    stageBadge,
    playerCardsEl,
    cpuCardsEl,
    communityCardsEl,
    showdownPanel,
    winnerText,
    scoreDeltaText,
    playerHandLabel,
    cpuHandLabel,
  } = els;

  // Pembaca status untuk screen reader
  errorEl.setAttribute("role", "alert");
  stageBadge.setAttribute("aria-live", "polite");

  /* ==========================================================
     Konfigurasi dari data-attribute
     ========================================================== */

  // Nilai template Django yang belum terisi (masih berisi "{") dianggap kosong
  function cleanTemplateValue(val) {
    if (!val || val.includes("{")) return "";
    return val;
  }

  const advanceUrl = cleanTemplateValue(container.dataset.advanceUrl);
  const sessionId = cleanTemplateValue(container.dataset.sessionId);
  const cardsImgBase =
    cleanTemplateValue(container.dataset.cardsImgBase) || "../../static/images/cards/";

  let isSubmitting = false;

  /* ==========================================================
     Utilitas
     ========================================================== */

  function getCsrfToken() {
    const cookie = document.cookie
      .split("; ")
      .find((row) => row.startsWith("csrftoken="));
    if (cookie) {
      // slice, bukan split("=")[1], supaya nilai yang mengandung "=" tidak terpotong
      return decodeURIComponent(cookie.slice("csrftoken=".length));
    }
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

  function createCardArt(el, { rankName, suitKey, rankText, suitSymbol }) {
    const base = cardsImgBase.replace(/\/?$/, "/");
    const wrapper = createEl("div", "card-center-art");

    const img = createEl("img", "card-art-img");
    img.src = `${base}${rankName}.${suitKey}.jpeg`;
    img.alt = `${rankText} of ${suitKey}`;

    // Jika gambar gagal dimuat, kembali ke tampilan simbol biasa
    img.addEventListener(
      "error",
      () => {
        console.warn("Gambar tidak ditemukan:", img.src);
        el.classList.remove("has-full-art");
        wrapper.replaceChildren(createEl("div", "card-center-suit", suitSymbol));
      },
      { once: true }
    );

    wrapper.appendChild(img);
    return wrapper;
  }

  function renderCard(card, forceFaceDown = false) {
    const isHidden = Boolean(forceFaceDown || card.face_down || !card.rank || !card.suit);
    if (isHidden) return createCardBack();

    const rawRank = String(card.rank).toUpperCase();
    const rankNum = RANK_TO_NUM[rawRank] || Number(card.rank);
    const rankText = RANK_LABELS[rankNum] || rawRank;
    const suitKey = SUIT_NORMALIZE[String(card.suit).toLowerCase()] || "";
    const suitSymbol = SUIT_SYMBOLS[suitKey] || "";
    const isRed = suitKey === "hearts" || suitKey === "diamonds";
    const rankName = RANK_FILE_NAMES[rankNum];
    const hasCustomArt = Boolean(rankName && suitKey);

    const classes = ["playing-card", isRed ? "suit-red" : "suit-black"];
    if (Number.isFinite(rankNum)) classes.push(`rank-${rankNum}`);
    if (hasCustomArt) classes.push("has-full-art");

    const el = createEl("div", classes.join(" "));
    el.setAttribute("aria-label", `${rankText} of ${suitKey}`);

    el.appendChild(createCorner("top-left", rankText, suitSymbol));
    el.appendChild(createCorner("bottom-right", rankText, suitSymbol));

    if (hasCustomArt) {
      el.appendChild(createCardArt(el, { rankName, suitKey, rankText, suitSymbol }));
    } else {
      el.appendChild(createEl("div", "card-center-suit", suitSymbol));
    }

    return el;
  }

  function renderCardRow(targetEl, cards, forceFaceDown = false) {
    const fragment = document.createDocumentFragment();
    (cards || []).forEach((card) => {
      fragment.appendChild(renderCard(card, forceFaceDown));
    });
    targetEl.replaceChildren(fragment);
  }

  /* ==========================================================
     Render state permainan
     ========================================================== */

  function renderShowdown(state) {
    continueBtn.dataset.finished = "true";
    continueBtn.disabled = true;
    continueBtn.classList.add("hidden");

    winnerText.textContent = state.winner_label || state.outcome || "";
    scoreDeltaText.textContent =
      typeof state.points_earned === "number" ? `Poin: +${state.points_earned}` : "";

    const playerCat = state.player_evaluation && state.player_evaluation.category;
    const cpuCat = state.cpu_evaluation && state.cpu_evaluation.category;

    setLabel(playerHandLabel, playerCat ? `Kombinasi: ${playerCat}` : "");
    setLabel(cpuHandLabel, cpuCat ? `Kombinasi CPU: ${cpuCat}` : "");

    showdownPanel.classList.remove("hidden");
  }

  function renderInProgress() {
    continueBtn.dataset.finished = "false";
    continueBtn.disabled = !advanceUrl;
    continueBtn.textContent = "Continue";
    continueBtn.classList.remove("hidden");

    showdownPanel.classList.add("hidden");
    playerHandLabel.classList.add("hidden");
    cpuHandLabel.classList.add("hidden");
  }

  function renderState(state) {
    const stage = state.stage || "";
    const isShowdown = Boolean(state.is_showdown || stage === "Showdown");

    stageBadge.textContent = stage ? `Tahap: ${stage}` : "Tahap: -";

    renderCardRow(playerCardsEl, state.player_cards, false);
    // Kartu CPU tetap tertutup sampai showdown
    renderCardRow(cpuCardsEl, state.cpu_cards, !isShowdown);
    renderCardRow(communityCardsEl, state.community_cards, false);

    if (isShowdown) {
      renderShowdown(state);
    } else {
      renderInProgress();
    }
  }

  /* ==========================================================
     Request ke backend
     ========================================================== */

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
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCsrfToken(),
          "X-Requested-With": "XMLHttpRequest",
        },
        body: JSON.stringify({ session_id: sessionId }),
        signal: controller.signal,
      });

      const data = await response.json().catch(() => ({}));
      if (!response.ok) {
        throw new Error(data.error || data.detail || "Gagal memajukan tahap permainan.");
      }

      renderState(data);
    } catch (err) {
      if (err && err.name === "AbortError") {
        setError("Permintaan terlalu lama. Silakan coba lagi.");
      } else {
        setError((err && err.message) || "Terjadi kesalahan jaringan.");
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
    const raw = cleanTemplateValue(container.dataset.initialState);
    if (!raw) return null;

    try {
      const parsed = JSON.parse(raw);
      const isUsable =
        parsed && typeof parsed === "object" && Object.keys(parsed).length > 0;
      return isUsable ? parsed : null;
    } catch (_) {
      return null;
    }
  }

  continueBtn.addEventListener("click", handleContinue);

  renderState(
    readInitialState() || (advanceUrl ? { stage: "Pre-Flop" } : PREVIEW_FIXTURE)
  );
})();