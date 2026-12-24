import { EUserRole } from "@/graphql/base-types"
import type { UserFieldsFragment } from "@/graphql/fragments/auth.generated"

export function canViewSchedule(user?: UserFieldsFragment) {
  return user?.role === EUserRole.Teacher || user?.universityGroup != null
}

export const lessonTypes: Record<string, string> = {
  LECTURE: "Лекция",
  SEMINAR: "Семинар",
  LABORATORY: "Лабораторная",
}

export function moscowNow() {
  const now = new Date()
  const timeZone = "Europe/Moscow"
  return {
    day: now.toLocaleDateString("sv-SE", { timeZone }),
    time: now.toLocaleTimeString("ru-RU", { timeZone, hour: "2-digit", minute: "2-digit" }),
  }
}
