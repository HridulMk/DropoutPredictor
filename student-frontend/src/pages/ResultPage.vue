<template>
  <div class="d-flex justify-content-center align-items-start min-vh-100 p-5 svg-grid-bg">


    <div class="shadow p-4 rounded bg-white w-75">

      <h2 class="text-center mb-4">Students at Risk of Dropout</h2>

      <!-- SEARCH BAR + HIGH RISK FILTER -->
      <div class="d-flex justify-content-between mb-3">

        <input
          type="text"
          class="form-control w-75"
          placeholder="Search by name, department, or risk level..."
          v-model="searchQuery"
        />

        <div class="form-check ms-3">
          <input 
            class="form-check-input" 
            type="checkbox" 
            id="highRiskOnly" 
            v-model="highRiskOnly"
          >
          <label class="form-check-label" for="highRiskOnly">
            High Risk Only
          </label>
        </div>

      </div>

      <!-- Results Table -->
      <table class="table table-striped table-bordered" v-if="paginatedStudents.length > 0">
        <thead class="table-dark">
          <tr>
            <th>Name</th>
            <th>Department</th>
            <th>Year</th>
            <th>Phone</th>
            <th>Risk</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="s in paginatedStudents" :key="s.name">
            <td>{{ s.name }}</td>
            <td>{{ s.department }}</td>
            <td>{{ s.year }}</td>
            <td>{{ s.phone }}</td>
            <td :class="riskClass(s.risk)">{{ s.risk }}</td>

            <td>
              <button class="btn btn-info btn-sm" @click="openModal(s)">
                View
              </button>
            </td>
          </tr>
        </tbody>
      </table>

      <div v-else class="text-center text-muted">
        No results found.
      </div>

      <!-- PAGINATION -->
      <nav v-if="totalPages > 1" class="mt-3">
        <ul class="pagination justify-content-center">

          <li class="page-item" :class="{ disabled: currentPage === 1 }">
            <a class="page-link" href="#" @click.prevent="changePage(currentPage - 1)">
              Previous
            </a>
          </li>

          <li
            v-for="page in totalPages"
            :key="page"
            class="page-item"
            :class="{ active: page === currentPage }"
          >
            <a class="page-link" href="#" @click.prevent="changePage(page)">
              {{ page }}
            </a>
          </li>

          <li class="page-item" :class="{ disabled: currentPage === totalPages }">
            <a class="page-link" href="#" @click.prevent="changePage(currentPage + 1)">
              Next
            </a>
          </li>

        </ul>
      </nav>

      <!-- BUTTONS -->
      <div class="text-center mt-4 d-flex justify-content-center gap-3">
        <button class="btn btn-success" @click="exportCSV">⬇ Export CSV</button>
        <button class="btn btn-secondary" @click="goBack">Back</button>
        <button class="btn btn-primary" @click="goToDashboard">📊 View Analytics</button>
      </div>

    </div>
  </div>

  <!-- DETAIL MODAL -->
  <div
    v-if="showModal"
    class="modal-overlay"
    @click.self="closeModal"
  >
    <div class="modal-box">
      <h4 class="mb-3">{{ selectedStudent.name }}</h4>

      <p><strong>Department:</strong> {{ selectedStudent.department }}</p>
      <p><strong>Year:</strong> {{ selectedStudent.year }}</p>
      <p><strong>Phone:</strong> {{ selectedStudent.phone }}</p>
      <p><strong>Risk Level:</strong> 
        <span :class="riskClass(selectedStudent.risk)">
          {{ selectedStudent.risk }}
        </span>
      </p>

      <p><strong>Academic Issues:</strong> {{ selectedStudent.academicIssues }}</p>
      <p><strong>Attendance Issue:</strong> {{ selectedStudent.attendanceIssue }}</p>
      <p><strong>Financial Issue:</strong> {{ selectedStudent.financialIssue }}</p>

      <button class="btn btn-danger mt-3" @click="closeModal">Close</button>
    </div>
  </div>

</template>

<script lang="ts">
import { useRoute, useRouter } from "vue-router";
import { ref, computed } from "vue";

export default {
  setup() {
    const route = useRoute();
    const router = useRouter();

    const students = ref(JSON.parse(route.query.result || "[]"));

    const searchQuery = ref("");
    const highRiskOnly = ref(false);

    const goBack = () => router.push("/");

    const selectedSetId = ref(route.query.set_id || null);


    const goToDashboard = () => {
  if (!selectedSetId.value) {
    alert("Set ID missing. Cannot open dashboard.");
    return;
  }

  router.push({
    path: "/dashboard",
    query: { set_id: selectedSetId.value }
  });
};


  



  
 
    // ====================================================
    // MODAL CONTROLS
    // ====================================================
    const showModal = ref(false);
    const selectedStudent = ref<any>({});

    const openModal = (student: any) => {
      selectedStudent.value = student;
      showModal.value = true;
    };

    const closeModal = () => {
      showModal.value = false;
    };

    // RISK COLOR TAGS
    const riskClass = (risk: string) => {
      if (risk === "High") return "text-danger fw-bold";
      if (risk === "Medium") return "text-warning fw-bold";
      return "text-success fw-bold";
    };

    // FILTER (Search + High Risk)
    const filteredStudents = computed(() => {
      let list = students.value;

      if (searchQuery.value.trim()) {
        const q = searchQuery.value.toLowerCase();
        list = list.filter((s: any) =>
          s.name.toLowerCase().includes(q) ||
          s.department.toLowerCase().includes(q) ||
          s.risk.toLowerCase().includes(q)
        );
      }

      if (highRiskOnly.value) {
        list = list.filter((s: any) => s.risk === "High");
      }

      return list;
    });

    // EXPORT CSV
    const exportCSV = () => {
      const rows = filteredStudents.value;

      if (rows.length === 0) {
        alert("No data to export!");
        return;
      }



      const headers = [
        "Name",
        "Department",
        "Year",
        "Phone",
        "Risk",
        "Academic Issues",
        "Attendance Issue",
        "Financial Issue"
      ];

      const csvContent = [
        headers.join(","),
        ...rows.map((row: any) =>
          [
            row.name,
            row.department,
            row.year,
            row.phone,
            row.risk,
            `"${row.academicIssues}"`,
            `"${row.attendanceIssue}"`,
            `"${row.financialIssue}"`
          ].join(",")
        )
      ].join("\n");

      const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);

      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", "students_risk_results.csv");
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    };

    // PAGINATION
    const currentPage = ref(1);
    const perPage = 10;

    const totalPages = computed(() =>
      Math.ceil(filteredStudents.value.length / perPage)
    );

    const paginatedStudents = computed(() => {
      const start = (currentPage.value - 1) * perPage;
      return filteredStudents.value.slice(start, start + perPage);
    });

    const changePage = (page: number) => {
      if (page >= 1 && page <= totalPages.value) {
        currentPage.value = page;
      }
    };

    return {
      searchQuery,
      highRiskOnly,
      students,
      filteredStudents,
      paginatedStudents,
      currentPage,
      totalPages,
      changePage,
      goBack,
      riskClass,
      exportCSV,
      showModal,
      selectedStudent,
      openModal,
      closeModal,
      goToDashboard
    };
  }
};
</script>

<style scoped>

.svg-grid-bg {
  background-color: #111;
  background-image:
    linear-gradient(rgba(255,255,255,0.05) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,0.05) 1px, transparent 1px);
  background-size: 40px 40px;
  min-height: 100vh;    /* ensures full height */
  width: 100%;
}



.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 999;
}

.modal-box {
  background: white;
  padding: 25px;
  width: 450px;
  border-radius: 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.2);
}
</style>
