import { createRouter, createWebHistory } from 'vue-router';

import Login from '../views/Login.vue';
import Register from '../views/Register.vue';
import AdminDashboard from '../views/AdminDashboard.vue';
import UserDashboard from '../views/UserDashboard.vue';
import AddParkingLot from '../views/AddParkingLot.vue';
import ViewParkingLots from '../views/ViewParkingLots.vue';
import BookParking from '../views/BookParking.vue';
import ReleaseParking from '../views/ReleaseParking.vue';
import ViewParking from '../views/ViewParking.vue';

const routes = [
  { path: '/', redirect: '/login' },
  { path: '/login', component: Login },
  { path: '/register', component: Register },
  { path: '/admin-dashboard', component: AdminDashboard, meta: { requiresAuth: true } },
  { path: '/user-dashboard', component: UserDashboard, meta: { requiresAuth: true } },
  { path: '/add-parking-lot', component: AddParkingLot, meta: { requiresAuth: true } },
  { path: '/view-parking-lots', component: ViewParkingLots, meta: { requiresAuth: true } },
  { path: '/book-parking', component: BookParking, meta: { requiresAuth: true } },
  { path: '/release-parking', component: ReleaseParking, meta: { requiresAuth: true } },
  { path: '/view-parking', component: ViewParking, meta: { requiresAuth: true } }
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token');
  if (to.meta.requiresAuth && !token) {
    next('/login');
  } else {
    next();
  }
});

export default router;
