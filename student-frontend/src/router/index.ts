import { createRouter, createWebHistory } from "vue-router";
import type { RouteRecordRaw } from "vue-router";

import UploadPage from "../pages/UploadPage.vue";
import ResultPage from "../pages/ResultPage.vue";
import UploadHistory from "../pages/UploadHistory.vue";
import FileViewer from "../pages/FileViewer.vue";
import FullDataset from "../pages/FullDataset.vue";
import Login from "../pages/Login.vue";
import Register from "../pages/Register.vue";

const routes: Array<RouteRecordRaw> = [
  {
    path: "/",
    name: "UploadPage",
    component: UploadPage,
    meta: { requiresAuth: true },
  },
  {
    path: "/result",
    name: "ResultPage",
    component: ResultPage,
  },
  {
    path: "/history",
    name: "UploadHistory",
    component: UploadHistory,
  },
  {
    path: "/view-file",
    name: "FileViewer",
    component: FileViewer,
  },
  {
    path: "/dashboard",
    name: "DashboardPage",
    component: () => import("../pages/DashboardPage.vue")
  },
  {
    path: "/login",
    name: "Login",
    component: Login,
  },
  {
    path: "/register",
    name: "Register",
    component: Register,
  },
  
  {
    path: "/:pathMatch(.*)*",
    redirect: "/", // catch-all 404 redirect
  },
  { path: "/full-dataset", name: "FullDataset", component: FullDataset },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach((to, from, next) => {
  const requiresAuth = to.matched.some((r) => r.meta && r.meta.requiresAuth)
  const access = localStorage.getItem('access_token')
  if (requiresAuth && !access) {
    next({ path: '/login', query: { redirect: to.fullPath } })
  } else {
    next()
  }
})

export default router;
