import { canViewSchedule } from "./lib/schedule"
import { createRouter, createWebHistory } from "vue-router"
import { useAuthStore } from "./stores/auth"
import { EChatType, EUserRole } from "./graphql/base-types"

const adminUsers = () => import("./views/admin-users.vue")

export const router = createRouter({
  routes: [
    {
      path: "/",
      component: () => import("./views/main.vue"),
      children: [
        { path: "", redirect: "/home" },
        { path: "home", component: () => import("./views/home.vue") },
        {
          path: "schedule",
          component: () => import("./views/schedule.vue"),
          meta: { requiresSchedule: true },
        },
        { path: "chats/:chatId?", component: () => import("./views/chats.vue") },
        {
          path: "admin",
          component: () => import("./views/admin.vue"),
          meta: { requiresAdmin: true },
          children: [
            { path: "", redirect: "/admin/users" },
            {
              path: "users",
              children: [
                { path: "", component: adminUsers },
                { path: "students", component: adminUsers, props: { role: EUserRole.Student } },
                { path: "teachers", component: adminUsers, props: { role: EUserRole.Teacher } },
              ],
            },
            { path: "students", redirect: "/admin/users/students" },
            {
              path: "schedule",
              component: () => import("./views/admin-schedule.vue"),
              children: [
                { path: "", component: () => import("./views/admin-schedule-groups.vue") },
                { path: "import", component: () => import("./views/admin-schedule-import.vue") },
                {
                  path: "teachers",
                  component: () => import("./views/admin-schedule-teachers.vue"),
                },
                {
                  path: "subjects",
                  component: () => import("./views/admin-schedule-subjects.vue"),
                },
              ],
            },
            { path: "stats", component: () => import("./views/admin-stats.vue") },
            { path: "chats/:chatId?", component: () => import("./views/admin-chats.vue") },
            {
              path: "groups/:chatId?",
              component: () => import("./views/admin-chats.vue"),
              props: { type: EChatType.University },
            },
          ],
        },
      ],
    },
    {
      path: "/auth",
      component: () => import("./views/auth.vue"),
    },
    {
      path: "/reset-password-confirm",
      component: () => import("./views/reset-password-confirm.vue"),
    },
  ],
  history: createWebHistory(),
})

export const PUBLIC_PATHS = ["/auth", "/reset-password-confirm"]

router.beforeEach(async (to) => {
  const authStore = useAuthStore()

  if (!authStore.accessToken && !PUBLIC_PATHS.includes(to.path)) {
    return "/auth"
  }

  if (authStore.accessToken && to.path === "/auth") {
    return "/"
  }

  await authStore.ensureUser()

  if (to.meta.requiresSchedule && !canViewSchedule(authStore.user)) {
    return "/home"
  }

  if (to.matched.some((record) => record.meta.requiresAdmin) && authStore.user?.isAdmin !== true) {
    return "/"
  }
})
