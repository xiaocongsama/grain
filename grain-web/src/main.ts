import { createApp } from 'vue'
import './style.css'
import App from './App.vue'
import DataV from '@kjgl77/datav-vue3';

createApp(App).use(DataV, { classNamePrefix: 'dv-' }).mount('#app');