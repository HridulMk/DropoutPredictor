<template>
    <div class="dashboard-container">

      <div v-if="loading" class="loading-overlay">
        <div class="spinner-border text-primary" role="status"><span class="visually-hidden">Loading...</span></div>
        <div class="loading-text">Loading dashboard…</div>
      </div>

      <div v-if="errorMessage" class="alert alert-warning mt-3">{{ errorMessage }}</div>
  
      <!-- HEADER -->
      <div class="header-card shadow-sm">
        <div class="header-inner">
          <div class="header-left">
            <div class="logo">📊</div>
            <div>
              <h2>Student Dropout Analytics</h2>
              <p class="subtitle">Visual insights for early dropout prediction</p>
            </div>
          </div>
          <div class="header-actions">
            <button class="btn btn-sm btn-ghost" @click="$router.back()">← Back</button>
            <button class="btn btn-sm btn-primary" @click="reload">Refresh</button>
          </div>
        </div>
      </div>
  
      <!-- SUMMARY CARDS -->
      <div class="summary-wrapper">
        <div class="summary-card accent-blue">
          <div class="card-title">Total Students</div>
          <div class="card-value">{{ totalStudents }}</div>
          <div class="card-sub">Overall registered</div>
        </div>

        <div class="summary-card accent-red">
          <div class="card-title">High Risk</div>
          <div class="card-value">{{ highRisk }}</div>
          <div class="card-sub">Immediate attention</div>
        </div>

        <div class="summary-card accent-orange">
          <div class="card-title">Medium Risk</div>
          <div class="card-value">{{ mediumRisk }}</div>
          <div class="card-sub">Monitor closely</div>
        </div>

        <div class="summary-card accent-green">
          <div class="card-title">Low Risk</div>
          <div class="card-value">{{ lowRisk }}</div>
          <div class="card-sub">Stable</div>
        </div>
      </div>
  
      <!-- CHARTS GRID -->
      <div class="charts-grid">

        <div class="chart-card large">
          <h5>Dropout Percentage by Gender</h5>
          <canvas ref="genderChart"></canvas>

          <div class="gender-summary">
            <div class="gender-block">
              <div class="gender-label">Male</div>
              <div class="gender-count">{{ maleStat.total || maleStat.value.total }}</div>
              <div class="gender-pct">High risk: {{ maleStat.high_percent || maleStat.value.high_percent }}%</div>
            </div>

            <div class="gender-block">
              <div class="gender-label">Female</div>
              <div class="gender-count">{{ femaleStat.total || femaleStat.value.total }}</div>
              <div class="gender-pct">High risk: {{ femaleStat.high_percent || femaleStat.value.high_percent }}%</div>
            </div>
          </div>
        </div>

        <div class="chart-card">
          <h5>Subjects with Most Issues</h5>
          <canvas ref="subjectChart"></canvas>
        </div>

        <div class="chart-card">
          <h5>Common Issues</h5>
          <canvas ref="issueChart"></canvas>
          <div class="issue-legend">
            <div class="issue-item"><span class="dot" style="background:#845ec2"></span> Academic: <strong>{{ issueStats.academic }}</strong></div>
            <div class="issue-item"><span class="dot" style="background:#00c9a7"></span> Attendance: <strong>{{ issueStats.attendance }}</strong></div>
            <div class="issue-item"><span class="dot" style="background:#ff8fab"></span> Financial: <strong>{{ issueStats.financial }}</strong></div>
          </div>
        </div>

        <div class="chart-card">
          <h5>Dropout Risk Levels</h5>
          <canvas ref="dropChart"></canvas>
        </div>

      </div>
  
    </div>
  </template>
  
  
  <script setup>
  import { ref, onMounted, computed } from "vue";
  import { useRoute } from "vue-router";
  
  import {
    Chart,
    BarController, BarElement,
    CategoryScale, LinearScale,
    LineController, LineElement, PointElement,
    PieController, ArcElement
  } from "chart.js";
  
  Chart.register(
    BarController, BarElement,
    CategoryScale, LinearScale,
    LineController, LineElement, PointElement,
    PieController, ArcElement
  );
  
  import api from "@/api/api";
  
  const route = useRoute();
  const setId = String(route.query.set_id || "");
  
   // Chart references
  const genderChart = ref(null);
  const subjectChart = ref(null);
  const issueChart = ref(null);
  const dropChart = ref(null);
 
   const loading = ref(true);
   const errorMessage = ref('');
  
  // Stats
  const totalStudents = ref(0);
  const highRisk = ref(0);
  const mediumRisk = ref(0);
  const lowRisk = ref(0);
  const genderStats = ref([]); // array of {gender, total}
  const subjectIssues = ref({});
  const issueStats = ref({ academic: 0, attendance: 0, financial: 0 });
  
  // Load Dashboard Data
  onMounted(() => {
     // require set_id to fetch dataset-specific dashboard
     if (!setId) {
       errorMessage.value = 'No dataset selected (missing set_id). Open results and click "View Analytics" from a result set.';
       loading.value = false;
       return;
     }
     loadDashboardData();
  });
  
  async function loadDashboardData() {
    try {
      const res = await api.get('dashboard/', { params: { set_id: setId } });

      const data = res.data || {};

      // Risk distribution (safe default)
      const riskMap = { High: 0, Medium: 0, Low: 0 };
      const rd = Array.isArray(data.riskDistribution) ? data.riskDistribution : [];
      rd.forEach((r) => {
        const key = (r.risk_level || '').toString();
        if (key) riskMap[key] = Number(r.total || 0);
      });

      highRisk.value = riskMap.High || 0;
      mediumRisk.value = riskMap.Medium || 0;
      lowRisk.value = riskMap.Low || 0;
      totalStudents.value = highRisk.value + mediumRisk.value + lowRisk.value;

      // Gender distribution (use array from backend)
      genderStats.value = Array.isArray(data.genderRatio) ? data.genderRatio : [];

      // Subject Issues
      const subjects = {};
      const subjArr = Array.isArray(data.subjectIssues) ? data.subjectIssues : [];
      subjArr.forEach((s) => {
        if (!s.failed_subject) return;
        subjects[s.failed_subject] = Number(s.total || 0);
      });
      subjectIssues.value = subjects;

      // Issue counts
      const ic = data.issueCounts || {};
      issueStats.value = {
        academic: Number(ic.academic || 0),
        attendance: Number(ic.attendance || 0),
        financial: Number(ic.financial || 0),
      };

      renderCharts();
      loading.value = false;

    } catch (err) {
      console.error("Dashboard error:", err);
      errorMessage.value = err?.response?.data?.error || err?.message || 'Failed to load dashboard data.';
      loading.value = false;
    }
  }

  const reload = () => {
    errorMessage.value = '';
    loading.value = true;
    loadDashboardData();
  };
  
  // Render Charts
  function renderCharts() {
 
     // Destroy if re-render (guard against null refs)
     try { Chart.getChart(genderChart.value)?.destroy(); } catch(e) { /* ignore */ }
     try { Chart.getChart(subjectChart.value)?.destroy(); } catch(e) { /* ignore */ }
     try { Chart.getChart(issueChart.value)?.destroy(); } catch(e) { /* ignore */ }
     try { Chart.getChart(dropChart.value)?.destroy(); } catch(e) { /* ignore */ }
  
    // Gender Pie Chart (show high-risk percentage by gender)
    const genderLabels = genderStats.value.map((g) => g.gender || "Unknown");
    // Use the high_percent value to show dropout percentage per gender
    const genderData = genderStats.value.map((g) => Number(g.high_percent || 0));
     // ensure canvas ref is present
     if (genderChart.value) {
       new Chart(genderChart.value, {
      type: "pie",
      data: {
        labels: genderLabels.map((lbl, i) => `${lbl} (${genderData[i]}%)`),
        datasets: [{
          data: genderData,
          backgroundColor: [
            "#4e79a7",
            "#f28e2b",
            "#e15759",
            "#76b7b2"
          ],
          borderColor: "rgba(255,255,255,0.06)",
          borderWidth: 2
        }]
      },
      options: {
        plugins: { legend: { position: "bottom" } },
        tooltips: { enabled: true }
      }
       });
     }
  
    // Subjects Bar Chart
     if (subjectChart.value) {
       new Chart(subjectChart.value, {
      type: "bar",
      data: {
        labels: Object.keys(subjectIssues.value),
        datasets: [{
          data: Object.values(subjectIssues.value),
          backgroundColor: Object.keys(subjectIssues.value).map((_, i) => [
            "#9ad0f5",
            "#b7e4c7",
            "#ffd6a5",
            "#ffadad"
          ][i % 4]),
          borderRadius: 6
        }]
      },
      options: { scales: { y: { beginAtZero: true } }, plugins: { legend: { display: false } } }
       });
     }
  
    // Common Issues Pie
     if (issueChart.value) {
       new Chart(issueChart.value, {
      type: "pie",
      data: {
        labels: ["Academic", "Attendance", "Financial"],
        datasets: [{
          data: [
            Number(issueStats.value.academic || 0),
            Number(issueStats.value.attendance || 0),
            Number(issueStats.value.financial || 0)
          ],
          backgroundColor: ["#845ec2", "#00c9a7", "#ff8fab"]
        }]
      },
      options: { plugins: { legend: { position: "bottom" } } }
       });
     }
  
    // Risk Distribution
     if (dropChart.value) {
       new Chart(dropChart.value, {
      type: "bar",
      data: {
        labels: ["High", "Medium", "Low"],
        datasets: [{
          data: [highRisk.value, mediumRisk.value, lowRisk.value],
          backgroundColor: ["#ff6b6b", "#ffb86b", "#6be7b3"],
          borderRadius: 8
        }]
      },
      options: { scales: { y: { beginAtZero: true } }, plugins: { legend: { display: false } } }
       });
     }
  
  }

  // Computed helpers for Male/Female quick display
  const maleStat = computed(() => {
    const g = genderStats.value.find((x) => (x.gender || "").toLowerCase() === "male");
    return g || { gender: "Male", total: 0, high: 0, medium: 0, low: 0, high_percent: 0 };
  });

  const femaleStat = computed(() => {
    const g = genderStats.value.find((x) => (x.gender || "").toLowerCase() === "female");
    return g || { gender: "Female", total: 0, high: 0, medium: 0, low: 0, high_percent: 0 };
  });
  </script>
 <style scoped>
 .dashboard-container {
  background: linear-gradient(180deg, #f7fbff 0%, #eef6f9 100%);
  min-height: 100vh;
  padding: 36px 28px;
  font-family: 'Inter', system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial;
 }
 
 /* HEADER SECTION */
 .header-card {
  padding: 20px 22px;
  border-radius: 14px;
  background: linear-gradient(90deg, rgba(255,255,255,0.9), rgba(250,250,255,0.95));
  margin-bottom: 22px;
  box-shadow: 0 6px 20px rgba(18, 38, 63, 0.06);
 }
 
.header-inner {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.loading-overlay{
  position: fixed;
  inset: 0;
  display:flex;
  flex-direction:column;
  align-items:center;
  justify-content:center;
  background: rgba(10,12,20,0.45);
  z-index: 1200;
  color: white;
}
.loading-text{ margin-top:12px; font-weight:600 }

.header-left {
  display:flex;
  gap:14px;
  align-items:center;
}

.logo{
  width:56px;
  height:56px;
  display:flex;
  align-items:center;
  justify-content:center;
  font-size:26px;
  border-radius:12px;
  background: linear-gradient(135deg,#4e79a7,#76b7b2);
  color:#fff;
  box-shadow: 0 6px 18px rgba(78,121,167,0.18);
}

.header-card h2 {
  font-size: 22px;
  font-weight: 700;
  margin: 0;
}
 
.subtitle {
  font-size: 13px;
  color: #6c757d;
  margin-top: 2px;
}
 
 /* SUMMARY CARDS */
.summary-wrapper {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 18px;
}
 
.summary-card {
  background: linear-gradient(180deg, #ffffff, #fbfdff);
  padding: 18px 16px;
  border-radius: 12px;
  text-align: left;
  box-shadow: 0 6px 20px rgba(12,34,56,0.06);
  transition: transform 0.18s ease, box-shadow 0.18s ease;
  position: relative;
  overflow: hidden;
}
 
.summary-card:hover {
  transform: translateY(-6px);
  box-shadow: 0 12px 30px rgba(12,34,56,0.09);
}
 
.card-title{
  font-size: 14px;
  font-weight: 600;
  color: #4b5563;
}
.card-value{
  font-size: 28px;
  font-weight: 800;
  margin-top: 8px;
  color: #0b2540;
}
.card-sub{
  font-size: 12px;
  color:#6b7280;
  margin-top:6px;
}
 
.summary-card.accent-blue::after{
  content: '';
  position:absolute; right:-40px; top:-40px;
  width:140px; height:140px; border-radius:40%;
  background: linear-gradient(135deg,#cfe9fb, #9ad0f5); opacity:0.85; transform:rotate(20deg);
}
.summary-card.accent-red::after{
  content: '';
  position:absolute; right:-40px; top:-40px;
  width:140px; height:140px; border-radius:40%;
  background: linear-gradient(135deg,#ffd6d6,#ffadad); opacity:0.95; transform:rotate(20deg);
}
.summary-card.accent-orange::after{
  content: '';
  position:absolute; right:-40px; top:-40px;
  width:140px; height:140px; border-radius:40%;
  background: linear-gradient(135deg,#ffe7c6,#ffd6a5); opacity:0.95; transform:rotate(20deg);
}
.summary-card.accent-green::after{
  content: '';
  position:absolute; right:-40px; top:-40px;
  width:140px; height:140px; border-radius:40%;
  background: linear-gradient(135deg,#d7fbef,#b7e4c7); opacity:0.95; transform:rotate(20deg);
}
 
 /* CHARTS SECTION */
.charts-grid {
  margin-top: 26px;
  display: grid;
  grid-template-columns: 1.4fr 1fr;
  gap: 22px;
}
 
.chart-card {
  background: linear-gradient(180deg,#ffffff,#fbfdff);
  padding: 22px;
  border-radius: 12px;
  box-shadow: 0 8px 30px rgba(12,34,56,0.06);
  min-height: 320px;
}
 
.chart-card h5 {
  margin-bottom: 12px;
  font-size: 15px;
  font-weight: 700;
  color: #0b2540;
}

.chart-card.large{ grid-column: 1 / 2; min-height:420px }

/* responsive tweaks */
@media (max-width: 900px) {
  .summary-wrapper { grid-template-columns: repeat(2,1fr); }
  .charts-grid { grid-template-columns: 1fr; }
}

.issue-legend{
  display:flex;
  gap:12px;
  margin-top:14px;
  align-items:center;
  flex-wrap:wrap;
}
.issue-item{
  display:flex; align-items:center; gap:8px; font-size:13px; color:#334155;
}
.issue-item .dot{ width:12px; height:12px; border-radius:50%; display:inline-block; box-shadow:0 2px 6px rgba(0,0,0,0.06); }

.gender-summary{
  display:flex; gap:18px; margin-top:16px; align-items:center; flex-wrap:wrap;
}
.gender-block{
  background: linear-gradient(180deg,#ffffff,#fbfdff);
  padding:10px 14px; border-radius:10px; box-shadow:0 8px 18px rgba(12,34,56,0.06);
  min-width:120px; text-align:center;
}
.gender-label{ font-weight:600; color:#475569; font-size:13px; }
.gender-count{ font-size:20px; font-weight:800; color:#0b2540; margin-top:6px }
.gender-pct{ font-size:12px; color:#64748b; margin-top:6px }
 </style>
 