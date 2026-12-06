<template>
  <q-layout view="hHh lpr fff">
    <!-- Хедер -->
    <q-header reveal elevated class="bg-page-dark text-white" height-hint="98">
      <q-toolbar>
        <div class="row items-center no-wrap">
          <img :src="logo" alt="EduA logo" style="width: 40px; height: 40px; object-fit: contain" />
          <span class="q-ml-sm text-h6">Edu Analytics</span>
        </div>
      </q-toolbar>

      <!-- Савигация -->
      <q-tabs align="left">
        <q-route-tab to="/" label="Главная" />
        <q-route-tab to="/students" label="Студенты" />
        <q-route-tab to="/predictions" label="Прогнозирование" />
        <q-route-tab to="/datasets" label="Наборы данных" />
      </q-tabs>
    </q-header>

    <!-- Страница -->
    <q-page-container>
      <router-view />
    </q-page-container>
  </q-layout>
</template>

<script setup>
import logo from '@/assets/edu-analytics.png'
</script>
