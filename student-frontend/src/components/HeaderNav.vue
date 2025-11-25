<template>
  <header class="header">
    <div class="container">
      <div class="brand" @click="$router.push('/')">AiMiNi</div>
      <nav class="nav-links">
        <button v-if="!isAuthenticated" class="btn-link" @click="$router.push('/login')">Login</button>

        <div v-else class="profile-wrapper">
          <button class="btn-link" @click="$router.push('/dashboard')">Dashboard</button>
          <button class="btn-link" @click="$router.push('/history')">History</button>
          <div class="profile" @click.stop="toggleMenu">
            <span class="avatar">👤</span>
            <span class="name">{{ username || 'Account' }}</span>
            <div v-if="showMenu" class="menu" @click.stop>
              <button class="menu-item" @click="goProfile">Profile</button>
              <button class="menu-item" @click="confirmLogout">Logout</button>
            </div>
          </div>
        </div>
      </nav>
    </div>
    <!-- logout modal markup -->
    <div v-if="showLogoutModal" class="modal-backdrop">
      <div class="modal">
        <h3>Confirm sign out</h3>
        <p class="muted">You will be returned to the login screen.</p>
        <div class="modal-actions">
          <button class="btn ghost" @click="cancelLogout">Cancel</button>
          <button class="btn primary" @click="acceptLogout">Sign out</button>
        </div>
      </div>
    </div>
  </header>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const isAuthenticated = ref(!!localStorage.getItem('access_token'))
const username = ref(localStorage.getItem('username') || '')
const showLogoutModal = ref(false)
const showMenu = ref(false)

function toggleMenu() {
  showMenu.value = !showMenu.value
}

function goProfile() {
  showMenu.value = false
  router.push('/dashboard')
}

function doLogout() {
  localStorage.removeItem('access_token')
  localStorage.removeItem('refresh_token')
  localStorage.removeItem('username')
  isAuthenticated.value = false
  showMenu.value = false
  router.push('/login')
}

function confirmLogout() {
  showMenu.value = false
  showLogoutModal.value = true
}

function cancelLogout() {
  showLogoutModal.value = false
}

function acceptLogout() {
  showLogoutModal.value = false
  doLogout()
}

function storageHandler(e) {
  if (e.key === 'access_token') {
    isAuthenticated.value = !!e.newValue
  }
  if (e.key === 'username') {
    username.value = e.newValue || ''
  }
}

onMounted(() => {
  window.addEventListener('storage', storageHandler)
  // close menu on outside click
  document.addEventListener('click', () => (showMenu.value = false))
})

onBeforeUnmount(() => {
  window.removeEventListener('storage', storageHandler)
  document.removeEventListener('click', () => (showMenu.value = false))
})
</script>

<style scoped>
.header{ background: linear-gradient(90deg,#4f46e5,#06b6d4); color: white; padding:12px 0 }
.container{ max-width:1100px; margin:0 auto; display:flex; justify-content:space-between; align-items:center; padding:0 16px }
.brand{ font-weight:700; cursor:pointer }
.nav-links{ display:flex; gap:10px; align-items:center }
.btn-link{ background:transparent; border:0; color:rgba(255,255,255,0.95); cursor:pointer; padding:8px 10px; border-radius:6px }
.profile-wrapper{ display:flex; gap:8px; align-items:center }
.profile{ position:relative; display:flex; gap:8px; align-items:center; cursor:pointer; padding:6px 8px; border-radius:8px; background:rgba(255,255,255,0.06) }
.avatar{ font-size:14px }
.name{ font-size:13px }
.menu{ position:absolute; right:0; top:40px; background:white; color:#0b1220; border-radius:8px; box-shadow:0 6px 18px rgba(2,6,23,0.12); min-width:140px; overflow:hidden }
.menu-item{ width:100%; text-align:left; padding:10px 12px; border:0; background:transparent; cursor:pointer }
.menu-item:hover{ background:#f3f4f6 }

.modal-backdrop{ position:fixed; inset:0; display:flex; align-items:center; justify-content:center; background:rgba(2,6,23,0.5); z-index:60 }
.modal{ background:white; color:#0b1220; padding:18px; border-radius:10px; min-width:280px }
.modal .muted{ color:#64748b; font-size:13px }
.modal-actions{ display:flex; gap:8px; justify-content:flex-end; margin-top:12px }

</style>
