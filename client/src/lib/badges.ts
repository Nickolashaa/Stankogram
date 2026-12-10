import { EUserRole } from "@/graphql/base-types"
import { roleLabels } from "@/lib/roles"

export type BadgeVariant = "role" | "developer" | "chat-admin" | "muted" | "blocked"

export type Badge = {
  label: string
  variant: BadgeVariant
}

type BadgeUser = {
  role: EUserRole
  isAdmin: boolean
  isBlocked?: boolean
}

type BadgeParticipant = {
  isAdmin: boolean
  isMuted: boolean
}

export function userBadges(user: BadgeUser): Badge[] {
  const badges: Badge[] = [{ label: roleLabels[user.role], variant: "role" }]

  if (user.isAdmin) {
    badges.push({ label: "Разработчик", variant: "developer" })
  }

  if (user.isBlocked === true) {
    badges.push({ label: "Заблокирован", variant: "blocked" })
  }

  return badges
}

export function participantBadges(
  user: BadgeUser,
  participant: BadgeParticipant,
  university = false,
): Badge[] {
  const badges = userBadges(user)

  if (participant.isAdmin) {
    badges.push({ label: university ? "Староста" : "Админ чата", variant: "chat-admin" })
  }

  if (participant.isMuted) {
    badges.push({ label: "Заглушен", variant: "muted" })
  }

  return badges
}
