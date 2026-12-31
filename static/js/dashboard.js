// ---------- colours & defaults ----------
const C = {
  ink: "#1f2a44", teal: "#1d7f7a", amber: "#e3a72f",
  coral: "#d9604c", plum: "#7a5195", sky: "#4f8fc0", slate: "#8a94a6",
};
const SERIES = [C.teal, C.amber, C.coral, C.plum, C.sky, C.slate];

// Same colours as the matplotlib charts in loan.py (CSS colour names match matplotlib's)
const COLORS = {
  incomeLoan: "orange",
  scoreRate: "cyan",
  loanScore: "brown",
  approvalScore: "darkblue",
  scoreAge: "purple",
  approvalAge: "teal",
  purposeTerm: ["crimson", "indigo", "navy", "maroon"],
  typePurpose: ["turquoise", "coral"],
  gender: ["orchid", "magenta", "purple", "lavender"],
  occupation: ["khaki", "chocolate", "tomato", "indigo"],
  amountPurpose: ["darksalmon", "palevioletred", "indianred", "rosybrown"],
  employmentEducation: ["gold", "orange", "red"],
};

Chart.defaults.font.family = '"IBM Plex Sans", system-ui, sans-serif';
Chart.defaults.color = "#4b5563";
Chart.defaults.maintainAspectRatio = false;
Chart.defaults.plugins.legend.labels.boxWidth = 12;

// ---------- formatters ----------
const money = v => "$" + Math.round(v).toLocaleString("en-US");
const whole = v => Math.round(v).toLocaleString("en-US");
const pct0  = v => Math.round(v) + "%";

// Draws the value above each bar / point (single dataset charts)
Chart.register({
  id: "valueLabels",
  afterDatasetsDraw(chart, args, opts) {
    if (!opts || !opts.show) return;
    const { ctx } = chart;
    ctx.save();
    ctx.font = '600 11px "IBM Plex Sans", sans-serif';
    ctx.fillStyle = C.ink;
    ctx.textAlign = "center";
    chart.getDatasetMeta(0).data.forEach((el, i) => {
      const v = chart.data.datasets[0].data[i];
      if (v !== null && v !== undefined) ctx.fillText(opts.format(v), el.x, el.y - 7);
    });
    ctx.restore();
  },
});

// ---------- helpers ----------
function draw(id, config) {
  return new Chart(document.getElementById(id), config);
}

function axes(xTitle, yTitle) {
  return {
    x: { title: { display: true, text: xTitle }, grid: { display: false } },
    y: { title: { display: true, text: yTitle }, grid: { color: "#e8eaee" }, beginAtZero: true },
  };
}

function withPct(labels, values) {
  const total = values.reduce((a, b) => a + b, 0);
  return labels.map((l, i) => `${l} (${((values[i] / total) * 100).toFixed(1)}%)`);
}

function pieOptions() {
  return {
    layout: { padding: 4 },
    plugins: { legend: { position: "right" } },
  };
}

// ---------- heatmap (HTML table) ----------
// Approximates matplotlib's "coolwarm" colormap: blue (-1) -> light grey (0) -> red (+1)
function heatColor(v) {
  if (v === null) return "#f3f4f6";
  const stops = [[59, 76, 192], [221, 221, 221], [180, 4, 38]];
  const t = (Math.max(-1, Math.min(1, v)) + 1) / 2;      // 0..1
  const seg = t < 0.5 ? 0 : 1;
  const u = t < 0.5 ? t * 2 : (t - 0.5) * 2;
  const [a, b] = [stops[seg], stops[seg + 1]];
  const rgb = a.map((x, i) => Math.round(x + (b[i] - x) * u));
  return `rgb(${rgb.join(",")})`;
}

