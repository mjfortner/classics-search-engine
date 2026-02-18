"use client";

import { useState } from "react";
import SearchBar from "@/components/SearchBar";
import ResultCard from "@/components/ResultCard";
import LoadingState from "@/components/LoadingState";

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

interface SearchResponse {
  results: SearchResult[];
  query_interpretation?: {
    author?: string;
    work?: string;
    themes?: string[];
    characters?: string[];
  };
}

export default function Home() {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<SearchResult[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [hasSearched, setHasSearched] = useState(false);
  const [queryInterpretation, setQueryInterpretation] = useState<SearchResponse["query_interpretation"] | null>(null);

  const handleSearch = async (searchQuery: string) => {
    if (!searchQuery.trim()) return;

    setLoading(true);
    setError(null);
    setHasSearched(true);

    try {
      const response = await fetch("/api/search", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ query: searchQuery }),
      });

      if (!response.ok) {
        throw new Error("Search failed. Please try again.");
      }

      const data: SearchResponse = await response.json();
      setResults(data.results);
      setQueryInterpretation(data.query_interpretation || null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "An error occurred");
      setResults([]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen">
      {/* Header */}
      <header className="border-b border-accent/20 bg-parchment/80 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-5xl mx-auto px-4 py-4">
          <h1 className="text-2xl font-serif text-center tracking-wide">
            Classical Texts Search Engine
          </h1>
          <p className="text-center text-ink/60 text-sm mt-1">
            Search Greek and Roman texts in natural language
          </p>
        </div>
      </header>

      {/* Search Section */}
      <section className={`transition-all duration-500 ${hasSearched ? "py-8" : "py-32"}`}>
        <div className="max-w-3xl mx-auto px-4">
          <SearchBar
            value={query}
            onChange={setQuery}
            onSearch={handleSearch}
            disabled={loading}
          />

          {!hasSearched && (
            <div className="mt-8 text-center text-ink/50">
              <p className="mb-4">Try searching for:</p>
              <div className="flex flex-wrap justify-center gap-2">
                {[
                  "Achilles and Hector's duel",
                  "Stoic passages about adversity",
                  "Hercules in the Argonautica",
                  "Meditations on death",
                ].map((suggestion) => (
                  <button
                    key={suggestion}
                    onClick={() => {
                      setQuery(suggestion);
                      handleSearch(suggestion);
                    }}
                    className="px-3 py-1 text-sm border border-accent/30 rounded-full hover:bg-accent/10 transition-colors"
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>
      </section>

      {/* Query Interpretation */}
      {queryInterpretation && hasSearched && !loading && (
        <section className="max-w-5xl mx-auto px-4 mb-6">
          <div className="bg-accent/5 rounded-lg p-4 text-sm">
            <span className="text-ink/60">Searching for: </span>
            {queryInterpretation.author && (
              <span className="inline-block bg-accent/10 px-2 py-0.5 rounded mr-2">
                {queryInterpretation.author}
              </span>
            )}
            {queryInterpretation.work && (
              <span className="inline-block bg-accent/10 px-2 py-0.5 rounded mr-2">
                {queryInterpretation.work}
              </span>
            )}
            {queryInterpretation.themes?.map((theme) => (
              <span key={theme} className="inline-block bg-accent/10 px-2 py-0.5 rounded mr-2">
                {theme}
              </span>
            ))}
            {queryInterpretation.characters?.map((char) => (
              <span key={char} className="inline-block bg-accent/10 px-2 py-0.5 rounded mr-2">
                {char}
              </span>
            ))}
          </div>
        </section>
      )}

      {/* Results Section */}
      <section className="max-w-5xl mx-auto px-4 pb-16">
        {loading && <LoadingState />}

        {error && (
          <div className="text-center py-8">
            <p className="text-red-700">{error}</p>
          </div>
        )}

        {!loading && !error && hasSearched && results.length === 0 && (
          <div className="text-center py-8">
            <p className="text-ink/60">No passages found. Try a different search.</p>
          </div>
        )}

        {!loading && results.length > 0 && (
          <div className="space-y-6">
            <p className="text-sm text-ink/60">
              Found {results.length} passage{results.length !== 1 ? "s" : ""}
            </p>
            {results.map((result, index) => (
              <ResultCard key={index} result={result} />
            ))}
          </div>
        )}
      </section>

      {/* Footer */}
      <footer className="border-t border-accent/20 py-6 text-center text-sm text-ink/40">
        <p>Powered by OpenAI | Texts from Perseus Digital Library</p>
      </footer>
    </main>
  );
}
