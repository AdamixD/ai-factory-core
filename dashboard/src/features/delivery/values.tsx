import { useCallback } from "react";
import { useFormat } from "@/components/blocks/i18n";
import type { Fact } from "@/domain/dashboard";
import { durationParts } from "@/domain/delivery";
import { useText } from "@/lib/text";

// How the delivery pages say a duration and a pull request's tokens in the chosen language.

/** A duration in seconds as its two largest parts ("2 d 4 h", "3 h 5 min"). */
export function useDuration(): (seconds: number) => string {
  const t = useText();
  return useCallback(
    (seconds: number) => {
      const { days, hours, minutes } = durationParts(seconds);
      return t.duration(days, hours, minutes);
    },
    [t],
  );
}

/** The tokens of a pull request's usage per measured tool ("2.4M", or "claude-code 2.4M · copilot unknown"); "no data" without usage. */
export function useTokens(): (fact: Fact) => string {
  const t = useText();
  const format = useFormat();
  return useCallback(
    (fact: Fact) => {
      const tools = fact.usage.tools.filter((tool) => tool.status === "measured");
      if (fact.usage.source === null || tools.length === 0) return t.delivery.noData;
      const value = (tokens: number | null) => (tokens === null ? t.delivery.unknown : format.number(tokens, { notation: "compact", maximumFractionDigits: 1 }));
      return tools.length === 1 ? value(tools[0]?.tokens ?? null) : tools.map((tool) => `${tool.tool} ${value(tool.tokens)}`).join(" · ");
    },
    [t, format],
  );
}
