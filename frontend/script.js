const API_BASE = "http://127.0.0.1:5000";

const fileInput = document.getElementById("fileInput");
const sampleBtn = document.getElementById("sampleBtn");
const analyzeBtn = document.getElementById("analyzeBtn");
const fileNameEl = document.getElementById("fileName");
const loadingEl = document.getElementById("loading");
const resultsEl = document.getElementById("results");

let selectedFile = null;
let useSample = false;
let charts = {};

fileInput.addEventListener("change", () => {
  if (fileInput.files.length) {
    selectedFile = fileInput.files[0];
    useSample = false;
    fileNameEl.textContent = `Selected: ${selectedFile.name}`;
    analyzeBtn.disabled = false;
  }
});

sampleBtn.addEventListener("click", () => {
  useSample = true;
  selectedFile = null;
  fileNameEl.textContent = "Using built-in sample dataset (30 days).";
  analyzeBtn.disabled = false;
});

analyzeBtn.addEventListener("click", async () => {
  resultsEl.classList.add("hidden");
  loadingEl.classList.remove("hidden");

  try {
    let response;
    if (useSample) {
      const sampleData = await fetch(`${API_BASE}/api/sample`).then(r => r.json());
      response = await fetch(`${API_BASE}/api/analyze`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(sampleData),
      });
    } else {
      const formData = new FormData();
      formData.append("file", selectedFile);
      response = await fetch(`${API_BASE}/api/analyze`, {
        method: "POST",
        body: formData,
      });
    }

    const data = await response.json();
    loadingEl.classList.add("hidden");

    if (data.error) {
      alert("Error: " + data.error);
      return;
    }

    renderResults(data);
    resultsEl.classList.remove("hidden");
  } catch (err) {
    loadingEl.classList.add("hidden");
    alert("Could not reach backend. Is the Flask server running on port 5000?\n" + err);
  }
});

function renderResults(data) {
  renderStats(data.stats);
  renderFlags(data.flags);
  document.getElementById("narrativeText").textContent = data.narrative;
  renderCharts(data.chart_data);
}

function renderStats(stats) {
  const grid = document.getElementById("statGrid");
  const items = [
    ["Avg Heart Rate", `${stats.avg_heart_rate} bpm`],
    ["Avg Sleep", `${stats.avg_sleep_hours} hrs`],
    ["Avg Steps", `${stats.avg_steps}`],
    ["Avg Calories", `${stats.avg_calories} kcal`],
    ["Step Goal Days", `${stats.step_goal_days}/${stats.days_recorded}`],
    ["High HR Days", `${stats.high_hr_days}`],
  ];
  grid.innerHTML = items.map(([label, value]) => `
    <div class="stat-box">
      <div class="value">${value}</div>
      <div class="label">${label}</div>
    </div>`).join("");
}

function renderFlags(flags) {
  const el = document.getElementById("flags");
  el.innerHTML = flags.map(f => `<div class="flag ${f.level}">${f.message}</div>`).join("");
}

function renderCharts(chartData) {
  Object.values(charts).forEach(c => c.destroy());

  charts.hr = new Chart(document.getElementById("hrChart"), {
    type: "line",
    data: lineConfig(chartData.dates, chartData.heart_rate, "Heart Rate (bpm)", "#ff6b6b"),
    options: chartOptions("Heart Rate Trend"),
  });

  charts.steps = new Chart(document.getElementById("stepsChart"), {
    type: "bar",
    data: lineConfig(chartData.dates, chartData.steps, "Steps", "#4fd1c5"),
    options: chartOptions("Daily Steps"),
  });

  charts.sleep = new Chart(document.getElementById("sleepChart"), {
    type: "line",
    data: lineConfig(chartData.dates, chartData.sleep_hours, "Sleep (hrs)", "#7c83fd"),
    options: chartOptions("Sleep Duration"),
  });

  charts.cal = new Chart(document.getElementById("calChart"), {
    type: "bar",
    data: lineConfig(chartData.dates, chartData.calories_burned, "Calories Burned", "#ffd166"),
    options: chartOptions("Calories Burned"),
  });
}

function lineConfig(labels, data, label, color) {
  return {
    labels,
    datasets: [{
      label, data, borderColor: color, backgroundColor: color + "55",
      tension: 0.3, fill: true,
    }],
  };
}

function chartOptions(title) {
  return {
    responsive: true,
    plugins: {
      title: { display: true, text: title, color: "#e6ecf5" },
      legend: { labels: { color: "#e6ecf5" } },
    },
    scales: {
      x: { ticks: { color: "#8b9ab3" } },
      y: { ticks: { color: "#8b9ab3" } },
    },
  };
}
