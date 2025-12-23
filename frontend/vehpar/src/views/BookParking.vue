// File: src/views/BookParking.vue
<template>
  <div class="form-container">
    <h2>Book Parking Slot</h2>
    <form @submit.prevent="bookSlot">
      <select v-model="lotId" required>
        <option disabled value="">Select Parking Lot</option>
        <option v-for="lot in parkingLots" :key="lot.id" :value="lot.id">
          {{ lot.name }} ({{ lot.location }})
        </option>
      </select>
      <input v-model="vehicleNumber" type="text" placeholder="Vehicle Number" required />
      <button type="submit">Book Slot</button>
    </form>
  </div>
</template>

<script>
export default {
  name: 'BookParking',
  data() {
    return {
      lotId: '',
      vehicleNumber: '',
      parkingLots: []
    };
  },
  mounted() {
    this.fetchParkingLots();
  },
  methods: {
    async fetchParkingLots() {
      const res = await fetch('http://localhost:5000/api/parking-lots');
      this.parkingLots = await res.json();
    },
    async bookSlot() {
      try {
        const res = await fetch('http://localhost:5000/api/book-parking', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ lot_id: this.lotId, vehicle_number: this.vehicleNumber })
        });
        const data = await res.json();
        alert(data.message || 'Slot booked');
      } catch (err) {
        alert('Booking failed');
      }
    }
  }
};
</script>

<style scoped>
.form-container {
  max-width: 500px;
  margin: auto;
  padding: 2rem;
  background: #e6f2ff;
  border-radius: 8px;
}
select, input {
  display: block;
  width: 100%;
  margin-bottom: 1rem;
  padding: 0.75rem;
  border: 1px solid #ccc;
  border-radius: 4px;
}
button {
  width: 100%;
  padding: 0.75rem;
  background: #1890ff;
  border: none;
  color: white;
  font-weight: bold;
  border-radius: 4px;
  cursor: pointer;
}
button:hover {
  background: #005cbf;
}
</style>
