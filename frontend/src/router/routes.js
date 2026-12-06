const routes = [
  {
    path: '/',
    component: () => import('@/layouts/MainLayout.vue'),
    children: [
      {
        path: '',
        component: () => import('@/pages/DashboardPage.vue'),
      },
      {
        path: 'students',
        component: () => import('@/pages/StudentsPage.vue'),
      },

      {
        path: 'predictions',
        component: () => import('@/pages/PredictionsPage.vue'),
      },
      {
        path: 'datasets',
        component: () => import('@/pages/DatasetsPage.vue'),
      },
    ],
  },

  {
    path: '/:catchAll(.*)*',
    component: () => import('@/pages/ErrorNotFound.vue'),
  },
]

export default routes
