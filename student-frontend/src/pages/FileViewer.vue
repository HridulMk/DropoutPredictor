<template>
    <div class="container mt-5">
      <div class="d-flex justify-content-between align-items-center mb-4">
        <h2>File Preview</h2>
        <button class="btn btn-primary" @click="$router.back()">⬅ Back</button>
      </div>
  
      <table class="table table-bordered table-striped" v-if="rows.length">
        <thead class="table-dark">
          <tr>
            <th v-for="(col, index) in columns" :key="index">
              {{ col }}
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(row, rIndex) in rows" :key="rIndex">
            <td v-for="(col, cIndex) in columns" :key="cIndex">
              {{ row[col] }}
            </td>
          </tr>
        </tbody>
      </table>
  
      <div v-if="rows.length === 0" class="text-center text-muted mt-5">
        Loading CSV...
      </div>
    </div>
  </template>
  
  <script>
  import Papa from "papaparse";
  
  export default {
    data() {
      return {
        columns: [],
        rows: [],
      };
    },
  
    async mounted() {
      const fileUrl = this.$route.query.file;
  
      if (!fileUrl) return;
  
      const fullUrl = "http://127.0.0.1:8000" + fileUrl;
  
      const response = await fetch(fullUrl);
      const csvText = await response.text();
  
      Papa.parse(csvText, {
        header: true,
        complete: (result) => {
          this.rows = result.data;
          this.columns = result.meta.fields;
        },
      });
    },
  };
  </script>
  