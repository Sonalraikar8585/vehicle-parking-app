<template>
  <div class="container my-4">
    <h2 class="text-center mb-4">User Dashboard</h2>

    <!-- Available Parking Lots -->
    <div class="card p-4 mb-4">
      <h5 class="mb-3">Available Parking Lots</h5>
      <table class="table">
        <thead>
          <tr>
            <th>Lot</th>
            <th>Address</th>
            <th>Pincode</th>
            <th>Price/hr</th>
            <th>Available Spots</th>
            <th>Reserve</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="lot in lots" :key="lot.id">
            <td>{{ lot.location }}</td>
            <td>{{ lot.address }}</td>
            <td>{{ lot.pincode }}</td>
            <td>₹{{ lot.price }}</td>
            <td>{{ lot.available_spots }}</td>
            <td>
              <button class="btn btn-sm btn-primary" @click="reserveSpot(lot.id)">
                Reserve
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Active Reservation -->
    <div v-if="activeReservation" class="card p-4 mb-4 bg-light">
      <h5>Active Reservation</h5>
      <p><strong>Spot ID:</strong> {{ activeReservation.spot_id }}</p>
      <p><strong>Lot ID:</strong> {{ activeReservation.lot_id }}</p>
      <p><strong>Start Time:</strong> {{ activeReservation.parking_time }}</p>
      <button
        v-if="activeReservation && activeReservation.reservation_id"
        class="btn btn-danger"
        @click="releaseSpot(activeReservation.reservation_id)"
      >
        Release Spot
      </button>
    </div>

    <!-- Reservation History -->
    <div class="card p-4 mb-4">
      <h5 class="mb-3">Reservation History</h5>
      <div class="text-end mb-3">
        <button class="btn btn-outline-primary me-2" @click="exportCSV">
          Export History as CSV
        </button>
        <button class="btn btn-outline-secondary" @click="fetchExports">
          Show My CSV Files
        </button>
      </div>

      <table class="table table-bordered">
        <thead>
          <tr>
            <th>Spot ID</th>
            <th>Lot ID</th>
            <th>Start</th>
            <th>End</th>
            <th>Cost</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in history" :key="r.reservation_id">
            <td>{{ r.spot_id }}</td>
            <td>{{ r.lot_id }}</td>
            <td>{{ r.parking_time }}</td>
            <td>{{ r.leaving_time || '-' }}</td>
            <td>{{ r.cost ? '₹ ' + r.cost : '-' }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- CSV Downloads -->
    <div v-if="exportFiles.length" class="card p-4 mb-4">
      <h5 class="mb-3">Your CSV Exports</h5>
      <ul class="list-group">
        <li
          v-for="file in exportFiles"
          :key="file"
          class="list-group-item d-flex justify-content-between align-items-center"
        >
          {{ file }}
          <button class="btn btn-sm btn-primary" @click="downloadCSV(file)">
            Download
          </button>
        </li>
      </ul>
    </div>

    <!-- Chart -->
    <ParkingChart
      :chartData="chartData"
      :chartLabels="chartLabels"
      title="Your Parking Usage by Lot"
    />
  </div>
</template>

<script>
import ParkingChart from '../components/ParkingChart.vue';

export default {
  components: { ParkingChart },
  data() {
    return {
      token: localStorage.getItem('token'),
      lots: [],
      history: [],
      activeReservation: null,
      chartLabels: [],
      chartData: [],
      exportFiles: []
    };
  },
  methods: {
    async fetchLots() {
      try {
        const res = await fetch('http://127.0.0.1:5000/api/user/lots', {
          headers: { Authorization: `Bearer ${this.token}` }
        });
        if (!res.ok) throw new Error('Failed to fetch lots');
        this.lots = await res.json();
      } catch (err) {
        alert('❌ ' + err.message);
      }
    },
    async fetchHistory() {
      try {
        const res = await fetch('http://127.0.0.1:5000/api/user/history', {
          headers: { Authorization: `Bearer ${this.token}` }
        });
        if (!res.ok) throw new Error('Failed to fetch history');
        const data = await res.json();
        this.history = data;
        this.activeReservation = data.find(r => r.leaving_time === null) || null;
      } catch (err) {
        alert('❌ ' + err.message);
      }
    },
    async fetchChart() {
      try {
        const res = await fetch('http://127.0.0.1:5000/api/user/chart', {
          headers: { Authorization: `Bearer ${this.token}` }
        });
        const data = await res.json();
        this.chartLabels = data.labels;
        this.chartData = data.data;
      } catch (err) {
        console.error("❌ Chart fetch error:", err.message);
      }
    },
    async reserveSpot(lotId) {
      try {
        const res = await fetch('http://127.0.0.1:5000/api/user/reserve', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${this.token}`
          },
          body: JSON.stringify({ lot_id: lotId })
        });
        const data = await res.json();
        if (res.ok) {
          alert("✅ Spot Reserved: Spot ID " + data.spot_id);
          await this.fetchLots();
          await this.fetchHistory();
          await this.fetchChart();
        } else {
          alert(data.error || "Reservation failed");
        }
      } catch (err) {
        alert('❌ ' + err.message);
      }
    },
    async releaseSpot(reservationId) {
      try {
        const res = await fetch(`http://127.0.0.1:5000/api/user/release/${reservationId}`, {
          method: 'POST',
          headers: { Authorization: `Bearer ${this.token}` }
        });
        const data = await res.json();
        if (res.ok) {
          alert(`✅ Released. ₹${data.cost} for ${data.duration_hours} hours`);
          await this.fetchLots();
          await this.fetchHistory();
          await this.fetchChart();
        } else {
          alert(data.error || "Release failed");
        }
      } catch (err) {
        alert('❌ ' + err.message);
      }
    },
    async exportCSV() {
      try {
        const res = await fetch("http://127.0.0.1:5000/api/user/export", {
          method: 'POST',
          headers: { Authorization: `Bearer ${this.token}` }
        });
        const data = await res.json();
        if (res.ok) {
          alert("✅ Export started! Check your downloads in a moment.");
        } else {
          alert(data.error || "Failed to export.");
        }
      } catch (err) {
        alert('❌ ' + err.message);
      }
    },
    async fetchExports() {
      try {
        const res = await fetch("http://127.0.0.1:5000/api/user/downloads", {
          headers: { Authorization: `Bearer ${this.token}` }
        });
        if (!res.ok) throw new Error('Failed to fetch export files');
        this.exportFiles = await res.json();
      } catch (err) {
        alert('❌ ' + err.message);
      }
    },
    async downloadCSV(filename) {
      try {
        const res = await fetch(`http://127.0.0.1:5000/api/user/downloads/${filename}`, {
          headers: { Authorization: `Bearer ${this.token}` }
        });

        if (!res.ok) {
          const errData = await res.json();
          throw new Error(errData.error || "Download failed");
        }

        const blob = await res.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        a.remove();
        window.URL.revokeObjectURL(url);
      } catch (err) {
        alert("❌ " + err.message);
      }
    }
  },
  mounted() {
    this.fetchLots();
    this.fetchHistory();
    this.fetchChart();
  }
};
</script>
