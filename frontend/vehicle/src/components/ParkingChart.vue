<template>
  <div class="my-4">
    <h5 class="text-center mb-3">{{ title || 'Parking Summary' }}</h5>
    <canvas ref="chartCanvas" style="max-height: 400px; border: 1px dashed gray;"></canvas>
  </div>
</template>

<script>
import { Chart, registerables } from 'chart.js';
import ChartDataLabels from 'chartjs-plugin-datalabels';
import { nextTick } from 'vue';

Chart.register(...registerables, ChartDataLabels);

export default {
  props: {
    chartData: { type: Array, required: true },
    chartLabels: { type: Array, required: true },
    title: { type: String, default: 'Parking Summary' }
  },
  data() {
    return {
      chartInstance: null
    };
  },
  methods: {
    async renderChart() {
      await nextTick();
      const ctx = this.$refs.chartCanvas?.getContext('2d');
      if (!ctx) {
        console.warn("⛔ Chart canvas context not found");
        return;
      }

      const labels = Array.isArray(this.chartLabels) ? this.chartLabels.slice() : [];
      const data = Array.isArray(this.chartData) ? this.chartData.slice() : [];

      console.log("📊 Rendering Chart with:", labels, data);

      if (!labels.length || !data.length) {
        console.warn("⚠️ Chart data empty, skipping render");
        return;
      }

      if (this.chartInstance) {
        this.chartInstance.destroy();
      }

      this.chartInstance = new Chart(ctx, {
        type: 'bar',
        data: {
          labels,
          datasets: [{
            label: 'Total Reservations',
            data,
            backgroundColor: '#0d6efd',
            borderRadius: 5,
            barThickness: 40
          }]
        },
        options: {
          responsive: true,
          plugins: {
            legend: { display: false },
            title: {
              display: true,
              text: this.title,
              font: { size: 18 }
            },
            datalabels: {
              anchor: 'end',
              align: 'top',
              font: { weight: 'bold' },
              formatter: Math.round
            }
          },
          scales: {
            x: {
              title: { display: true, text: 'Parking Lots' }
            },
            y: {
              beginAtZero: true,
              title: { display: true, text: 'Reservation Count' },
              ticks: { precision: 0 }
            }
          }
        },
        plugins: [ChartDataLabels]
      });
    }
  },
  mounted() {
    console.log("🟢 ParkingChart.vue mounted");
    this.renderChart();

    this.$watch(
      () => [this.chartLabels, this.chartData],
      () => {
        console.log("🔄 Chart props changed");
        this.renderChart();
      },
      { deep: true }
    );
  }
};
</script>
