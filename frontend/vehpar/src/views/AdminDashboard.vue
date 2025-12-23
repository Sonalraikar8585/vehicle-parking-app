// File: src/views/AdminDashboard.vue
<template>
  <div class="dashboard">
    <h2 class="title">Admin Dashboard</h2>
    <div class="cards">
      <router-link to="/add-parking-lot" class="card">Add Parking Lot</router-link>
      <router-link to="/view-parking-lots" class="card">View Parking Lots</router-link>
    </div>
  </div>
</template>

<script>
export default {
  name: 'AdminDashboard',
};
</script>

<style scoped>
.dashboard {
  padding: 2rem;
  text-align: center;
}
.title {
  font-size: 2rem;
  margin-bottom: 2rem;
}
.cards {
  display: flex;
  justify-content: center;
  gap: 2rem;
}
.card {
  display: inline-block;
  padding: 1.5rem;
  border: 1px solid #ccc;
  border-radius: 8px;
  background: #f9f9f9;
  text-decoration: none;
  color: #333;
  font-weight: bold;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: all 0.2s ease-in-out;
}
.card:hover {
  background-color: #e6f7ff;
  border-color: #1890ff;
  color: #1890ff;
}
</style>
