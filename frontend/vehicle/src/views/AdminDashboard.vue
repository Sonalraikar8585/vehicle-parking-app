<template>
  <div class="container my-4">
    <h2 class="text-center mb-4">Admin Dashboard</h2>

    <!-- Create Lot Form -->
    <div class="card p-4 mb-4">
      <h5 class="mb-3">Create New Parking Lot</h5>
      <form @submit.prevent="createLot">
        <div class="row">
          <div class="col-md-4 mb-3">
            <label>Lot Name</label>
            <input v-model="form.name" type="text" class="form-control" required />
          </div>
          <div class="col-md-4 mb-3">
            <label>Address</label>
            <input v-model="form.address" type="text" class="form-control" required />
          </div>
          <div class="col-md-2 mb-3">
            <label>Pincode</label>
            <input v-model="form.pincode" type="text" class="form-control" required />
          </div>
          <div class="col-md-1 mb-3">
            <label>Price</label>
            <input v-model.number="form.price" type="number" class="form-control" required />
          </div>
          <div class="col-md-1 mb-3">
            <label>Spots</label>
            <input v-model.number="form.spots" type="number" class="form-control" required />
          </div>
        </div>
        <button class="btn btn-primary">Create Lot</button>
      </form>
    </div>

    <!-- Parking Lots Table -->
    <div class="card p-3">
      <h5>Existing Parking Lots</h5>
      <table class="table table-bordered mt-2">
        <thead class="table-light">
          <tr>
            <th>ID</th>
            <th>Name</th>
            <th>Pincode</th>
            <th>Price</th>
            <th>Spots</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="lot in lots" :key="lot.id">
            <td>{{ lot.id }}</td>
            <td>{{ lot.name }}</td>
            <td>{{ lot.pincode }}</td>
            <td>{{ lot.price }}</td>
            <td>{{ lot.number_of_spots }}</td>
            <td>
              <button class="btn btn-sm btn-info me-1" @click="viewSpots(lot.id)">View Spots</button>
              <button class="btn btn-sm btn-warning me-1" @click="openEditModal(lot)">Edit</button>
              <button class="btn btn-sm btn-danger" @click="deleteLot(lot.id)">Delete</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Spot Status -->
    <div v-if="spots.length" class="card p-3 mt-4">
      <h5>Parking Spots (Lot ID: {{ selectedLotId }})</h5>
      <div class="row">
        <div v-for="spot in spots" :key="spot.id" class="col-2 mb-2 text-center">
          <span class="badge rounded-pill" :class="spot.status === 'A' ? 'bg-success' : 'bg-danger'">
            Spot {{ spot.id }} - {{ spot.status === 'A' ? 'Available' : 'Occupied' }}
          </span>
        </div>
      </div>
    </div>

    <!-- Registered Users -->
    <div class="card p-3 mt-4">
      <h5>Registered Users</h5>
      <table class="table table-bordered mt-2">
        <thead class="table-light">
          <tr>
            <th>ID</th>
            <th>Username / Email</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="user in users" :key="user.id">
            <td>{{ user.id }}</td>
            <td>{{ user.username }} / {{ user.email }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Chart -->
    <ParkingChart :chartData="chartData" :chartLabels="chartLabels" title="Occupied Spots per Lot" />

    <!-- Edit Lot Modal -->
    <div class="modal fade" id="editModal" tabindex="-1" aria-labelledby="editModalLabel" aria-hidden="true">
      <div class="modal-dialog">
        <div class="modal-content">
          <form @submit.prevent="updateLot">
            <div class="modal-header">
              <h5 class="modal-title" id="editModalLabel">Edit Parking Lot</h5>
              <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
              <div class="mb-2">
                <label>Name</label>
                <input v-model="editForm.name" class="form-control" required />
              </div>
              <div class="mb-2">
                <label>Address</label>
                <input v-model="editForm.address" class="form-control" required />
              </div>
              <div class="mb-2">
                <label>Pincode</label>
                <input v-model="editForm.pincode" class="form-control" required />
              </div>
              <div class="mb-2">
                <label>Price</label>
                <input v-model.number="editForm.price" type="number" class="form-control" required />
              </div>
              <div class="mb-2">
                <label>Spots</label>
                <input v-model.number="editForm.number_of_spots" type="number" class="form-control" required />
              </div>
            </div>
            <div class="modal-footer">
              <button type="submit" class="btn btn-success">Update</button>
              <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import ParkingChart from '../components/ParkingChart.vue'

export default {
  components: { ParkingChart },
  data() {
    return {
      token: localStorage.getItem('token'),
      lots: [],
      form: { name: '', address: '', pincode: '', price: '', spots: '' },
      editForm: { id: null, name: '', address: '', pincode: '', price: '', number_of_spots: '' },
      spots: [],
      selectedLotId: null,
      chartLabels: [],
      chartData: [],
      users: []
    }
  },
  methods: {
    async fetchLots() {
      try {
        const res = await fetch("http://127.0.0.1:5000/api/admin/lots", {
          headers: { Authorization: `Bearer ${this.token}` }
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Failed to fetch lots");
        this.lots = data;
      } catch (err) {
        alert("❌ Error loading lots: " + err.message);
      }
    },
    async fetchChart() {
      try {
        const res = await fetch("http://127.0.0.1:5000/api/admin/chart", {
          headers: { Authorization: `Bearer ${this.token}` }
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Failed to fetch chart");
        this.chartLabels = data.labels;
        this.chartData = data.data;
      } catch (err) {
        alert("❌ Error loading chart: " + err.message);
      }
    },
    async fetchUsers() {
      try {
        const res = await fetch("http://127.0.0.1:5000/api/admin/users", {
          headers: { Authorization: `Bearer ${this.token}` }
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Failed to fetch users");
        this.users = data;
      } catch (err) {
        alert("❌ Error loading users: " + err.message);
      }
    },
    async createLot() {
      try {
        const payload = {
          name: this.form.name.trim(),
          address: this.form.address.trim(),
          pincode: this.form.pincode.trim(),
          price: parseFloat(this.form.price),
          number_of_spots: parseInt(this.form.spots)
        };
        const res = await fetch("http://127.0.0.1:5000/api/admin/create_lot", {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${this.token}`
          },
          body: JSON.stringify(payload)
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Failed to create lot");
        alert("✅ Lot created");
        this.form = { name: '', address: '', pincode: '', price: '', spots: '' };
        this.fetchLots();
        this.fetchChart();
      } catch (err) {
        alert("❌ " + err.message);
      }
    },
    openEditModal(lot) {
      this.editForm = { ...lot };
      const modal = new bootstrap.Modal(document.getElementById("editModal"));
      modal.show();
    },
    async updateLot() {
      try {
        const res = await fetch(`http://127.0.0.1:5000/api/admin/update_lot/${this.editForm.id}`, {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${this.token}`
          },
          body: JSON.stringify({
            name: this.editForm.name.trim(),
            address: this.editForm.address.trim(),
            pincode: this.editForm.pincode.trim(),
            price: parseFloat(this.editForm.price),
            number_of_spots: parseInt(this.editForm.number_of_spots)
          })
        });

        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Failed to update lot");

        alert("✅ Lot updated");
        this.fetchLots();
        this.fetchChart();
        bootstrap.Modal.getInstance(document.getElementById("editModal")).hide();
      } catch (err) {
        alert("❌ " + err.message);
      }
    },
    async viewSpots(lotId) {
      try {
        this.selectedLotId = lotId;
        const res = await fetch(`http://127.0.0.1:5000/api/admin/lots/${lotId}/spots`, {
          headers: { Authorization: `Bearer ${this.token}` }
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Failed to load spots");
        this.spots = data;
      } catch (err) {
        alert("❌ Failed to load spot data: " + err.message);
      }
    },
    async deleteLot(lotId) {
      try {
        if (!confirm("Delete this parking lot?")) return;
        const res = await fetch(`http://127.0.0.1:5000/api/admin/delete_lot/${lotId}`, {
          method: 'DELETE',
          headers: { Authorization: `Bearer ${this.token}` }
        });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Failed to delete lot");
        alert("🗑️ Lot deleted");
        this.fetchLots();
        this.fetchChart();
        this.spots = [];
      } catch (err) {
        alert("❌ " + err.message);
      }
    }
  },
  mounted() {
    this.fetchLots();
    this.fetchChart();
    this.fetchUsers();
  }
}
</script>
