(function () {
  "use strict";

  const el = document.getElementById("forecastChart");
  if (!el || typeof window.Chart !== "function") return;

  fetch(el.dataset.url)
    .then(function (response) {
      if (!response.ok) throw new Error("Forecast request failed");
      return response.json();
    })
    .then(function (data) {
      if (!data.forecast || !data.forecast.length) return;

      const labels = data.forecast.map(function (point) {
        return new Date(point.valid_at).toLocaleTimeString([], {
          hour: "2-digit",
          minute: "2-digit"
        });
      });

      new Chart(el, {
        type: "line",
        data: {
          labels: labels,
          datasets: [
            {
              label: "Temperature (°C)",
              data: data.forecast.map(function (point) { return point.temperature_c; }),
              borderColor: "#1769aa",
              backgroundColor: "rgba(23, 105, 170, 0.12)",
              fill: true,
              tension: 0.25,
              yAxisID: "temperature"
            },
            {
              label: "Rain probability",
              data: data.forecast.map(function (point) { return point.precipitation_probability; }),
              borderColor: "#32a8a8",
              backgroundColor: "transparent",
              tension: 0.25,
              yAxisID: "rain"
            }
          ]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          interaction: { mode: "index", intersect: false },
          plugins: {
            legend: { position: "bottom" },
            tooltip: {
              callbacks: {
                label: function (context) {
                  if (context.dataset.yAxisID === "rain") {
                    return context.dataset.label + ": " + Math.round((context.raw || 0) * 100) + "%";
                  }
                  return context.dataset.label + ": " + (context.raw ?? "—");
                }
              }
            }
          },
          scales: {
            temperature: { position: "left" },
            rain: {
              position: "right",
              min: 0,
              max: 1,
              ticks: {
                callback: function (value) { return Math.round(value * 100) + "%"; }
              },
              grid: { drawOnChartArea: false }
            }
          }
        }
      });
    })
    .catch(function () {
      el.insertAdjacentText("afterend", "Forecast chart unavailable.");
    });
})();
