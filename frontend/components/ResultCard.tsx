"use client";

import { useState } from "react";

interface Passage {
  original: string;
  translation: string;
  citation: string;
  language: "greek" | "latin";
}

interface SearchResult {
  passage: Passage;
  relevance_score: number;
  themes: string[];
}

interface ResultCardProps {
  result: SearchResult;
}

export default function ResultCard({ result }: ResultCardProps) {
  const [expanded, setExpanded] = useState(false);
  const { passage, relevance_score, themes } = result;

  const truncateText = (text: string, maxLength: number) => {
    if (text.length <= maxLength) return text;
    return text.slice(0, maxLength).trim() + "...";
  };

  const hasOriginal = Boolean(passage.original && passage.original.trim().length > 0);
  const displayOriginal = hasOriginal ? (expanded ? passage.original : truncateText(passage.original, 300)) : "";
  const displayTranslation = expanded ? passage.translation : truncateText(passage.translation, hasOriginal ? 300 : 500);
  const needsExpansion = (hasOriginal && passage.original.length > 300) || passage.translation.length > (hasOriginal ? 300 : 500);

  return (
    <article className="bg-white/70 border border-accent/20 rounded-lg overflow-hidden shadow-sm hover:shadow-md transition-shadow">
      {/* Citation Header */}
      <header className="bg-accent/10 px-6 py-3 border-b border-accent/20">
        <div className="flex items-center justify-between">
          <h3 className="citation text-lg font-semibold text-accent">
            {passage.citation}
          </h3>
          <div className="flex items-center gap-2">
            {hasOriginal && (
              <span className="text-xs bg-accent/20 text-accent px-2 py-0.5 rounded">
                Greek
              </span>
            )}
            <span className="text-xs text-ink/50">
              {Math.round(relevance_score * 100)}% match
            </span>
          </div>
        </div>
      </header>

      {/* Text Content */}
      {hasOriginal ? (
        <div className="grid md:grid-cols-2 divide-y md:divide-y-0 md:divide-x divide-accent/10">
          {/* Original Text */}
          <div className="p-6">
            <div className="flex items-center gap-2 mb-3">
              <span className="text-xs font-medium uppercase tracking-wider text-ink/50">
                {passage.language === "greek" ? "Greek" : "Latin"}
              </span>
            </div>
            <p className={passage.language === "greek" ? "greek-text" : "latin-text"}>
              {displayOriginal}
            </p>
          </div>

          {/* Translation */}
          <div className="p-6">
            <div className="flex items-center gap-2 mb-3">
              <span className="text-xs font-medium uppercase tracking-wider text-ink/50">
                English Translation
              </span>
            </div>
            <p className="leading-relaxed">
              {displayTranslation}
            </p>
          </div>
        </div>
      ) : (
        <div className="p-6">
          <p className="leading-relaxed">
            {displayTranslation}
          </p>
        </div>
      )}

      {/* Footer */}
      <footer className="px-6 py-3 bg-accent/5 border-t border-accent/10 flex items-center justify-between">
        <div className="flex flex-wrap gap-2">
          {themes.map((theme) => (
            <span
              key={theme}
              className="inline-block px-2 py-0.5 text-xs bg-accent/10 text-accent rounded-full"
            >
              {theme}
            </span>
          ))}
        </div>

        {needsExpansion && (
          <button
            onClick={() => setExpanded(!expanded)}
            className="text-sm text-accent hover:text-accent/80 transition-colors"
          >
            {expanded ? "Show less" : "Show more context"}
          </button>
        )}
      </footer>
    </article>
  );
}
