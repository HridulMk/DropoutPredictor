<template>
  <div class="login-root">
    <div class="aurora" aria-hidden="true"></div>

    <div class="panel">
      <div class="panel-left">
        <div class="brand">AiMiNi</div>
        <h2>Predict student dropout<br/>with confidence</h2>
        <p class="lead">Securely upload datasets and get clear, explainable dropout risk reports for your institution.</p>
        <ul class="features">
          <li>CSV-driven predictions</li>
          <li>Per-student risk breakdown</li>
          <li>Visual dashboard &amp; reports</li>
        </ul>
      </div>

      <div class="panel-right">
        <form class="card" @submit.prevent="login" novalidate>
          <div class="card-head">
            <h3>Sign in to AiMiNi</h3>
            <p class="muted">Welcome back — enter your credentials to continue</p>
          </div>

          <label class="field">
            <span class="label-text">Username</span>
            <input v-model="username" class="input" autocomplete="username" required aria-required="true" />
          </label>

          <label class="field">
            <span class="label-text">Password</span>
            <div class="input-wrap">
              <input :type="showPassword ? 'text' : 'password'" v-model="password" class="input" autocomplete="current-password" required aria-required="true" />
              <button type="button" class="pw-toggle" @click="showPassword = !showPassword" :aria-pressed="showPassword">{{ showPassword ? 'Hide' : 'Show' }}</button>
            </div>
          </label>

          <div class="row">
            <label class="checkbox">
              <input type="checkbox" v-model="remember" />
              <span>Remember me</span>
            </label>
            <a class="forgot" @click.prevent="$router.push('/register')">Create account</a>
          </div>

          <div class="actions">
            <button class="btn primary" :disabled="loading">{{ loading ? 'Signing in…' : 'Sign in' }}</button>
          </div>

          <p v-if="error" class="error">{{ error }}</p>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRoute } from 'vue-router'
import api from '@/api/api'

const username = ref('')
const password = ref('')
const loading = ref(false)
const error = ref('')
const route = useRoute()
const showPassword = ref(false)
const remember = ref(true)

async function login() {
  error.value = ''
  loading.value = true
  try {
    const res = await api.post('token/', { username: username.value, password: password.value })
    const data = res.data
    if (data.access) {
      localStorage.setItem('access_token', data.access)
      localStorage.setItem('refresh_token', data.refresh)
      localStorage.setItem('username', username.value)
      const redirect = route.query.redirect ? String(route.query.redirect) : '/'
      window.location.href = redirect
    } else {
      error.value = 'Login failed'
    }
  } catch (e) {
    error.value = (e && e.response && (e.response.data?.detail || e.response.data?.error)) || 'Login error'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&display=swap');

:root{
  --bg-1:#05060a;
  --bg-2:#081226;
  --accent1:#7c3aed;
  --accent2:#06b6d4;
  --muted: rgba(255,255,255,0.75);
}

.login-root{ min-height:100vh; display:flex; align-items:center; justify-content:center; background: radial-gradient(1200px 400px at 10% 20%, rgba(124,58,237,0.08), transparent), linear-gradient(180deg,var(--bg-1), var(--bg-2)); font-family:Inter, system-ui, -apple-system, 'Segoe UI', Roboto; color:white; }
.aurora{ position:absolute; width:900px; height:420px; background: linear-gradient(130deg, rgba(124,58,237,0.14), rgba(6,182,212,0.12)); filter: blur(60px); transform:translateY(-40px); z-index:0 }
.panel{ width:960px; max-width:94vw; display:flex; gap:28px; z-index:1 }

.panel-left{ flex:1.1; padding:36px; display:flex; flex-direction:column; gap:18px; justify-content:center }
.brand{ font-weight:800; font-size:20px; color:var(--accent1) }
.panel-left h2{ margin:0; font-size:28px; line-height:1.05 }
.lead{ color:var(--muted); margin:0 }
.features{ margin-top:10px; list-style:none; padding:0; color:var(--muted) }
.features li{ margin:6px 0 }

.panel-right{ width:420px }
.card{ background: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.01)); border:1px solid rgba(255,255,255,0.04); padding:22px; border-radius:12px; box-shadow:0 12px 40px rgba(2,6,23,0.6); backdrop-filter: blur(8px) }
.card-head h3{ margin:0 }
.card-head .muted{ color:var(--muted); font-size:13px }

.field{ display:flex; flex-direction:column; gap:8px; margin-top:12px }
.label-text{ font-size:13px; color:var(--muted) }
.input{ background:transparent; border:1px solid rgba(255,255,255,0.06); padding:12px; border-radius:8px; color:white; outline:none }
.input:focus{ box-shadow: 0 8px 18px rgba(124,58,237,0.06); border-color: rgba(124,58,237,0.9) }

