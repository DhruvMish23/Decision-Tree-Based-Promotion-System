/**
 * script.js – Employee Promotion Decision System
 * Handles all user interactions, API calls, and chart rendering.
 */

"use strict";

const API = "http://localhost:5050";

// ── Slider gradient sync ──────────────────────────────────────────────────────
function syncVal(slider, spanId) {
  document.getElementById(spanId).textContent = slider.value;
  const min = parseFloat(slider.min), max = parseFloat(slider.max), val = parseFloat(slider.value);
  const pct = ((val - min) / (max - min)) * 100;
  slider.style.setProperty("--pct", pct + "%");
  slider.style.background = `linear-gradient(90deg, var(--blue-500) ${pct}%, var(--blue-100) ${pct}%)`;
}

// Initialise all sliders on load
document.querySelectorAll(".slider").forEach(s => syncVal(s, s.getAttribute("oninput").match(/'([^']+)'/)[1]));

// ── Training toggle ───────────────────────────────────────────────────────────
function setTraining(val) {
  document.getElementById("training_completed").value = val;
  document.getElementById("trn-no").classList.toggle("active",  val === 0);
  document.getElementById("trn-yes").classList.toggle("active", val === 1);
}

// ── Number increment / decrement ──────────────────────────────────────────────
function changeNum(inputId, _spanId, delta) {
  const inp = document.getElementById(inputId);
  const newVal = Math.min(Math.max(+inp.min, +inp.value + delta), +inp.max);
  inp.value = newVal;
}

// ── PREDICT ───────────────────────────────────────────────────────────────────
document.getElementById("predict-form").addEventListener("submit", async (e) => {
  e.preventDefault();

  const btn    = document.getElementById("predict-btn");
  const text   = btn.querySelector(".btn-text");
  const loader = document.getElementById("btn-loader");

  // Show loading state
  text.classList.add("hidden");
  loader.classList.remove("hidden");
  btn.disabled = true;

  const payload = {
    years_of_experience   : +document.getElementById("years_of_experience").value,
    performance_rating    : +document.getElementById("performance_rating").value,
    training_completed    : +document.getElementById("training_completed").value,
    projects_delivered    : +document.getElementById("projects_delivered").value,
    attendance_percentage : +document.getElementById("attendance_percentage").value,
    manager_score         : +document.getElementById("manager_score").value,
  };

  try {
    const res  = await fetch(`${API}/predict`, {
      method : "POST",
      headers: { "Content-Type": "application/json" },
      body   : JSON.stringify(payload),
    });
    const data = await res.json();
    showResult(data);
  } catch (err) {
    alert("❌ Could not reach the API. Make sure the Flask server is running on port 5050.");
    console.error(err);
  } finally {
    text.classList.remove("hidden");
    loader.classList.add("hidden");
    btn.disabled = false;
  }
});

function showResult(data) {
  const card     = document.getElementById("result-card");
  const icon     = document.getElementById("result-icon");
  const label    = document.getElementById("result-label");
  const confBar  = document.getElementById("conf-bar");
  const confPct  = document.getElementById("conf-pct");
  const expl     = document.getElementById("result-explanation");

  const isPromoted = data.promoted === 1;

  icon.textContent  = isPromoted ? "🎉" : "😞";
  label.textContent = data.label;
  label.className   = "result-label " + (isPromoted ? "promoted" : "not-promoted");

  confBar.className = "conf-bar " + (isPromoted ? "promoted" : "not-promoted");
  confPct.textContent = data.confidence + "%";
  confBar.style.width = "0%";  // reset for animation
  expl.textContent  = data.explanation;

  card.classList.remove("hidden");
  card.scrollIntoView({ behavior: "smooth", block: "start" });

  // Animate confidence bar after a brief delay
  setTimeout(() => {
    confBar.style.width = data.confidence + "%";
  }, 150);
}

// ── MODEL STATS ───────────────────────────────────────────────────────────────
async function loadStats() {
  try {
    const res  = await fetch(`${API}/model-stats`);
    const data = await res.json();

    const metrics = [
      { key: "accuracy",  id: "acc"  },
      { key: "precision", id: "prec" },
      { key: "recall",    id: "rec"  },
      { key: "f1_score",  id: "f1"   },
    ];

    metrics.forEach(m => {
      const pct = Math.round(data[m.key] * 100);
      const label = pct + "%";

      // hero quickstats
      const heroEl = document.getElementById("hs-" + m.id);
      if (heroEl) heroEl.textContent = label;

      // metric cards
      const valEl = document.getElementById("mv-" + m.id);
      const barEl = document.getElementById("mb-" + m.id);
      if (valEl) valEl.textContent = label;
      if (barEl) {
        setTimeout(() => { barEl.style.width = pct + "%"; }, 300);
      }
    });
  } catch (err) {
    console.warn("Could not load model stats:", err);
  }
}

// ── FEATURE IMPORTANCE CHART (Chart.js) ──────────────────────────────────────
let fiChart = null;

async function loadFeatureImportance() {
  try {
    const res  = await fetch(`${API}/feature-importance`);
    const data = await res.json();

    const labels = Object.keys(data).map(k =>
      k.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase())
    );
    const values = Object.values(data);

    const ctx = document.getElementById("fi-chart").getContext("2d");

    if (fiChart) fiChart.destroy();

    fiChart = new Chart(ctx, {
      type: "bar",
      data: {
        labels,
        datasets: [{
          label: "Importance Score",
          data : values,
          backgroundColor: values.map((v, i) =>
            i === values.indexOf(Math.max(...values))
              ? "rgba(30,77,183,0.9)"
              : "rgba(91,143,245,0.6)"
          ),
          borderRadius: 8,
          borderSkipped: false,
        }],
      },
      options: {
        indexAxis: "y",
        responsive: true,
        maintainAspectRatio: false,
        animation: { duration: 900, easing: "easeOutQuart" },
        plugins: {
          legend: { display: false },
          tooltip: {
            callbacks: {
              label: ctx => ` ${(ctx.parsed.x * 100).toFixed(2)}%`
            }
          }
        },
        scales: {
          x: {
            grid  : { color: "rgba(0,0,0,.05)" },
            ticks : {
              callback: v => (v * 100).toFixed(1) + "%",
              color: "#94a3b8",
              font : { family: "Inter" }
            },
            border: { display: false }
          },
          y: {
            grid  : { display: false },
            ticks : {
              color: "#475569",
              font : { family: "Inter", weight: "600" }
            },
            border: { display: false }
          }
        }
      }
    });
  } catch (err) {
    console.warn("Could not load feature importance:", err);
  }
}

// ── DECISION TREE IMAGE ───────────────────────────────────────────────────────
async function loadTreeImage() {
  try {
    const res  = await fetch(`${API}/tree-visual`);
    const data = await res.json();

    const img     = document.getElementById("tree-img");
    const loading = document.getElementById("tree-loading");

    if (data.image) {
      img.src = data.image;
      img.classList.remove("hidden");
      loading.classList.add("hidden");
    }
  } catch (err) {
    document.getElementById("tree-loading").textContent =
      "⚠️ Could not load tree. Make sure the Flask server is running.";
    console.warn("Could not load tree visual:", err);
  }
}

// ── INIT ─────────────────────────────────────────────────────────────────────
(async function init() {
  await Promise.all([loadStats(), loadFeatureImportance(), loadTreeImage()]);
})();
