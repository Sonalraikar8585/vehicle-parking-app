<template>
  <div class="d-flex justify-content-center align-items-center min-vh-100 bg-light">
    <div class="card shadow-lg p-4" style="max-width: 500px; width: 100%">
      <div class="card-body">
        <h2 class="text-center text-primary mb-3">Welcome Back</h2>
        <p class="text-center text-muted mb-2">Login to continue to your dashboard</p>
        <p class="text-center text-secondary small mb-4">
          Manage your parking spots, check reservations, and access your account with ease.
        </p>

        <form @submit.prevent="handleLogin">
          <div class="mb-3">
            <label class="form-label">Email or Username</label>
            <input
              v-model="email"
              type="text"
              class="form-control"
              placeholder="Enter your email or username"
              required
            >
          </div>
          <div class="mb-3">
            <label class="form-label">Password</label>
            <input
              v-model="password"
              type="password"
              class="form-control"
              placeholder="Enter your password"
              required
            >
          </div>
          <div class="d-grid mb-3">
            <button class="btn btn-primary" type="submit">Login</button>
          </div>
          <div class="text-center">
            <router-link to="/register" class="text-decoration-none">
              Don't have an account? Register here
            </router-link>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  data() {
    return {
      email: '',
      password: ''
    }
  },
  methods: {
    async handleLogin() {
      const isAdmin = this.email === 'admin'
      const url = isAdmin ? '/api/auth/admin/login' : '/api/auth/login'

      const res = await fetch(`http://127.0.0.1:5000${url}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email: this.email,
          username: this.email, // for admin
          password: this.password
        })
      })

      const data = await res.json()

      if (res.ok) {
        localStorage.setItem('token', data.token)
        this.$router.push(data.role === 'admin' ? '/admin' : '/user')
      } else {
        alert(data.error || 'Login failed')
      }
    }
  }
}
</script>
