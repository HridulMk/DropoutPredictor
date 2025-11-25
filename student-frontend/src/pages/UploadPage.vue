<template>

    <div class="page-wrapper">
        
  
      <!-- NAVBAR -->
      <!-- <nav class="navbar navbar-expand-lg navbar-dark bg-black bg-opacity-75 shadow-lg fixed-top">
        <div class="container-fluid">
          <a class="navbar-brand fw-bold text-glow">Dropout Predictor</a>
  
          <button
            class="navbar-toggler"
            type="button"
            data-bs-toggle="collapse"
            data-bs-target="#navbarNav"
          >
            <span class="navbar-toggler-icon"></span>
          </button>
  
          <div class="collapse navbar-collapse" id="navbarNav">
            <ul class="navbar-nav ms-auto">
              <li class="nav-item">
                <a class="nav-link" @click="$router.push('/')">Upload</a>
              </li>
              <li class="nav-item">
                <a class="nav-link" @click="$router.push('/history')">History</a>
              </li>
            </ul>
          </div>
        </div>
      </nav> -->
  
      <!-- LIVE BACKGROUND (unchanged) -->
      <div class="live-bg">
        <div class="gradient"></div>
        <div class="particles"></div>
      </div>
  
      <!-- FIXED CONTENT CONTAINER -->
      <main class="content-area d-flex justify-content-center align-items-center">
        <div class="upload-card shadow-lg p-4 rounded-4">
  
          <h2 class="text-center mb-4 fw-bold text-light">
            Upload Your Dataset Files
          </h2>
  
          <FileUploader />
  
          <!-- <div class="text-end mt-4">
            <button class="btn btn-outline-light" @click="$router.push('/history')">
              📁 Upload History
            </button>
          </div> -->
  
        </div>
      </main>
  
      <!-- FOOTER -->
      <footer class="footer bg-black bg-opacity-75 text-white text-center py-3">
        <small>© 2025 Student Dropout Risk Prediction • Dark Theme</small>
      </footer>
  
    </div>
  </template>
  
  <script lang="ts">
  import FileUploader from "../components/FileUploader.vue";
  export default { components: { FileUploader } };
  </script>
  
  <style scoped>
  
  /* 🔧 FIXED LAYOUT — CLEAN ARRANGEMENT */
  .page-wrapper {
    display: flex;
    flex-direction: column;
    min-height: 100vh;
  }
  
  .content-area {
    flex: 1;
    padding-top: 100px; /* space for navbar */
    padding-bottom: 80px; /* space for footer */
  }
  
  /* Keep your existing styles below unchanged! */
  
  /* -------------------------------
     DARK THEME VARIABLES
  --------------------------------*/
  :root {
    --card-bg: rgba(20, 20, 20, 0.85);
    --border-glow: rgba(0, 150, 255, 0.6);
    --text-glow: 0 0 8px rgba(0, 150, 255, 0.9);
  }
  
  /* -------------------------------
     LIVE BACKGROUND SECTION
  --------------------------------*/
  .live-bg {
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    overflow: hidden;
    z-index: -2;
  }
  
  .gradient {
    width: 100%;
    height: 100%;
    background: radial-gradient(circle at 20% 20%, #001122, #000000 80%);
    animation: pulse 8s infinite alternate ease-in-out;
    position: absolute;
  }
  
  @keyframes pulse {
    0% { transform: scale(1); opacity: 0.9; }
    100% { transform: scale(1.2); opacity: 1; }
  }
  
  /* Floating Particles */
  .particles::before, .particles::after {
    content: "";
    position: absolute;
    width: 200%;
    height: 200%;
    background-image: radial-gradient(circle, rgba(0,150,255,0.4) 2px, transparent 4px);
    background-size: 50px 50px;
    animation: moveParticles 40s linear infinite;
    opacity: 0.3;
  }
  
  .particles::after {
    animation-duration: 60s;
    opacity: 0.15;
  }
  
  @keyframes moveParticles {
    from { transform: translate(0, 0); }
    to   { transform: translate(-500px, -500px); }
  }
  
  /* ======================================
   PREMIUM UPLOAD CARD DESIGN
====================================== */
.upload-card {
  width: 500px;
  padding: 25px;
  
  /* Glassmorphic background */
  background: rgba(28, 28, 28, 0.65);
  backdrop-filter: blur(15px) saturate(140%);
  -webkit-backdrop-filter: blur(15px) saturate(140%);

  /* Smooth rounded corners */
  border-radius: 18px;

  /* Border glow */
  border: 1px solid rgba(0, 150, 255, 0.35);

  /* Soft outside shadow */
  box-shadow:
    0 0 10px rgba(0, 150, 255, 0.25),
    0 0 25px rgba(0, 150, 255, 0.12),
    0 0 60px rgba(0, 150, 255, 0.05);

  /* Shine animation */
  position: relative;
  overflow: hidden;
  animation: fadeIn 0.7s ease-out;
}

/* Smooth fade-in animation */
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(12px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* Shine effect line */
.upload-card::before {
  content: "";
  position: absolute;
  top: -120%;
  left: -120%;
  width: 300%;
  height: 300%;
  background: radial-gradient(
    circle,
    rgba(0, 150, 255, 0.18) 0%,
    transparent 60%
  );
  animation: rotateShine 16s linear infinite;
  pointer-events: none;
}

@keyframes rotateShine {
  from { transform: rotate(0deg); }
  to   { transform: rotate(360deg); }
}

/* Hover glow */
.upload-card:hover {
  border-color: rgba(0, 150, 255, 0.55);
  box-shadow:
    0 0 25px rgba(0, 150, 255, 0.4),
    0 0 60px rgba(0, 150, 255, 0.18),
    0 0 120px rgba(0, 150, 255, 0.08);
  transition: 0.3s ease;
}

  
  @keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
  }
  
  /* Navbar + Footer Enhancements */
  .navbar-brand {
    font-size: 1.3rem;
  }
  
  .text-glow {
    text-shadow: var(--text-glow);
  }
  
  .nav-link {
    cursor: pointer;
    color: #aad4ff !important;
    font-weight: 500;
  }
  
  .nav-link:hover {
    text-shadow: var(--text-glow);
  }
  
  .footer {
    position: fixed;
    bottom: 0;
    width: 100%;
  }
  
  </style>
  