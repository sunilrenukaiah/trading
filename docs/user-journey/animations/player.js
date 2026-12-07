/**
 * Autoplay step player for user-journey HTML walkthroughs.
 * Expects window.JOURNEY = { id, title, steps: [{ nav, title, body, mock }] }
 */
(function () {
  const NAV_LABELS = [
    "Trading",
    "Paper trading trend",
    "Pattern backtest",
    "Recommendations",
    "Mid day recommendation analysis",
    "Analysis & EOD",
    "Pattern definitions",
  ];

  const journey = window.JOURNEY;
  if (!journey || !journey.steps?.length) return;

  const STEP_MS = 4500;
  let index = 0;
  let timer = null;
  let playing = true;

  const elNav = document.getElementById("nav-list");
  const elTitle = document.getElementById("journey-title");
  const elBadge = document.getElementById("step-badge");
  const elHeading = document.getElementById("step-heading");
  const elBody = document.getElementById("step-body");
  const elMock = document.getElementById("mock-panel");
  const elProgress = document.getElementById("progress-bar");
  const btnPlay = document.getElementById("btn-play");
  const btnPrev = document.getElementById("btn-prev");
  const btnNext = document.getElementById("btn-next");

  function buildNav() {
    elNav.innerHTML = "";
    NAV_LABELS.forEach((label) => {
      const div = document.createElement("div");
      div.className = "nav-item";
      div.dataset.nav = label;
      div.innerHTML = `<span class="dot" aria-hidden="true"></span><span>${label}</span>`;
      elNav.appendChild(div);
    });
  }

  function setNavActive(navLabel) {
    elNav.querySelectorAll(".nav-item").forEach((n) => {
      n.classList.toggle("active", n.dataset.nav === navLabel);
    });
  }

  function renderMock(mock) {
    if (!mock) {
      elMock.innerHTML = "";
      return;
    }
    if (mock.html) {
      elMock.innerHTML = mock.html;
      return;
    }
    elMock.innerHTML = `<p class="step-body" style="margin:0">${mock}</p>`;
  }

  function showStep(i) {
    const step = journey.steps[i];
    index = i;
    setNavActive(step.nav || "Trading");
    elTitle.textContent = journey.title;
    elBadge.textContent = `Step ${i + 1} of ${journey.steps.length}`;
    elHeading.textContent = step.title;
    elBody.textContent = step.body;
    renderMock(step.mock);
    elProgress.style.width = `${((i + 1) / journey.steps.length) * 100}%`;
    document.title = `${journey.title} — ${step.title}`;
  }

  function schedule() {
    clearTimeout(timer);
    if (!playing) return;
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduced) return;
    timer = setTimeout(() => {
      const next = (index + 1) % journey.steps.length;
      showStep(next);
      schedule();
    }, STEP_MS);
  }

  btnPlay.addEventListener("click", () => {
    playing = !playing;
    btnPlay.textContent = playing ? "Pause" : "Play";
    if (playing) schedule();
    else clearTimeout(timer);
  });

  btnPrev.addEventListener("click", () => {
    clearTimeout(timer);
    showStep((index - 1 + journey.steps.length) % journey.steps.length);
    if (playing) schedule();
  });

  btnNext.addEventListener("click", () => {
    clearTimeout(timer);
    showStep((index + 1) % journey.steps.length);
    if (playing) schedule();
  });

  buildNav();
  showStep(0);
  schedule();
})();