function renderHeatmap(h) {
  const nice = s => s.replace(/_/g, " ");
  let html = "<thead><tr><th></th>" + h.labels.map(l => `<th>${nice(l)}</th>`).join("") + "</tr></thead><tbody>";
  h.matrix.forEach((row, i) => {
    html += `<tr><th scope="row">${nice(h.labels[i])}</th>`;
    row.forEach(v => {
      const strong = v !== null && Math.abs(v) > 0.6;
      html += `<td style="background:${heatColor(v)};color:${strong ? "#fff" : C.ink}">${v === null ? "–" : v.toFixed(2)}</td>`;
    });
    html += "</tr>";
  });
  document.getElementById("heatmap").innerHTML = html + "</tbody>";
}

// ---------- build the dashboard ----------
fetch("/api/data")
  .then(r => r.json())
  .then(d => {
    // KPIs
    document.getElementById("kpi-applications").textContent = whole(d.kpis.applications);
    document.getElementById("kpi-approval").textContent = d.kpis.approval_rate + "%";
    document.getElementById("kpi-loan").textContent = money(d.kpis.avg_loan);
    document.getElementById("kpi-score").textContent = d.kpis.avg_score;

    // 1. Income vs loan amount
    draw("chart-income-loan", {
      type: "scatter",
      data: { datasets: [{ data: d.income_vs_loan, backgroundColor: COLORS.incomeLoan, pointRadius: 2 }] },
      options: { plugins: { legend: { display: false } }, scales: axes("Annual income", "Loan amount requested") },
    });

    // 12. Credit score vs interest rate
    draw("chart-score-rate", {
      type: "scatter",
      data: { datasets: [{ data: d.score_vs_rate, backgroundColor: COLORS.scoreRate, pointRadius: 2 }] },
      options: { plugins: { legend: { display: false } }, scales: axes("Credit score", "Interest rate (%)") },
    });

    // 2. Average loan by credit score range
    draw("chart-loan-score", {
      type: "bar",
      data: { labels: d.loan_by_score.labels, datasets: [{ data: d.loan_by_score.values, backgroundColor: COLORS.loanScore, borderColor: "black", borderWidth: 1, borderRadius: 3 }] },
      options: {
        layout: { padding: { top: 18 } },
        plugins: { legend: { display: false }, valueLabels: { show: true, format: whole } },
        scales: axes("Credit score range", "Average loan amount ($)"),
      },
    });

    // 10. Approval rate by credit score band
    draw("chart-approval-score", {
      type: "line",
      data: { labels: d.approval_by_score.labels, datasets: [{ data: d.approval_by_score.values, borderColor: COLORS.approvalScore, backgroundColor: COLORS.approvalScore, tension: 0.2, pointRadius: 4 }] },
      options: {
        layout: { padding: { top: 18 } },
        plugins: { legend: { display: false }, valueLabels: { show: true, format: pct0 } },
        scales: axes("Credit score band", "Approval rate (%)"),
      },
    });

    // 4. Average credit score by age
    draw("chart-score-age", {
      type: "bar",
      data: { labels: d.score_by_age.labels, datasets: [{ data: d.score_by_age.values, backgroundColor: COLORS.scoreAge, borderColor: "black", borderWidth: 1, borderRadius: 3 }] },
      options: {
        layout: { padding: { top: 18 } },
        plugins: { legend: { display: false }, valueLabels: { show: true, format: whole } },
        scales: axes("Age", "Credit score"),
      },
    });

    // 5. Approval rate by age
    draw("chart-approval-age", {
      type: "line",
      data: { labels: d.approval_by_age.labels, datasets: [{ data: d.approval_by_age.values, borderColor: COLORS.approvalAge, backgroundColor: COLORS.approvalAge, tension: 0.2, pointRadius: 4 }] },
      options: {
        layout: { padding: { top: 18 } },
        plugins: { legend: { display: false }, valueLabels: { show: true, format: pct0 } },
        scales: axes("Age", "Approval rate (%)"),
      },
    });

    // 3. Loan purpose by loan term (stacked)
    const termSeries = Object.entries(d.purpose_term.series);
    draw("chart-purpose-term", {
      type: "bar",
      data: {
        labels: d.purpose_term.labels,
        datasets: termSeries.map(([name, values], i) => ({ label: name, data: values, backgroundColor: COLORS.purposeTerm[i % COLORS.purposeTerm.length], borderColor: "white", borderWidth: 1 })),
      },
      options: {
        plugins: { legend: { position: "top", title: { display: true, text: "Loan term" } } },
        scales: {
          x: { stacked: true, title: { display: true, text: "Loan purpose" }, grid: { display: false } },
          y: { stacked: true, title: { display: true, text: "No. of loans" }, grid: { color: "#e8eaee" } },
        },
      },
    });

    // 6. Loan type by loan purpose (horizontal)
    const typeSeries = Object.entries(d.type_purpose.series);
    draw("chart-type-purpose", {
      type: "bar",
      data: {
        labels: d.type_purpose.labels,
        datasets: typeSeries.map(([name, values], i) => ({ label: name, data: values, backgroundColor: COLORS.typePurpose[i % COLORS.typePurpose.length], borderColor: "lightpink", borderWidth: 1, borderRadius: 3 })),
      },
      options: {
        indexAxis: "y",
        plugins: { legend: { position: "top", title: { display: true, text: "Loan type" } } },
        scales: {
          x: { title: { display: true, text: "No. of loans" }, grid: { color: "#e8eaee" }, beginAtZero: true },
          y: { title: { display: true, text: "Loan purpose" }, grid: { display: false } },
        },
      },
    });

    // 7. Loan approval by gender (pie)
    draw("chart-approval-gender", {
      type: "pie",
      data: {
        labels: withPct(d.approval_gender.labels, d.approval_gender.values),
        datasets: [{ data: d.approval_gender.values, backgroundColor: COLORS.gender, borderColor: "#fff", borderWidth: 2 }],
      },
      options: pieOptions(),
    });

    // 9. Occupation type (donut)
    draw("chart-occupation", {
      type: "doughnut",
      data: {
        labels: withPct(d.occupation.labels, d.occupation.values),
        datasets: [{ data: d.occupation.values, backgroundColor: COLORS.occupation, borderColor: "#fff", borderWidth: 2 }],
      },
      options: { ...pieOptions(), cutout: "55%" },
    });

    // 13. Total loan amount by purpose (pie)
    draw("chart-amount-purpose", {
      type: "pie",
      data: {
        labels: withPct(d.amount_by_purpose.labels.map((l, i) => `${l} – ${money(d.amount_by_purpose.values[i])}`), d.amount_by_purpose.values),
        datasets: [{ data: d.amount_by_purpose.values, backgroundColor: COLORS.amountPurpose, borderColor: "#fff", borderWidth: 2 }],
      },
      options: pieOptions(),
    });

    // 11. Credit score by employment and education (grouped)
    const eduSeries = Object.entries(d.score_employment_education.series);
    const allScores = eduSeries.flatMap(([, v]) => v).filter(v => v !== null);
    draw("chart-employment-education", {
      type: "bar",
      data: {
        labels: d.score_employment_education.labels,
        datasets: eduSeries.map(([name, values], i) => ({ label: name, data: values, backgroundColor: COLORS.employmentEducation[i % COLORS.employmentEducation.length], borderColor: "white", borderWidth: 1, borderRadius: 3 })),
      },
      options: {
        plugins: { legend: { position: "top", title: { display: true, text: "Education" } } },
        scales: {
          x: { title: { display: true, text: "Employment status" }, grid: { display: false } },
          y: {
            title: { display: true, text: "Credit score" }, grid: { color: "#e8eaee" },
            min: Math.floor((Math.min(...allScores) - 20) / 10) * 10,
            max: Math.ceil((Math.max(...allScores) + 20) / 10) * 10,
          },
        },
      },
    });

    // 8. Correlation heatmap
    renderHeatmap(d.correlation);
  })
  .catch(err => {
    console.error(err);
    document.querySelector(".container").insertAdjacentHTML(
      "afterbegin",
      '<p style="color:#b42318">Could not load the dashboard data. Check that app.py is running.</p>'
    );
  });