.input-wrap{ position:relative }
.pw-toggle{ position:absolute; right:8px; top:50%; transform:translateY(-50%); background:transparent; border:0; color:var(--muted); cursor:pointer; padding:6px }

.row{ display:flex; justify-content:space-between; align-items:center; margin-top:10px }
.checkbox{ display:flex; gap:8px; align-items:center; color:var(--muted) }
.forgot{ color:var(--muted); font-size:13px; cursor:pointer }

.actions{ margin-top:16px }
.btn{ width:100%; padding:12px; border-radius:10px; border:0; font-weight:700; cursor:pointer }
.btn.primary{ background: linear-gradient(90deg,var(--accent1), var(--accent2)); color:white; box-shadow:0 10px 30px rgba(7,9,23,0.5) }
.btn.primary:disabled{ opacity:0.6; cursor:not-allowed }

.error{ color:#ff8a8a; margin-top:10px; font-size:13px }

@media (max-width:880px){ .panel{ flex-direction:column; align-items:center } .panel-left{ order:2; text-align:center } .panel-right{ width:92% } }

</style>

<style scoped>

.login-page{ 
  min-height:100vh; 
  font-family:Inter, system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial; 
  color:var(--text-primary); 
  background: linear-gradient(180deg,var(--bg-primary), var(--bg-secondary)); 
  position:relative; 
  overflow:hidden 
}

/* Background pattern opacity reduced for darker look */
.bg-pattern{ 
  position:absolute; 
  inset:0; 
  background-image: radial-gradient(rgba(255,255,255,0.01) 1px, transparent 1px); /* Fainter dots */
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
  width:440px; 
  max-width:94vw; 
  background:var(--card-bg); 
  border:1px solid var(--card-border); 
  padding:32px; 
  border-radius:18px; 
  box-shadow: 0 10px 40px rgba(0,0,0,0.7), 0 0 0 1px rgba(255, 255, 255, 0.03); 
  backdrop-filter: blur(12px); 
}

.card-head h1{ margin:0; font-size:24px; font-weight:700 }
.card-head .text-muted{ margin-top:6px; color:var(--text-muted); font-size:14px; }

.form{ margin-top:24px; display:flex; flex-direction:column; gap:16px }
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
  /* 3. INCREASED FONT-WEIGHT FOR TEXT VISIBILITY */
  font-weight:700; 
  transition: transform .14s, opacity .14s, box-shadow .14s;
  flex-grow: 1; 
}

.btn.primary{ 
  background: linear-gradient(90deg, var(--accent-purple), var(--accent-cyan)); 
  color:white; /* Ensure white text */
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

.btn.secondary-ghost{ 
  background:transparent; 
  color:var(--text-muted); 
  border:1px solid var(--card-border); 
}
.btn.secondary-ghost:hover{
  background: rgba(255, 255, 255, 0.08); /* Slightly more visible hover */
  color: var(--text-primary);
  transform:translateY(-1px);
  border-color: var(--input-border);
}

.error{ color:var(--error-color); margin-top:12px; font-size:14px; text-align:center; padding: 8px 0; }

.input-wrap{ position:relative }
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
  height:8px; 
  border-radius:4px; 
  background:var(--input-border); 
  flex-grow: 1;
  overflow: hidden;
}
.pw-meter .bar::after{
    content: '';
    display: block;
    height: 100%;
    width: 100%;
    transform: translateX(-100%);
    transition: transform .3s ease;
}
.pw-meter .bar.weak::after{ transform: translateX(calc(-100% + v-bind('pwPercent()') * 1%)); background-color:#ff7b7b; }
.pw-meter .bar.medium::after{ transform: translateX(calc(-100% + v-bind('pwPercent()') * 1%)); background-color:#ffc107; }
.pw-meter .bar.strong::after{ transform: translateX(calc(-100% + v-bind('pwPercent()') * 1%)); background-color:#34d399; }

.pw-label{ 
  font-size:13px; 
  color:var(--text-muted);
  width: 50px; 
  text-align: right;
}

.card{ transform-origin:center; animation: pop .18s ease both }
@keyframes pop{ from{ transform: translateY(6px) scale(.995); opacity:0 } to{ transform:none; opacity:1 } }

@media (max-width:520px){ 
  .card{ padding:24px; width:100%; } 
  .actions{ flex-direction: column; }
  .btn{ flex-grow: 1; }
}

</style>