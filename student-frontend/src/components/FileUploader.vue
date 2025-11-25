<template>
  <div class="alert alert-danger mt-3" v-if="message">
    {{ message }}
  </div>

  <div>

    <!-- Attendance -->
    <div class="mb-3">
      <label class="form-label">Attendance File</label>
      <input
        type="file"
        class="form-control"
        @change="(e) => onFileChange(e, 'attendance')"
      />
      <div v-if="files.attendance" class="text-success mt-1">
        ✔ {{ files.attendance.name }}
      </div>

      <div class="text-muted small mt-2">
        <strong>Required Columns:</strong><br />
        - StudentID<br />
        - Name<br />
        - Department<br />
        - Year<br />
        - Phone<br />
        - Attendance<br />
        - Gender
      </div>
    </div>

    <!-- Marks -->
    <div class="mb-3">
      <label class="form-label">Marks File</label>
      <input
        type="file"
        class="form-control"
        @change="(e) => onFileChange(e, 'marks')"
      />
      <div v-if="files.marks" class="text-success mt-1">
        ✔ {{ files.marks.name }}
      </div>

      <div class="text-muted small mt-2">
        <strong>Required Columns:</strong><br />
        - StudentID<br />
        - subject<br />
        - latest_marks<br />
        - max_marks<br />
        - attempt_no<br />
        - total_attempts<br />
        - pass_mark<br />
        - status
      </div>
    </div>

    <!-- Fees -->
    <div class="mb-3">
      <label class="form-label">Fees File</label>
      <input
        type="file"
        class="form-control"
        @change="(e) => onFileChange(e, 'fees')"
      />
      <div v-if="files.fees" class="text-success mt-1">
        ✔ {{ files.fees.name }}
      </div>

      <div class="text-muted small mt-2">
        <strong>Required Columns:</strong><br />
        - StudentID<br />
        - Total_Fees<br />
        - Fees_Paid
      </div>
    </div>

    <!-- Upload Button -->
    <button
      class="btn btn-primary w-100"
      @click="submitFiles"
      :disabled="loading"
    >
      <span v-if="!loading">Upload Files</span>
      <span v-else>Uploading...</span>
    </button>

    <div v-if="loading" class="text-center mt-3">
      <div class="spinner-border text-primary" role="status">
        <span class="visually-hidden">Loading...</span>
      </div>
      <p class="mt-2">Uploading & Processing...</p>
    </div>

  </div>
</template>

<script lang="ts">
import api from '@/api/api'

export default {
  data() {
    return {
      files: {
        attendance: null as File | null,
        marks: null as File | null,
        fees: null as File | null,
      },
      message: "",
      loading: false,
    };
  },

  methods: {
    onFileChange(event: Event, type: "attendance" | "marks" | "fees") {
      const input = event.target as HTMLInputElement;
      const file = input.files?.[0] || null;
      this.files[type] = file;
    },

    async submitFiles() {
      if (!this.files.attendance || !this.files.marks || !this.files.fees) {
        this.message = "⚠ Please upload all 3 files.";
        return;
      }

      this.loading = true;
      this.message = "";

      const formData = new FormData();
      formData.append("attendance", this.files.attendance);
      formData.append("marks", this.files.marks);
      formData.append("fees", this.files.fees);

      try {
        // Use axios api client which automatically attaches JWT from localStorage
        const res = await api.post("upload/", formData, {
          headers: { "Content-Type": "multipart/form-data" },
        });

        const data = res.data || {};

        const setId = data.set_id;

        if (!setId) {
          this.message = "⚠ Backend did not return a set_id!";
          this.loading = false;
          return;
        }

        this.loading = false;

        // push to results page with the returned students
        this.$router.push({
          path: "/result",
          query: {
            result: JSON.stringify(data.students_at_risk || []),
            set_id: setId,
          },
        });

      } catch (err: any) {
        console.error("Upload error:", err);
        // axios error handling
        const status = err?.response?.status;
        const respData = err?.response?.data || {};

        if (status === 401) {
          this.message = "Unauthorized. Please log in before uploading.";
        } else if (respData && (respData.detail || respData.error)) {
          this.message = respData.detail || respData.error;
        } else {
          this.message = "❌ Error uploading files!";
        }

        this.loading = false;
      }
    },
  },
};
</script>

<style scoped>
.text-muted {
  color: rgba(0, 150, 255, 0.75) !important;
}
.form-label {
  color: white;
}
</style>
