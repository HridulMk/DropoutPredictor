<template>
  <div class="register-page">
    <div class="bg-pattern" aria-hidden="true"></div>
    <main class="center">
      <section class="card">
        <div class="card-head">
          <h1>Create account</h1>
          <p class="text-muted">We'll only ask a few details to get you started.</p>
        </div>

        <form class="form" @submit.prevent="register">
          <label class="field">
            <span class="label-text">Username</span>
            <input v-model="username" class="input" autocomplete="username" />
          </label>

          <label class="field">
            <span class="label-text">Password</span>
            <div class="input-wrap">
              <input :type="showPassword ? 'text' : 'password'" v-model="password" class="input" autocomplete="new-password" />
              <button type="button" class="pw-toggle" @click="showPassword = !showPassword" :aria-pressed="showPassword" :title="showPassword ? 'Hide password' : 'Show password'">
                <svg v-if="showPassword" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9.88 9.88a3 3 0 1 0 4.24 4.24"></path><path d="M10.73 13.31a6 6 0 0 0-7.44 6.78"></path><path d="M2.38 2.38L21.62 21.62"></path><path d="M16.61 16.61A6 6 0 0 1 10.73 20.69"></path><path d="M12 7a6 6 0 0 1 6 6m0 0 3.5 3.5m-3.5-3.5 1.5 1.5M10.73 13.31A6 6 0 0 1 7.31 16.61"></path></svg>
                <svg v-else xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"></path><circle cx="12" cy="12" r="3"></circle></svg>
              </button>
            </div>
            <div class="pw-meter" v-if="password">
              <div :class="['bar', pwLevel()]" :style="{width: pwPercent() + '%'}"></div>
              <div class="pw-label">{{ pwText() }}</div>
            </div>
          </label>

          <label class="field">
            <span class="label-text">Confirm Password</span>
            <div class="input-wrap">
              <input :type="showConfirm ? 'text' : 'password'" v-model="confirmPassword" class="input" autocomplete="new-password" />
              <button type="button" class="pw-toggle" @click="showConfirm = !showConfirm" :aria-pressed="showConfirm" :title="showConfirm ? 'Hide password' : 'Show password'">
                <svg v-if="showConfirm" xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M9.88 9.88a3 3 0 1 0 4.24 4.24"></path><path d="M10.73 13.31a6 6 0 0 0-7.44 6.78"></path><path d="M2.38 2.38L21.62 21.62"></path><path d="M16.61 16.61A6 6 0 0 1 10.73 20.69"></path><path d="M12 7a6 6 0 0 1 6 6m0 0 3.5 3.5m-3.5-3.5 1.5 1.5M10.73 13.31A6 6 0 0 1 7.31 16.61"></path></svg>
                <svg v-else xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 12s3-7 10-7 10 7 10 7-3 7-10 7-10-7-10-7Z"></path><circle cx="12" cy="12" r="3"></circle></svg>
              </button>
            </div>
            <div class="pw-match" v-if="confirmPassword">
              <span :class="{'ok': password === confirmPassword, 'bad': password !== confirmPassword}">
                {{ password === confirmPassword ? 'Passwords match' : 'Passwords do not match' }}
              </span>
            </div>
          </label>

          <label class="field">
            <span class="label-text">Institution</span>
            <input v-model="institution" class="input" />
          </label>

          <label class="field">
            <span class="label-text">Designation</span>
            <input v-model="designation" class="input" />
          </label>

          <label class="field">
            <span class="label-text">Institution ID</span>
            <input v-model="externalId" class="input" />
          </label>

          <div class="actions">
            <button type="submit" class="btn primary" :disabled="loading || password !== confirmPassword">{{ loading ? 'Creating...' : 'Create account' }}</button>
            <button type="button" class="btn secondary-ghost" @click="$router.push('/login')">Back to login</button>
          </div>

          <p v-if="error" class="error">{{ error }}</p>
          <p v-if="success" class="success">{{ success }}</p>
        </form>
      </section>
    </main>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import api from '@/api/api'

const username = ref('')
const password = ref('')
const confirmPassword = ref('')
const loading = ref(false)
const error = ref('')
const success = ref('')
const institution = ref('')
const designation = ref('')
const externalId = ref('')
const showPassword = ref(false)
const showConfirm = ref(false)

