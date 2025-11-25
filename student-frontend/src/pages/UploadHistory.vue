<template>
  <div class="container mt-5">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2>Upload History</h2>
      <button class="btn btn-primary" @click="$router.push('/')">⬅ Back</button>
    </div>

    <table class="table table-bordered table-striped">
      <thead class="table-dark">
        <tr>
          <th>Set ID</th>
          <th>Uploaded At</th>
          <th>Attendance File</th>
          <th>Marks File</th>
          <th>Fees File</th>
          <th>Full Dataset</th>
          <th>Results</th>
        </tr>
      </thead>

      <tbody>
        <tr v-for="item in history" :key="item.set_id">
          <td>{{ item.set_id }}</td>
          <td>{{ formatDate(item.uploaded_at) }}</td>

          <!-- Attendance Viewer -->
          <td>
            <a style="cursor:pointer;" @click="openViewer(item.attendance)">
              View
            </a>
          </td>

          <!-- Marks Viewer -->
          <td>
            <a style="cursor:pointer;" @click="openViewer(item.marks)">
              View
            </a>
          </td>

          <!-- Fees Viewer -->
          <td>
            <a style="cursor:pointer;" @click="openViewer(item.fees)">
              View
            </a>
          </td>

          <!-- Full Dataset -->
          <td>
            <button 
              class="btn btn-outline-primary btn-sm"
              @click="$router.push({ path: '/full-dataset', query: { set_id: item.set_id } })"
            >
              View Full Dataset
            </button>
          </td>

          <!-- NEW: View Results per Set -->
          <td>
            <button 
              class="btn btn-success btn-sm"
              @click="viewResults(item.set_id)"
            >
              View Results
            </button>
          </td>
        </tr>
      </tbody>
    </table>

    <div v-if="history.length === 0" class="text-center mt-5 text-muted">
      No upload history available.
    </div>

  </div>
</template>

<script>
export default {
  data() {
    return {
      history: []
    };
  },

  async mounted() {
    try {
      const response = await fetch("http://127.0.0.1:8000/api/history/");
      this.history = await response.json();
    } catch (err) {
      console.error("Error fetching history:", err);
    }
  },

  methods: {
    formatDate(dateString) {
      return new Date(dateString).toLocaleString();
    },

    openViewer(filePath) {
      this.$router.push({
        path: "/view-file",
        query: { file: filePath }
      });
    },

    // ⭐ Fetch results for that dataset and open result page
    async viewResults(set_id) {
      try {
        const btn = event?.target;
        const res = await fetch(`http://127.0.0.1:8000/api/results/by-set/?set_id=${set_id}`);
        const data = await res.json();

        if (!res.ok) {
          alert(data.error || "Could not load results.");
          return;
        }

        // Pass set_id inside query so ResultPage can read it and open dashboard
        this.$router.push({
          path: "/result",
          query: { result: JSON.stringify(data), set_id: String(set_id) }
        });

      } catch (error) {
        console.error(error);
        alert("Error loading results");
      }
    }
  }
};
</script>

<style scoped>
.table td, .table th {
  vertical-align: middle;
}
</style>
