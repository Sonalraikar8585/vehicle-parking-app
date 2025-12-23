
// File: src/views/ReleaseParking.vue
<template>
  <div class="form-container">
    <h2>Release Parking Slot</h2>
    <form @submit.prevent="releaseSlot">
      <input v-model="vehicleNumber" type="text" placeholder="Vehicle Number" required />
      <button type="submit">Release Slot</button>
    </form>
  </div>
</template>

<script>
export default {
  name: 'ReleaseParking',
  data() {
    return {
      vehicleNumber: ''
    };
  },
  methods: {
    async releaseSlot() {
      try {
        const res = await fetch('http://localhost:5000/api/release-parking', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ vehicle_number: this.vehicleNumber })
        });
        const data = await res.json();
        alert(data.message || 'Slot released');
      } catch (err) {
        alert('Release failed');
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
  background: #fff4e6;
  border-radius: 8px;
}
input {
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
  background: #ff851b;
  border: none;
  color: white;
  font-weight: bold;
  border-radius: 4px;
  cursor: pointer;
}
button:hover {
  background: #e07b00;
}
</style>
