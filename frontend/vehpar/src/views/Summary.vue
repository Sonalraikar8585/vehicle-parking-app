<template>
  <div class="summary-container">
    <h2 class="text-center mb-4">Parking Spot Summary</h2>

    <div v-if="loading" class="text-center">
      <p>Loading summary...</p>
    </div>

    <div v-else>
      <BarChart :chart-data="chartData" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import axios from 'axios'
import BarChart from '../components/BarChart.vue'

const chartData = ref(null)
const loading = ref(true)

onMounted(async () => {
  try {
    const res = await axios.get('/api/summary')
    const { occupied, available } = res.data

    chartData.value = {
      labels: ['Occupied', 'Available'],
      datasets: [
        {
          label: 'Parking Spots',
          backgroundColor: ['#ff6384', '#36a2eb'],
          data: [occupied, available],
        },
      ],
    }
  } catch (err) {
    console.error('Failed to fetch summary:', err)
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.summary-container {
  max-width: 600px;
  margin: auto;
  padding: 1rem;
  background: white;
  border-radius: 10px;
  box-shadow: 0 0 10px rgba(0, 0, 0, 0.1);
}
</style>
