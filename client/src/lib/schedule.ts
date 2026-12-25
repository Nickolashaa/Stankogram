import { EUserRole, ScheduleTerm } from "@/graphql/base-types"
import type { UserFieldsFragment } from "@/graphql/fragments/auth.generated"

export function canViewSchedule(user?: UserFieldsFragment) {
  return user?.role === EUserRole.Teacher || user?.universityGroup != null
}

export const lessonTypes: Record<string, string> = {
  LECTURE: "Лекция",
  SEMINAR: "Семинар",
  LABORATORY: "Лабораторная",
}

export function schedulePeriod(day: string) {
  return {
    year: Number(day.slice(0, 4)),
    term: Number(day.slice(5, 7)) >= 8 ? ScheduleTerm.Autumn : ScheduleTerm.Spring,
  }
}

export function shiftDay(day: string, count: number) {
  const date = new Date(day)
  date.setUTCDate(date.getUTCDate() + count)
  return date.toISOString().slice(0, 10)
}

export function startOfWeek(day: string) {
  return shiftDay(day, -((new Date(day).getUTCDay() + 6) % 7))
}

export function moscowNow() {
  const now = new Date()
  const timeZone = "Europe/Moscow"
  return {
    day: now.toLocaleDateString("sv-SE", { timeZone }),
    time: now.toLocaleTimeString("ru-RU", { timeZone, hour: "2-digit", minute: "2-digit" }),
  }
}
