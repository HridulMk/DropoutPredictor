<template>
    <div class="container mt-4">
      <div class="d-flex justify-content-between align-items-center mb-3">
        <h3>Full Merged Dataset</h3>
        <div>
          <button class="btn btn-outline-secondary me-2" @click="$router.back()">Back</button>
          <button class="btn btn-primary" @click="reload">Reload</button>
        </div>
      </div>
  
      <div class="mb-3">
        <small class="text-muted">
          Showing merged dataset. You can pass <code>?set_id=3</code> or
          <code>?attendance_path=/mnt/data/attendance.csv&amp;marks_path=/mnt/data/marks.csv&amp;fees_path=/mnt/data/fees.csv</code>
        </small>
      </div>
  
      <div v-if="loading" class="text-center my-5">
        <div class="spinner-border" role="status"></div>
        <div class="mt-2">Loading merged dataset...</div>
      </div>
  
      <div v-if="error" class="alert alert-danger">{{ error }}</div>
  
      <div v-if="!loading && !error">
        <div class="mb-2">
          <strong>Total rows:</strong> {{ totalRows }} &nbsp;|&nbsp;
          <strong>Page:</strong> {{ page }} / {{ totalPages }}
        </div>
  
        <div class="table-responsive" style="max-height:60vh; overflow:auto;">
          <table class="table table-sm table-bordered">
            <thead class="table-light" style="position: sticky; top: 0; z-index: 2;">
              <tr>
                <th v-for="col in columns" :key="col">{{ col }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, idx) in rows" :key="idx">
                <td v-for="col in columns" :key="col + '-' + idx">
                  {{ row[col] }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
  
        <!-- pagination controls -->
        <nav class="mt-3" v-if="totalPages > 1">
          <ul class="pagination">
            <li class="page-item" :class="{ disabled: page === 1 }">
              <a class="page-link" href="#" @click.prevent="goPage(page - 1)">Prev</a>
            </li>
  
            <li
              v-for="p in pageNumbers"
              :key="p"
              class="page-item"
              :class="{ active: p === page }"
            >
              <a class="page-link" href="#" @click.prevent="goPage(p)">{{ p }}</a>
            </li>
  
            <li class="page-item" :class="{ disabled: page === totalPages }">
              <a class="page-link" href="#" @click.prevent="goPage(page + 1)">Next</a>
            </li>
          </ul>
        </nav>
      </div>
    </div>
  </template>
  
  <script lang="ts">
  import { useRoute } from "vue-router";
  import { ref, computed, onMounted } from "vue";
  
  export default {
    setup() {
      const route = useRoute();
      const page = ref(Number(route.query.page || 1));
      const perPage = ref(Number(route.query.per_page || 50));
      const loading = ref(false);
      const error = ref("");
      const columns = ref<string[]>([]);
      const rows = ref<any[]>([]);
      const totalRows = ref(0);
      const totalPages = ref(1);
  
      const fetchData = async () => {
        loading.value = true;
        error.value = "";
        try {
          const params = new URLSearchParams();
          if (route.query.set_id) params.append("set_id", String(route.query.set_id));
          if (route.query.attendance_path) params.append("attendance_path", String(route.query.attendance_path));
          if (route.query.marks_path) params.append("marks_path", String(route.query.marks_path));
          if (route.query.fees_path) params.append("fees_path", String(route.query.fees_path));
          params.append("page", String(page.value));
          params.append("per_page", String(perPage.value));
  
          const resp = await fetch(`http://127.0.0.1:8000/api/full-dataset/?${params.toString()}`);
          const data = await resp.json();
          if (!resp.ok) {
            error.value = data.error || JSON.stringify(data);
          } else {
            columns.value = data.columns || [];
            rows.value = data.rows || [];
            totalRows.value = data.total_rows || 0;
            totalPages.value = data.total_pages || 1;
          }
        } catch (e) {
          error.value = String(e);
        } finally {
          loading.value = false;
        }
      };
  
      const goPage = (p: number) => {
        if (p < 1 || p > totalPages.value) return;
        page.value = p;
        fetchData();
      };
  
      const reload = () => fetchData();
  
      const pageNumbers = computed(() => {
        // show up to 7 page buttons centered on current page
        const maxButtons = 7;
        let start = Math.max(1, page.value - Math.floor(maxButtons / 2));
        let end = Math.min(totalPages.value, start + maxButtons - 1);
        if (end - start + 1 < maxButtons) {
          start = Math.max(1, end - maxButtons + 1);
        }
        const arr = [];
        for (let i = start; i <= end; i++) arr.push(i);
        return arr;
      });
  
      onMounted(fetchData);
  
      return {
        loading,
        error,
        columns,
        rows,
        totalRows,
        page,
        totalPages,
        pageNumbers,
        goPage,
        reload
      };
    }
  };
  </script>
  
  <style scoped>
  .table-responsive {
    background: white;
  }
  </style>
  