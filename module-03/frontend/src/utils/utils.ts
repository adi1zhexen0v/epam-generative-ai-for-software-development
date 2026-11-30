import type { Source } from "@/types/chat";

export function formatEpisode(season: number, episode: number) {
  return `Season ${season} Episode ${episode}`;
}

export function formatSourceLabel(source: Source) {
  if (source.season !== null && source.episode !== null) {
    return formatEpisode(source.season, source.episode);
  }
  return source.type.charAt(0).toUpperCase() + source.type.slice(1);
}

export function formatSeconds(seconds: number) {
  return `${seconds.toFixed(1)} s`;
}

export function linkCitations(text: string, sources: Source[]) {
  const numbers = sources.map((source) => source.number);
  return text.replace(/\[(\d+)\]/g, (match, number) =>
    numbers.includes(Number(number)) ? `[${number}](#cite-${number})` : match
  );
}
