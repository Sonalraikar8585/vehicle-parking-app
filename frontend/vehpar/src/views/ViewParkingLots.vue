// File: src/views/ViewParking.vue
<template>
  <div class="view-container">
    <h2>My Bookings</h2>
    <ul class="booking-list">
      <li v-for="booking in bookings" :key="booking.id">
        {{ booking.vehicle_number }} - {{ booking.lot_name }} ({{ booking.lot_location }})
      </li>
    </ul>
  </div>
</template>

<script>
export default {
  name: 'ViewParking',
  data() {
    return {
      bookings: []
    };
  },
  mounted() {
    this.fetchBookings();
  },
  methods: {
    async fetchBookings() {
      const res = await fetch('http://localhost:5000/api/my-bookings');
      this.bookings = await res.json();
    }
  }
};
</script>

<style scoped>
.view-container {
  max-width: 600px;
  margin: auto;
  padding: 2rem;
}
.booking-list {
  list-style: none;
  padding: 0;
}
.booking-list li {
  padding: 1rem;
  border: 1px solid #ddd;
  margin-bottom: 1rem;
  border-radius: 4px;
  background: #f0f9ff;
}
</style>
