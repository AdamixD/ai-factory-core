import * as React from "react"

// Colour mode of the organisation theme (ai-factory-core ADR-0032): the class
// `dark` on <html> switches the token values; the default follows the system;
// an explicit choice is kept for the browser session.

type Theme = "light" | "dark" | "system"
type ResolvedTheme = "light" | "dark"

type ThemeContextValue = {
  theme: Theme
  resolvedTheme: ResolvedTheme
  setTheme: (theme: Theme) => void
  // false when session storage refused the choice: it then lasts until a reload
  persisted: boolean
}

const STORAGE_KEY = "ai-factory-theme"
const DARK_QUERY = "(prefers-color-scheme: dark)"

const ThemeContext = React.createContext<ThemeContextValue | undefined>(undefined)

function storedTheme(): Theme {
  try {
    const value = window.sessionStorage.getItem(STORAGE_KEY)
    return value === "light" || value === "dark" ? value : "system"
  } catch {
    return "system"
  }
}

function systemTheme(): ResolvedTheme {
  // matchMedia is missing in some test environments: they get the light mode
  return window.matchMedia?.(DARK_QUERY).matches ? "dark" : "light"
}

function ThemeProvider({ children }: { children: React.ReactNode }) {
  const [theme, setThemeState] = React.useState<Theme>(storedTheme)
  const [system, setSystem] = React.useState<ResolvedTheme>(systemTheme)
  const [persisted, setPersisted] = React.useState(true)
  const resolvedTheme = theme === "system" ? system : theme

  React.useEffect(() => {
    if (!window.matchMedia) return
    const query = window.matchMedia(DARK_QUERY)
    const update = () => setSystem(query.matches ? "dark" : "light")
    query.addEventListener("change", update)
    return () => query.removeEventListener("change", update)
  }, [])

  React.useLayoutEffect(() => {
    const root = document.documentElement
    root.classList.toggle("dark", resolvedTheme === "dark")
    root.style.colorScheme = resolvedTheme
  }, [resolvedTheme])

  const setTheme = React.useCallback((next: Theme) => {
    try {
      if (next === "system") window.sessionStorage.removeItem(STORAGE_KEY)
      else window.sessionStorage.setItem(STORAGE_KEY, next)
      setPersisted(true)
    } catch {
      setPersisted(false)
    }
    setThemeState(next)
  }, [])

  const value = React.useMemo(
    () => ({ theme, resolvedTheme, setTheme, persisted }),
    [theme, resolvedTheme, setTheme, persisted]
  )
  return <ThemeContext.Provider value={value}>{children}</ThemeContext.Provider>
}

function useTheme(): ThemeContextValue {
  const context = React.useContext(ThemeContext)
  if (!context) throw new Error("useTheme must be used inside ThemeProvider")
  return context
}

export { ThemeProvider, useTheme }
export type { Theme, ResolvedTheme }
