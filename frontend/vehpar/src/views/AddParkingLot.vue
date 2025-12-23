// File: src/views/AddParkingLot.vue
<template>
  <div class="form-container">
    <h2>Add Parking Lot</h2>
    <form @submit.prevent="submitForm">
      <input v-model="name" type="text" placeholder="Parking Lot Name" required />
      <input v-model="location" type="text" placeholder="Location" required />
      <input v-model.number="slots" type="number" placeholder="Number of Slots" required />
      <button type="submit">Add</button>
    </form>
  </div>
</template>

<script>
export default {
  name: 'AddParkingLot',
  data() {
    return {
      name: '',
      location: '',
      slots: null
    };
  },
  methods: {
    async submitForm() {
      try {
        const res = await fetch('http://localhost:5000/api/add-parking-lot', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ name: this.name, location: this.location, slots: this.slots })
        });
        const data = await res.json();
        alert(data.message || 'Parking Lot Added');
      } catch (err) {
        alert('Error adding parking lot');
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
  background: #f2f2f2;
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
  background: #007bff;
  border: none;
  color: white;
  font-weight: bold;
  border-radius: 4px;
  cursor: pointer;
}
button:hover {
  background: #0056b3;
}
</style>
