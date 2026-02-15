"use client";

import React, { useState } from "react";
import { Star, Play, Bookmark, CheckCircle, Sparkles, Loader2, ArrowRight } from "lucide-react";
import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

interface Movie {
  id: number;
  title: string;
  rating: number;
  release_date: string;
  overview: string;
  poster_url: string;
  trailer_url: string;
  cast: { name: string; profile_path: string | null }[];
}

export default function Home() {
  const [query, setQuery] = useState("");
  const [movies, setMovies] = useState<Movie[]>([]);
  const [summary, setSummary] = useState("");
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [error, setError] = useState("");

  const handleSearch = async (isMore = false) => {
    if (!query.trim()) return;

    setLoading(true);
    setError("");
    const newPage = isMore ? page + 1 : 1;

    try {
      const response = await fetch("http://localhost:8000/api/search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, page: newPage }),
      });

      const data = await response.json();

      if (data.movies.length === 0) {
        if (isMore) {
          setError("No more movies found matching your request.");
        } else {
          setError(data.summary || "No matches found. Try broadening your query!");
          setMovies([]);
        }
      } else {
        if (isMore) {
          setMovies([...movies, ...data.movies]);
        } else {
          setMovies(data.movies);
          setSummary(data.summary);
        }
        setPage(newPage);
      }
    } catch (err) {
      setError("Failed to connect to backend. Make sure it's running on port 8000.");
    } finally {
      setLoading(false);
    }
  };

  const handleAction = async (movieId: number, action: string) => {
    try {
      await fetch("http://localhost:8000/api/action", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ movie_id: movieId, action }),
      });
    } catch (err) {
      console.error(err);
    }
  };

  return (
    <main className="min-h-screen px-4 py-12 md:px-8 max-w-6xl mx-auto pb-32">
      <div className="bg-aurora" />

      {/* Search Header */}
      <section className="text-center mb-16 animate-in">
        <h1 className="text-5xl md:text-7xl font-bold mb-6 tracking-tight bg-gradient-to-r from-white via-white to-gray-500 bg-clip-text text-transparent">
          Smart Movie Decider
        </h1>
        <p className="text-gray-400 text-lg md:text-xl mb-10 max-w-2xl mx-auto font-light leading-relaxed">
          Describe the situation, who's watching, and your vibe.
          The AI will find exactly the right movies for your night.
        </p>

        <div className="relative max-w-2xl mx-auto group">
          <textarea
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="e.g., family movie night with a 14yo sister, prior to 1980s, fun and high rated..."
            className="w-full h-40 glass rounded-3xl p-8 text-white placeholder-gray-500 outline-none focus:ring-2 focus:ring-purple-500/30 transition-all resize-none shadow-3xl text-lg"
          />
          <button
            onClick={() => handleSearch(false)}
            disabled={loading || !query.trim()}
            className="absolute bottom-6 right-6 btn-premium px-8 py-3 rounded-2xl flex items-center gap-2 font-semibold disabled:opacity-30 disabled:cursor-not-allowed group-hover:scale-105 transition-transform"
          >
            {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <><Sparkles className="w-5 h-5 text-purple-200" /> Find Movies</>}
          </button>
        </div>
      </section>

      {/* Results Section */}
      {error && !movies.length && (
        <div className="glass p-12 rounded-3xl text-center animate-in max-w-lg mx-auto border-dashed border-2 border-gray-800">
          <p className="text-gray-400 mb-2 font-mono text-sm uppercase tracking-widest">Notification</p>
          <p className="text-xl text-gray-200">{error}</p>
        </div>
      )}

      {movies.length > 0 && (
        <section className="space-y-16">
          {/* AI Reasoning Summary */}
          {summary && (
            <div className="glass p-8 md:p-10 rounded-[2.5rem] animate-in flex gap-6 items-start shadow-inner border-t border-white/5">
              <div className="p-3 rounded-2xl bg-purple-500/10 border border-purple-500/20">
                <Sparkles className="w-7 h-7 text-purple-400" />
              </div>
              <div>
                <h3 className="font-bold text-gray-400 mb-2 uppercase tracking-[0.2em] text-xs">Curator's Note</h3>
                <p className="text-gray-100 text-xl font-medium leading-relaxed italic">"{summary}"</p>
              </div>
            </div>
          )}

          {/* Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-10">
            {movies.map((movie, idx) => (
              <div
                key={`${movie.id}-${idx}`}
                className="glass-card rounded-[2rem] overflow-hidden flex flex-col animate-in shadow-2xl"
                style={{ animationDelay: `${idx * 0.15}s` }}
              >
                <div className="relative aspect-[2/3] overflow-hidden group">
                  <img
                    src={movie.poster_url || "https://images.unsplash.com/photo-1485846234645-a62644f84728?q=80&w=2059&auto=format&fit=crop"}
                    alt={movie.title}
                    className="w-full h-full object-cover transition-transform duration-700 group-hover:scale-110"
                  />

                  {/* Overlay */}
                  <div className="absolute inset-0 bg-black/80 opacity-0 group-hover:opacity-100 transition-all duration-300 flex flex-col items-center justify-center p-8 text-center space-y-6">
                    {movie.trailer_url && (
                      <a
                        href={movie.trailer_url}
                        target="_blank"
                        rel="noreferrer"
                        className="w-16 h-16 bg-white rounded-full flex items-center justify-center hover:scale-110 transition-transform shadow-xl shadow-white/20"
                      >
                        <Play className="w-8 h-8 fill-black text-black ml-1" />
                      </a>
                    )}
                    <p className="text-gray-300 text-sm leading-relaxed line-clamp-6">
                      {movie.overview}
                    </p>
                  </div>

                  <div className="absolute top-5 right-5 glass px-3 py-1.5 rounded-xl flex items-center gap-1.5 text-sm font-black border-white/20">
                    <Star className="w-4 h-4 text-yellow-500 fill-yellow-500" />
                    {movie.rating.toFixed(1)}
                  </div>
                </div>

                <div className="p-8 flex flex-col flex-grow">
                  <div className="flex justify-between items-start mb-6">
                    <div>
                      <h3 className="text-2xl font-bold leading-tight mb-1">{movie.title}</h3>
                      <p className="text-gray-500 font-medium tracking-wide">{movie.release_date}</p>
                    </div>
                  </div>

                  {/* Cast Row */}
                  <div className="flex -space-x-3 mb-10 mt-auto">
                    {movie.cast.map((person, i) => (
                      <div
                        key={i}
                        className="w-12 h-12 rounded-full border-4 border-[#050507] overflow-hidden bg-gray-900 group/cast relative"
                        title={person.name}
                      >
                        {person.profile_path ? (
                          <img
                            src={`https://image.tmdb.org/t/p/w200${person.profile_path}`}
                            alt={person.name}
                            className="w-full h-full object-cover"
                          />
                        ) : (
                          <div className="w-full h-full flex items-center justify-center text-[10px] text-gray-500 font-bold">{person.name[0]}</div>
                        )}
                      </div>
                    ))}
                  </div>

                  {/* Actions */}
                  <div className="flex gap-3">
                    <button
                      onClick={() => handleAction(movie.id, "favorite")}
                      className="flex-1 glass py-3 rounded-2xl flex items-center justify-center gap-2 hover:bg-white/10 transition-all hover:border-white/20 font-semibold"
                    >
                      <Bookmark className="w-4 h-4" /> Save
                    </button>
                    <button
                      onClick={() => handleAction(movie.id, "watched")}
                      className="flex-1 glass py-3 rounded-2xl flex items-center justify-center gap-2 hover:bg-white/10 transition-all hover:border-white/20 font-semibold"
                    >
                      <CheckCircle className="w-4 h-4" /> Seen
                    </button>
                  </div>
                </div>
              </div>
            ))}
          </div>

          <div className="flex justify-center pt-10">
            <button
              onClick={() => handleSearch(true)}
              disabled={loading}
              className="glass px-12 py-5 rounded-[2rem] flex items-center gap-3 text-xl hover:border-purple-500/50 hover:bg-white/5 transition-all font-bold group"
            >
              {loading ? <Loader2 className="w-6 h-6 animate-spin" /> :
                <>
                  Suggest More
                  <ArrowRight className="w-6 h-6 group-hover:translate-x-2 transition-transform" />
                </>
              }
            </button>
          </div>
        </section>
      )}
    </main>
  );
}
