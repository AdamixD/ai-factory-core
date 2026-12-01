import { render } from "@testing-library/react";
import { App } from "@/app/App";

/** Renders the whole application (shell, router, providers) at `path`, with the mock API. */
export function renderApp(path: string) {
  return render(<App initialPath={path} />);
}
