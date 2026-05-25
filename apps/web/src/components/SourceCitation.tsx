interface Citation {
  source_name?: string;
  source?: string;
  source_url?: string;
  url?: string;
  relevance_score?: number;
  score?: number;
}

interface SourceCitationProps {
  citations: Citation[];
}

export default function SourceCitation({ citations }: SourceCitationProps) {
  if (!citations || citations.length === 0) return null;

  return (
    <div className="mt-4 p-4 bg-white rounded-xl shadow-sm border border-[var(--border)]">
      <div className="flex items-center gap-2 mb-3">
        <p className="text-xs font-semibold uppercase tracking-wide text-[var(--text-muted)]">
          Sources Used
        </p>
      </div>
      <div className="flex flex-wrap gap-2">
        {citations.map((c, i) => {
          const name = c.source_name ?? c.source ?? "Medical Source";
          const url  = c.source_url  ?? c.url   ?? "#";
          const score = c.relevance_score ?? c.score;

          return (
            <a
              key={i}
              href={url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium transition-colors"
              style={{ 
                background: "var(--teal-bg)",
                color: "var(--secondary)",
                border: "1px solid var(--secondary-light)"
              }}
            >
              <span className="truncate max-w-[200px]">{name}</span>
              {score !== undefined && (
                <span className="opacity-80">
                  {Math.round(score * 100)}%
                </span>
              )}
            </a>
          );
        })}
      </div>
    </div>
  );
}

