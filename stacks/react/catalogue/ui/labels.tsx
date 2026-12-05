import * as React from "react"

// Accessible names of catalogue components, in the product's language (ADR-0036). The app
// shell's AppProviders fills them from the dictionary of the chosen locale; without a provider
// the English names apply. Written in ai-factory-core, not by the shadcn CLI.

const english = {
  toggleSidebar: "Toggle sidebar",
  sidebar: "Navigation",
  switchToDark: "Switch to dark mode",
  switchToLight: "Switch to light mode",
  closeToast: "Close toast",
}

type UiLabels = Record<keyof typeof english, string>

const UiLabelsContext = React.createContext<UiLabels>(english)

function UiLabelsProvider({ labels, children }: { labels: UiLabels; children: React.ReactNode }) {
  return <UiLabelsContext.Provider value={labels}>{children}</UiLabelsContext.Provider>
}

function useUiLabels(): UiLabels {
  return React.useContext(UiLabelsContext)
}

export { UiLabelsProvider, useUiLabels }
export type { UiLabels }
