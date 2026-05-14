(function () {
  const game = document.querySelector("[data-sort-game]");
  if (!game) return;

  const batchSize = 5;
  const pool = game.querySelector("[data-sort-pool]");
  const reserve = game.querySelector("[data-sort-reserve]");
  const score = document.querySelector("[data-sort-score]");
  const remaining = document.querySelector("[data-sort-remaining]");
  const modeButtons = document.querySelectorAll("[data-sort-mode]");
  const checkButton = document.querySelector("[data-sort-check]");
  const nextButton = document.querySelector("[data-sort-next]");
  const resetButton = document.querySelector("[data-sort-reset]");
  let selectedCard = null;

  function activeMode() {
    return game.dataset.mode;
  }

  function allCards() {
    return Array.from(game.querySelectorAll(".sort-card"));
  }

  function reserveCards() {
    return Array.from(reserve.querySelectorAll(".sort-card"));
  }

  function visibleCards() {
    return Array.from(pool.querySelectorAll(".sort-card"));
  }

  function boardCards() {
    return Array.from(game.querySelectorAll(".sort-zone .sort-card"));
  }

  function shuffleArray(items) {
    for (let index = items.length - 1; index > 0; index -= 1) {
      const swap = Math.floor(Math.random() * (index + 1));
      [items[index], items[swap]] = [items[swap], items[index]];
    }
    return items;
  }

  function resetCard(card) {
    card.classList.remove("selected", "correct", "incorrect");
  }

  function refillBatch() {
    if (visibleCards().length > 0) return;
    const nextCards = shuffleArray(reserveCards()).slice(0, batchSize);
    nextCards.forEach((card) => {
      resetCard(card);
      pool.appendChild(card);
    });
    selectedCard = null;
    updateStats();
  }

  function resetGame() {
    allCards().forEach((card) => {
      resetCard(card);
      reserve.appendChild(card);
    });
    shuffleArray(reserveCards()).forEach((card) => reserve.appendChild(card));
    selectedCard = null;
    refillBatch();
    updateStats();
  }

  function setMode(mode) {
    game.dataset.mode = mode;
    document.querySelectorAll("[data-board]").forEach((board) => {
      board.classList.toggle("active", board.dataset.board === mode);
    });
    modeButtons.forEach((button) => {
      button.classList.toggle("active", button.dataset.sortMode === mode);
    });
    resetGame();
  }

  function moveCard(card, dropzone) {
    if (!card || !dropzone) return;
    resetCard(card);
    dropzone.appendChild(card);
    selectedCard = null;
    updateStats();
  }

  function dropzoneFromTarget(target) {
    const zone = target.closest(".sort-zone");
    if (zone) return zone.querySelector(".dropzone");
    return target.closest("[data-sort-pool]");
  }

  function selectCard(card) {
    if (selectedCard === card) {
      card.classList.remove("selected");
      selectedCard = null;
      return;
    }
    if (selectedCard) selectedCard.classList.remove("selected");
    selectedCard = card;
    selectedCard.classList.add("selected");
  }

  function expectedValue(card) {
    return activeMode() === "list" ? card.dataset.list : card.dataset.species;
  }

  function placedValue(card) {
    const zone = card.closest(".sort-zone");
    if (!zone) return "";
    return zone.dataset.dropKind === activeMode() ? zone.dataset.dropValue : "";
  }

  function checkAnswers() {
    let correct = 0;
    let placed = 0;
    boardCards().forEach((card) => {
      const value = placedValue(card);
      card.classList.remove("correct", "incorrect");
      if (!value) return;
      placed += 1;
      if (value === expectedValue(card)) {
        correct += 1;
        card.classList.add("correct");
      } else {
        card.classList.add("incorrect");
      }
    });
    if (visibleCards().length === 0) {
      refillBatch();
    }
    score.innerHTML = `<strong>${correct}/${placed}</strong><span>acertos conferidos</span>`;
    updateRemaining();
  }

  function nextBatch() {
    if (visibleCards().length > 0) return;
    refillBatch();
  }

  function updateRemaining() {
    const inReserve = reserveCards().length;
    const inPool = visibleCards().length;
    if (inReserve === 0 && inPool === 0) {
      remaining.textContent = "baralho completo";
      nextButton.disabled = true;
      return;
    }
    remaining.textContent = `${inReserve} na reserva`;
    nextButton.disabled = inPool > 0 || inReserve === 0;
  }

  function updateStats() {
    const classified = boardCards().length;
    score.innerHTML = `<strong>${classified}</strong><span>classificadas</span>`;
    updateRemaining();
  }

  function wireDropzone(dropzone) {
    dropzone.addEventListener("dragover", (event) => {
      event.preventDefault();
      dropzone.classList.add("drag-over");
    });
    dropzone.addEventListener("dragleave", () => {
      dropzone.classList.remove("drag-over");
    });
    dropzone.addEventListener("drop", (event) => {
      event.preventDefault();
      dropzone.classList.remove("drag-over");
      const cardId = event.dataTransfer.getData("text/plain");
      moveCard(game.querySelector(`[data-card-id="${cardId}"]`), dropzone);
    });
  }

  allCards().forEach((card) => {
    card.addEventListener("dragstart", (event) => {
      event.dataTransfer.setData("text/plain", card.dataset.cardId);
      card.classList.add("selected");
      selectedCard = card;
    });
    card.addEventListener("dragend", () => {
      card.classList.remove("selected");
    });
    card.addEventListener("click", () => {
      selectCard(card);
    });
  });

  game.querySelectorAll(".dropzone").forEach((dropzone) => {
    wireDropzone(dropzone);
    dropzone.addEventListener("click", (event) => {
      if (event.target.closest(".sort-card")) return;
      moveCard(selectedCard, dropzoneFromTarget(event.target));
    });
  });

  modeButtons.forEach((button) => {
    button.addEventListener("click", () => setMode(button.dataset.sortMode));
  });
  checkButton.addEventListener("click", checkAnswers);
  nextButton.addEventListener("click", nextBatch);
  resetButton.addEventListener("click", resetGame);
  resetGame();
})();