function pwScore(pw){
  if(!pw) return 0
  let score = 0
  // Adopted the consistent 0-4 scoring logic
  if(pw.length > 7) score += 1
  if(/[A-Z]/.test(pw)) score += 1
  if(/[0-9]/.test(pw)) score += 1
  if(/[^A-Za-z0-9]/.test(pw)) score += 1
  return score
}

const pwLevel = () => {
  const s = pwScore(password.value)
  if(s >= 4) return 'strong'
  if(s >= 2) return 'medium'
  return 'weak'
}

const pwPercent = () => Math.min(100, (pwScore(password.value) / 4) * 100)

const pwText = () => {
  const s = pwScore(password.value)
  if(s >= 4) return 'Strong'
  if(s === 3) return 'Good'
  if(s >= 2) return 'Medium'
  return 'Weak'
}

async function register() {
  error.value = ''
  success.value = ''
  if (password.value !== confirmPassword.value) {
    error.value = 'Passwords do not match'
    return
  }
  loading.value = true
  try {
    const payload = {
      username: username.value,
      password: password.value,
      institution: institution.value,
      designation: designation.value,
      external_id: externalId.value,
    }
    // Assuming the API endpoint for registration is correct
    const res = await api.post('auth/register/', payload) 
    
    localStorage.setItem('username', username.value)
    success.value = 'Account created successfully! Redirecting to login...'
    setTimeout(() => {
      window.location.href = '/login'
    }, 1500)
  } catch (e) {
    const apiError = e.response?.data?.error || JSON.stringify(e.response?.data) || 'Registration failed'
    error.value = apiError
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
/*
  ======================================================
  STYLES: High-Contrast Dark Theme
  ======================================================
*/

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800&display=swap');

:root {
  /* BACKGROUND: PURE DARK */
  --bg-primary: #000000; 
  --bg-secondary: #000008; 
  
  /* TEXT */
  --text-primary: #ffffff;
  --text-muted: #c8c8d8; 
  
  /* ACCENT & FOCUS */
  --accent-purple: #a55eea; 
  --accent-cyan: #1de9f5; 
  
  /* COMPONENTS */
  --card-bg: rgba(255, 255, 255, 0.05); 
  --card-border: #3a3a5e;
  --input-border: #4e4e7c;
  --input-focus-shadow: rgba(165, 94, 234, 0.6); 
  --error-color: #f87171; /* red */
  --success-color: #34d399; /* green */
}

.register-page{ 
  min-height:100vh; 
  font-family:Inter, system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial; 
  color:var(--text-primary); 
  background: linear-gradient(180deg,var(--bg-primary), var(--bg-secondary)); 
  position:relative; 
  overflow:hidden 
}

/* Background pattern adjusted for darker BG */
.bg-pattern{ 
  position:absolute; 
  inset:0; 
  background-image: radial-gradient(rgba(255,255,255,0.01) 1px, transparent 1px);
  background-size:24px 24px; 
  opacity:0.2; 
  filter:blur(3px) 
}
.bg-pattern::after{ 
  content:''; 
  position:absolute; 
  inset:0; 
  background:linear-gradient(120deg, rgba(165,94,234,0.08), rgba(29,233,245,0.06)); 
  mix-blend-mode:overlay 
}

.center{ 
  min-height:100vh; 
  display:flex; 
  align-items:center; 
  justify-content:center; 
  padding:48px 20px; 
  z-index:2; 
  position:relative 
}

.card{ 
  width:480px; 
  max-width:94vw; 
  background:var(--card-bg); 
  border:1px solid var(--card-border); 
  padding:32px; /* Increased padding */
  border-radius:18px; 
  box-shadow: 0 10px 40px rgba(0,0,0,0.7), 0 0 0 1px rgba(255, 255, 255, 0.03); 
  backdrop-filter: blur(12px); 
}

.card-head h1{ margin:0; font-size:24px; font-weight:700 }
/* New class for muted text */
.card-head .text-muted{ margin-top:6px; color:var(--text-muted); font-size:14px; }

.form{ margin-top:24px; display:flex; flex-direction:column; gap:16px } /* Increased gap */
.field{ display:flex; flex-direction:column; gap:6px }
.label-text{ font-size:13px; color:var(--text-muted); font-weight: 500; }

.input{ 
  background: rgba(0, 0, 0, 0.2); 
  border:1px solid var(--input-border); 
  padding:14px 16px; 
  border-radius:12px; 
  color:var(--text-primary); 
  outline:none; 
  transition:box-shadow .2s, border-color .2s, background-color .2s;
  font-size: 15px;
}
.input:focus{ 
  border-color: var(--accent-purple); 
  box-shadow: 0 0 0 3px var(--input-focus-shadow); 
  background: rgba(0, 0, 0, 0.45);
}

.actions{ display:flex; gap:12px; margin-top:16px } 
.btn{ 
  padding:12px 16px; 
  border-radius:12px; 
  border:0; 
  cursor:pointer; 
  font-weight:700; /* Bolder text for visibility */
  transition: transform .14s, opacity .14s, box-shadow .14s;
  flex-grow: 1; 
}

/* Primary Button */
.btn.primary{ 
  background: linear-gradient(90deg, var(--accent-purple), var(--accent-cyan)); 
  color:white; 
  box-shadow:0 8px 25px rgba(165, 94, 234, 0.35); 
}
.btn.primary:hover{ 
  transform:translateY(-1px); 
  box-shadow:0 12px 30px rgba(165, 94, 234, 0.5); 
}
.btn.primary:disabled{ 
  opacity:0.5; 
  cursor:not-allowed;
  transform:none;
  box-shadow: none;
}

/* Secondary/Ghost Button (new class) */
.btn.secondary-ghost{ 
  background:transparent; 
  color:var(--text-muted); 
  border:1px solid var(--card-border); 
}
.btn.secondary-ghost:hover{
  background: rgba(255, 255, 255, 0.08); 
  color: var(--text-primary);
  transform:translateY(-1px);
  border-color: var(--input-border);
}

.error{ color:var(--error-color); margin-top:12px; font-size:14px; text-align:center; padding: 8px 0; }
.success{ color:var(--success-color); margin-top:12px; font-size:14px; text-align:center; padding: 8px 0; }

.input-wrap{ position:relative }
/* Password toggle styling for icons */
.pw-toggle{ 
  position:absolute; 
  right:12px; 
  top:50%; 
  transform:translateY(-50%); 
  background:transparent; 
  border:0; 
  color:var(--text-muted); 
  cursor:pointer; 
  padding:6px;
  line-height: 0;
  transition: color .15s;
}
.pw-toggle:hover{
  color: var(--accent-purple);
}

.pw-meter{ margin-top:8px; display:flex; align-items:center; gap:10px }
.pw-meter .bar{ 
  height:8px; /* Thicker bar */
  border-radius:4px; 
  background:var(--input-border); 
  flex-grow: 1;
  overflow: hidden;
}
/* Strength bar logic using pseudo-element for smooth transition */
.pw-meter .bar::after{
    content: '';
    display: block;
    height: 100%;
    width: 100%;
    transform: translateX(-100%);
    transition: transform .3s ease;
}
/* Color definitions for strength */
.pw-meter .bar.weak::after{ transform: translateX(calc(-100% + v-bind('pwPercent()') * 1%)); background-color:#ff7b7b; }
.pw-meter .bar.medium::after{ transform: translateX(calc(-100% + v-bind('pwPercent()') * 1%)); background-color:#ffc107; }
.pw-meter .bar.strong::after{ transform: translateX(calc(-100% + v-bind('pwPercent()') * 1%)); background-color:#34d399; }

.pw-label{ 
  font-size:13px; 
  color:var(--text-muted);
  width: 50px; 
  text-align: right;
}

/* Password Match Feedback */
.pw-match{ margin-top:6px; font-size: 13px; font-weight: 500;}
.pw-match .ok{ color:var(--success-color); }
.pw-match .bad{ color:var(--error-color); }

/* subtle card animation (kept) */
.card{ transform-origin:center; animation: pop .18s ease both }
@keyframes pop{ from{ transform: translateY(6px) scale(.995); opacity:0 } to{ transform:none; opacity:1 } }

@media (max-width:520px){ 
  .card{ padding:24px; width:100%; } 
  .actions{ flex-direction: column; }
  .btn{ flex-grow: 1; }
}

</style>