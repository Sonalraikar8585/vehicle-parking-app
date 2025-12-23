<template>
  <div>
    <nav class="navbar navbar-expand navbar-dark bg-dark px-3">
      <router-link class="navbar-brand" to="/">VehicleParking</router-link>
      <div class="navbar-nav ms-auto">
        <router-link class="nav-link text-white" v-if="!isLoggedIn" to="/login">Login</router-link>
        <router-link class="nav-link text-white" v-if="!isLoggedIn" to="/register">Register</router-link>
        <router-link class="nav-link text-white" v-if="isLoggedIn" to="/dashboard">Dashboard</router-link>
        <button class="btn btn-outline-light btn-sm ms-2" v-if="isLoggedIn" @click="logout">Logout</button>
      </div>
    </nav>

    <div v-if="isHomePage" class="welcome-section">
      <div class="welcome-box">
        <h1>Welcome to Vehicle Parking App</h1>
        <p>Book slots easily, manage your reservations, and avoid the hassle of searching for parking. Join now and park smartly!</p>
      </div>
    </div>

    <div :class="containerClass">
      <router-view />
    </div>
  </div>
</template>

<script setup>
import { useRoute, useRouter } from 'vue-router';
import { computed } from 'vue';

const route = useRoute();
const router = useRouter();

const fullPageRoutes = ['/login', '/register'];
const containerClass = computed(() =>
  fullPageRoutes.includes(route.path) || route.path === '/' ? '' : 'container mt-4'
);

const isHomePage = computed(() => route.path === '/');
const isLoggedIn = computed(() => !!localStorage.getItem('token'));

function logout() {
  localStorage.removeItem('token');
  router.push('/login');
}
</script>

<style>
body {
  margin: 0;
  font-family: 'Segoe UI', sans-serif;
  background: #f4f7f9;
}

.welcome-section {
  background: linear-gradient(to right, #203a43, #2c5364);
  color: white;
  padding: 4rem 1rem;
  text-align: center;
}

.welcome-box {
  max-width: 600px;
  margin: 0 auto;
}

.welcome-box h1 {
  font-size: 2.5rem;
  margin-bottom: 1rem;
}

.welcome-box p {
  font-size: 1.2rem;
}
</style>
