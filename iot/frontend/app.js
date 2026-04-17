const predictionForm = document.getElementById("predictionForm");
const predictButton = document.getElementById("predictButton");
const connectionStatus = document.getElementById("connectionStatus");
const lastUpdated = document.getElementById("lastUpdated");
const predictionLabel = document.getElementById("predictionLabel");
const confidenceValue = document.getElementById("confidenceValue");
const riskValue = document.getElementById("riskValue");
const waterValue = document.getElementById("waterValue");
const pumpStatus = document.getElementById("pumpStatus");
const chatbotAnalysis = document.getElementById("chatbotAnalysis");
const historyTableBody = document.getElementById("historyTableBody");

let historyChart;

function createChart() {
  const context = document.getElementById("historyChart");
  historyChart = new Chart(context, {
    type: "line",
    data: {
      labels: [],
      datasets: [
        {
          label: "Soil Moisture",
          data: [],
          borderColor: "#1f7a63",
          backgroundColor: "rgba(31, 122, 99, 0.16)",
          tension: 0.35,
          fill: true
        },
        {
          label: "Temperature",
          data: [],
          borderColor: "#d97706",
          backgroundColor: "rgba(217, 119, 6, 0.12)",
          tension: 0.35,
          fill: false
        },
        {
          label: "Humidity",
          data: [],
          borderColor: "#2563eb",
          backgroundColor: "rgba(37, 99, 235, 0.12)",
          tension: 0.35,
          fill: false
        }
      ]
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: {
          labels: {
            usePointStyle: true,
            color: "#143126",
            font: {
              family: "Space Grotesk"
            }
          }
        }
      },
      scales: {
        x: {
          ticks: {
            color: "#54665d"
          },
          grid: {
            display: false
          }
        },
        y: {
          ticks: {
            color: "#54665d"
          },
          grid: {
            color: "rgba(20, 49, 38, 0.08)"
          }
        }
      }
    }
  });
}

async function fetchJson(url, options = {}) {
  const response = await fetch(url, {
    headers: {
      "Content-Type": "application/json"
    },
    ...options
  });

  if (!response.ok) {
    const errorBody = await response.json().catch(() => ({}));
    throw new Error(errorBody.error || "Request failed");
  }

  return response.json();
}

function renderAnalysis(latest, analysis, currentPumpStatus) {
  if (!latest || !analysis) {
    predictionLabel.textContent = "Waiting for input";
    predictionLabel.className = "result-highlight";
    confidenceValue.textContent = "--";
    riskValue.textContent = "--";
    waterValue.textContent = "--";
    pumpStatus.textContent = currentPumpStatus || "--";
    chatbotAnalysis.textContent = "Prediction reasoning will appear here after submission.";
    return;
  }

  predictionLabel.textContent = analysis.prediction_label;
  predictionLabel.className = `result-highlight ${analysis.prediction === 1 ? "needs-water" : "stable"}`;
  confidenceValue.textContent = `${Math.round(Number(analysis.confidence) * 100)}%`;
  riskValue.textContent = analysis.risk_level;
  waterValue.textContent = `${Number(analysis.water_amount_liters).toFixed(1)} L`;
  pumpStatus.textContent = currentPumpStatus;
  chatbotAnalysis.textContent = analysis.chatbot_analysis;
  lastUpdated.textContent = `Last submitted: ${formatTimestamp(latest.created_at)}`;
}

function renderHistory(records) {
  const orderedRecords = [...records].reverse();

  historyChart.data.labels = orderedRecords.map((record) => formatTimeLabel(record.created_at));
  historyChart.data.datasets[0].data = orderedRecords.map((record) => record.soil);
  historyChart.data.datasets[1].data = orderedRecords.map((record) => Number(record.temperature).toFixed(1));
  historyChart.data.datasets[2].data = orderedRecords.map((record) => Number(record.humidity).toFixed(1));
  historyChart.update();

  if (!records.length) {
    historyTableBody.innerHTML = '<tr><td colspan="5" class="empty-state">No prediction history yet.</td></tr>';
    return;
  }

  historyTableBody.innerHTML = records
    .slice(0, 8)
    .map((record) => `
      <tr>
        <td>${formatTimeLabel(record.created_at)}</td>
        <td>${Math.round(record.soil)}</td>
        <td>${Number(record.temperature).toFixed(1)} C</td>
        <td>${Number(record.humidity).toFixed(1)}%</td>
        <td>${record.irrigation === 1 ? "Irrigation Required" : "Not Needed"}</td>
      </tr>
    `)
    .join("");
}

async function refreshDashboard() {
  try {
    const [data, history] = await Promise.all([
      fetchJson("/api/data"),
      fetchJson("/api/history")
    ]);

    renderAnalysis(data.latest, data.latest_analysis, data.pump_status);
    renderHistory(history.records || []);
    connectionStatus.textContent = "Connected to local prediction service";
  } catch (error) {
    connectionStatus.textContent = `Load failed: ${error.message}`;
  }
}

async function submitPrediction(event) {
  event.preventDefault();

  const formData = new FormData(predictionForm);
  const payload = {
    soil: Number(formData.get("soil")),
    temperature: Number(formData.get("temperature")),
    humidity: Number(formData.get("humidity"))
  };

  try {
    predictButton.disabled = true;
    predictButton.textContent = "Running prediction...";
    connectionStatus.textContent = "Submitting simulated sensor data...";

    const response = await fetchJson("/api/sensor", {
      method: "POST",
      body: JSON.stringify(payload)
    });

    renderAnalysis(response.record, response.analysis, response.pump_status);
    await refreshDashboard();
    connectionStatus.textContent = "Prediction completed successfully";
  } catch (error) {
    connectionStatus.textContent = `Prediction failed: ${error.message}`;
  } finally {
    predictButton.disabled = false;
    predictButton.textContent = "Predict Irrigation";
  }
}

function formatTimestamp(timestamp) {
  return new Date(timestamp).toLocaleString();
}

function formatTimeLabel(timestamp) {
  return new Date(timestamp).toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit"
  });
}

predictionForm.addEventListener("submit", submitPrediction);

createChart();
refreshDashboard();
