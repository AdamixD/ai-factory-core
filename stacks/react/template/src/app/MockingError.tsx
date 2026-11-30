// Shown instead of the app when the mock API (MSW) fails to start.
export function MockingError({ message }: { message: string }) {
  return (
    <main className="flex min-h-screen items-start justify-center bg-background p-6 text-foreground">
      <div role="alert" className="max-w-xl rounded-lg border border-destructive p-4">
        <h1 className="text-destructive">The mock API did not start</h1>
        <p>{message}</p>
        <p className="text-muted-foreground">
          Reload the page. To run against a real API instead, start the app with VITE_API_MOCKING=disabled.
        </p>
      </div>
    </main>
  );
}
