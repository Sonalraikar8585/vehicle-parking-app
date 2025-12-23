<template>
  <div class="d-flex justify-content-center align-items-center min-vh-100 bg-light">
    <div class="card shadow-lg border-0 p-4" style="width: 100%; max-width: 450px">
      <div class="card-body">
        <div class="text-center mb-4">
          <h2 class="text-primary fw-bold">Create Account</h2>
          <p class="text-muted">Register to start managing your account</p>
        </div>
        <form @submit.prevent="handleRegister">
          <div class="mb-3">
            <label class="form-label">Username</label>
            <input
              v-model="username"
              type="text"
              class="form-control"
              placeholder="Enter a username"
              required
            />
          </div>
          <div class="mb-3">
            <label class="form-label">Email</label>
            <input
              v-model="email"
              type="email"
              class="form-control"
              placeholder="Enter your email"
              required
            />
          </div>
          <div class="mb-3">
            <label class="form-label">Password</label>
            <input
              v-model="password"
              type="password"
              class="form-control"
              placeholder="Create a password"
              required
            />
          </div>
          <div class="d-grid mb-3">
            <button class="btn btn-primary" type="submit">Register</button>
          </div>
          <div class="text-center">
            <router-link to="/login" class="text-decoration-none">
              Already have an account? Login here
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
      username: '',
      email: '',
      password: ''
    }
  },
  methods: {
    async handleRegister() {
      const res = await fetch("http://127.0.0.1:5000/api/auth/register", {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          username: this.username,
          email: this.email,
          password: this.password
        })
      })

      const data = await res.json()

      if (res.ok) {
        alert('Registered successfully! Please login.')
        this.$router.push('/login')
      } else {
        alert(data.error || 'Registration failed')
      }
    }
  }
}
</script>
