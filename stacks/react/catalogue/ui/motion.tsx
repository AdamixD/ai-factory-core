import * as React from "react"
import { domMax, LazyMotion, MotionConfig, useReducedMotion } from "motion/react"

// Motion of the catalogue (ADR-0032, ADR-0036): `motion` animates surfaces, rows and page
// changes only inside the catalogue, through the `m` components of `motion/react-m` with
// the full feature set loaded eagerly. `strict` makes the heavy `motion` component throw;
// reduced motion follows the user's setting (transforms and layout animations are skipped,
// opacity still changes). Unit tests (Vitest, mode "test") skip animations, so that leaving
// elements are removed at once. Written in ai-factory-core, not by the shadcn CLI.

const SKIP = import.meta.env.MODE === "test"

/** Loads the motion features once and applies the user's reduced-motion setting. */
function MotionProvider({ children }: { children: React.ReactNode }) {
  return (
    <LazyMotion features={domMax} strict>
      <MotionConfig reducedMotion="user" skipAnimations={SKIP}>
        {children}
      </MotionConfig>
    </LazyMotion>
  )
}

/**
 * Movement for `initial`, `animate` and `exit`: `move({ scale: 0.94, y: 8 })` gives the values,
 * or nothing when the user prefers reduced motion, so that not even the first frame is moved
 * or scaled and only opacity changes.
 */
function useMove() {
  const reduce = useReducedMotion()
  return React.useCallback(
    <T extends object>(values: T): Partial<T> => (reduce ? {} : values),
    [reduce]
  )
}

type OpenChangeDetails = { isCanceled: boolean }

/**
 * The open state of a Base UI popup root (dialog, alert dialog, sheet), controlled or not,
 * so that its content can stay mounted inside `AnimatePresence` while it animates out.
 */
function usePopupOpen<Details extends OpenChangeDetails>({
  open,
  defaultOpen = false,
  onOpenChange,
}: {
  open?: boolean | undefined
  defaultOpen?: boolean | undefined
  onOpenChange?: ((open: boolean, details: Details) => void) | undefined
}) {
  const [uncontrolled, setUncontrolled] = React.useState(defaultOpen)
  const change = React.useCallback(
    (next: boolean, details: Details) => {
      onOpenChange?.(next, details)
      if (!details.isCanceled) setUncontrolled(next)
    },
    [onOpenChange]
  )
  return [open ?? uncontrolled, change] as const
}

const PopupOpenContext = React.createContext(false)

function PopupOpenProvider({ open, children }: { open: boolean; children: React.ReactNode }) {
  return <PopupOpenContext.Provider value={open}>{children}</PopupOpenContext.Provider>
}

/** Whether the enclosing popup root is open. */
function usePopupIsOpen() {
  return React.useContext(PopupOpenContext)
}

export { MotionProvider, PopupOpenProvider, useMove, usePopupIsOpen, usePopupOpen }
