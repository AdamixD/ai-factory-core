import { Line, LineChart, YAxis } from "recharts";
import { type ChartConfig, ChartContainer } from "@/components/ui/chart";
import { cn } from "cn";

// A sparkline (ai-factory-core spec 643, ADR-0036 aesthetic rules E8 and E10): one grey line through
// a series in order, a gap for each missing value, without axes, grid, tooltip, dots or motion. It is
// decoration: hidden from screen readers, so the caller always says the values in words beside it.

const config = { value: { label: "value", color: "var(--muted-foreground)" } } satisfies ChartConfig;

export interface SparklineProps {
  /** The values in order; `null` is a gap. */
  data: readonly (number | null)[];
  className?: string;
}

/** Draws nothing with fewer than two values: a single point is no trend. */
export function Sparkline({ data, className }: SparklineProps) {
  if (data.filter((value) => value !== null).length < 2) return null;
  const points = data.map((value, index) => ({ index, value }));
  return (
    <ChartContainer
      config={config}
      aria-hidden="true"
      data-slot="sparkline"
      className={cn("aspect-auto h-8 w-full", className)}
      initialDimension={{ width: 120, height: 32 }}
    >
      <LineChart data={points} margin={{ top: 2, right: 2, bottom: 2, left: 2 }} accessibilityLayer={false}>
        <YAxis hide domain={[0, "dataMax"]} />
        <Line
          dataKey="value"
          type="linear"
          stroke="var(--color-value)"
          strokeWidth={1.5}
          dot={false}
          activeDot={false}
          connectNulls={false}
          isAnimationActive={false}
        />
      </LineChart>
    </ChartContainer>
  );
}
