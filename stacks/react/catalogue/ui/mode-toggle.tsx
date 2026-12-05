import { MoonIcon, SunIcon } from "lucide-react"

import { Button } from "@/components/ui/button"
import { useUiLabels } from "@/components/ui/labels"
import { useTheme } from "@/components/ui/theme-provider"

// Switches between light and dark mode for the session (needs ThemeProvider).
function ModeToggle() {
  const { resolvedTheme, setTheme } = useTheme()
  const labels = useUiLabels()
  const next = resolvedTheme === "dark" ? "light" : "dark"
  return (
    <Button
      variant="ghost"
      size="icon"
      aria-label={next === "dark" ? labels.switchToDark : labels.switchToLight}
      onClick={() => setTheme(next)}
    >
      {resolvedTheme === "dark" ? <SunIcon /> : <MoonIcon />}
    </Button>
  )
}

export { ModeToggle }
