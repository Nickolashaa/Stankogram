import { inject, provide, shallowReactive, watchEffect, type InjectionKey } from "vue"

const panelActivity: InjectionKey<Set<symbol>> = Symbol("panelActivity")

export function providePanelActivity() {
  const active = shallowReactive(new Set<symbol>())
  provide(panelActivity, active)
  return active
}

// Teleported menus and dialogs can hold their parent panel open without DOM focus.
export function usePanelActivity(isActive: () => boolean) {
  const active = inject(panelActivity, null)
  if (!active) return
  const key = Symbol()
  watchEffect((onCleanup) => {
    if (!isActive()) return
    active.add(key)
    onCleanup(() => active.delete(key))
  })
}
