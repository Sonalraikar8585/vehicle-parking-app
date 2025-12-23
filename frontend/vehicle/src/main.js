import { createApp } from 'vue';
import App from './App.vue';
import router from './router';

import 'bootstrap/dist/css/bootstrap.min.css'; // ✅ Required for Bootstrap styles
import 'bootstrap/dist/js/bootstrap.bundle.min.js'; // ✅ Bootstrap JS for modals, dropdowns, etc.

import * as bootstrap from 'bootstrap'; // 👇 This lets you access `bootstrap.Modal.getInstance(...)` etc.
window.bootstrap = bootstrap;

createApp(App).use(router).mount('#app');
