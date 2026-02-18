export default function LoadingState() {
  return (
    <div className="space-y-6">
      {[1, 2, 3].map((i) => (
        <div
          key={i}
          className="bg-white/70 border border-accent/20 rounded-lg overflow-hidden animate-pulse"
        >
          {/* Citation Header Skeleton */}
          <div className="bg-accent/10 px-6 py-3 border-b border-accent/20">
            <div className="h-6 w-48 bg-accent/20 rounded" />
          </div>

          {/* Text Content Skeleton */}
          <div className="grid md:grid-cols-2 divide-y md:divide-y-0 md:divide-x divide-accent/10">
            <div className="p-6 space-y-3">
              <div className="h-4 w-16 bg-ink/10 rounded" />
              <div className="space-y-2">
                <div className="h-4 w-full bg-ink/10 rounded" />
                <div className="h-4 w-5/6 bg-ink/10 rounded" />
                <div className="h-4 w-4/6 bg-ink/10 rounded" />
              </div>
            </div>
            <div className="p-6 space-y-3">
              <div className="h-4 w-24 bg-ink/10 rounded" />
              <div className="space-y-2">
                <div className="h-4 w-full bg-ink/10 rounded" />
                <div className="h-4 w-5/6 bg-ink/10 rounded" />
                <div className="h-4 w-3/6 bg-ink/10 rounded" />
              </div>
            </div>
          </div>

          {/* Footer Skeleton */}
          <div className="px-6 py-3 bg-accent/5 border-t border-accent/10 flex gap-2">
            <div className="h-5 w-16 bg-accent/10 rounded-full" />
            <div className="h-5 w-20 bg-accent/10 rounded-full" />
          </div>
        </div>
      ))}

      <div className="text-center text-ink/50 py-4">
        <p>Searching through ancient texts...</p>
      </div>
    </div>
  );
}
