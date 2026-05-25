import Link from "next/link";
import DisclaimerBanner from "@/components/DisclaimerBanner";

export const metadata = {
  title: "About MedMind — Safety, Sources & Legal",
  description: "Learn what MedMind is, how it works, and its safety limitations.",
};

export default function AboutPage() {
  return (
    <div className="flex flex-col min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-4 py-3 sticky top-0 z-10 shadow-sm">
        <div className="max-w-3xl mx-auto flex items-center gap-3">
          <Link href="/" className="text-gray-400 hover:text-gray-600">← Back</Link>
          <span className="text-lg font-bold text-blue-600">🧠 About MedMind</span>
        </div>
      </header>

      <main className="flex-1 max-w-3xl mx-auto w-full px-4 py-10 flex flex-col gap-6">

        {/* What is MedMind */}
        <div className="card">
          <h1 className="text-2xl font-bold text-gray-900 mb-3">What is MedMind?</h1>
          <p className="text-sm text-gray-600 leading-relaxed">
            MedMind is an AI-powered health literacy tool designed to help Indian families
            understand medical lab reports and health information in plain language — in
            English or हिंदी. It uses a Retrieval-Augmented Generation (RAG) pipeline
            grounded in trusted medical sources so answers are educational and evidence-based.
          </p>
        </div>

        {/* Safety & Legal */}
        <div className="card border-red-100 bg-red-50">
          <h2 className="text-lg font-bold text-red-800 mb-3">⚠️ Safety & Legal Notice</h2>
          <ul className="text-sm text-red-700 space-y-2 list-disc list-inside leading-relaxed">
            <li>MedMind is <strong>NOT a diagnostic tool</strong> and cannot diagnose any condition.</li>
            <li>MedMind <strong>cannot prescribe</strong> medications or treatment plans.</li>
            <li>All responses are for <strong>educational purposes only</strong>.</li>
            <li>Always consult a <strong>qualified, licensed doctor</strong> for medical decisions.</li>
            <li>In an emergency, <strong>call 112</strong> immediately — do not use this app.</li>
          </ul>
        </div>

        {/* How it works */}
        <div className="card">
          <h2 className="text-lg font-bold text-gray-900 mb-3">How MedMind Works</h2>
          <ol className="text-sm text-gray-600 space-y-3 list-decimal list-inside leading-relaxed">
            <li>Your query or report is checked for emergencies and safety violations first.</li>
            <li>Your question is converted to a vector embedding using a sentence-transformer model.</li>
            <li>Relevant chunks are retrieved from our ChromaDB knowledge base (MedlinePlus, NHS).</li>
            <li>A safety-constrained LLM (Llama 3.3 70B via Groq) generates a hedged, educational response.</li>
            <li>The output is filtered to remove diagnostic language before you see it.</li>
          </ol>
        </div>

        {/* Sources */}
        <div className="card">
          <h2 className="text-lg font-bold text-gray-900 mb-4">Trusted Sources</h2>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            {[
              {
                name: "MedlinePlus",
                org: "U.S. National Library of Medicine",
                url: "https://medlineplus.gov",
                icon: "🏥",
              },
              {
                name: "NHS",
                org: "National Health Service, UK",
                url: "https://www.nhs.uk",
                icon: "🏥",
              },
              {
                name: "WHO",
                org: "World Health Organization",
                url: "https://www.who.int",
                icon: "🌐",
              },
            ].map((s) => (
              <a
                key={s.name}
                href={s.url}
                target="_blank"
                rel="noopener noreferrer"
                className="flex flex-col items-center text-center p-4 rounded-xl border border-gray-100 hover:border-blue-200 hover:bg-blue-50 transition-all"
              >
                <span className="text-3xl mb-2">{s.icon}</span>
                <p className="font-semibold text-gray-800 text-sm">{s.name}</p>
                <p className="text-xs text-gray-500 mt-1">{s.org}</p>
              </a>
            ))}
          </div>
        </div>

        {/* Contact */}
        <div className="card text-center">
          <h2 className="text-lg font-bold text-gray-900 mb-2">Built for India 🇮🇳</h2>
          <p className="text-sm text-gray-500">
            MedMind is an open-source health literacy project. It is not affiliated with
            any hospital, clinic, or pharmaceutical company.
          </p>
        </div>
      </main>

      <DisclaimerBanner />
    </div>
  );
}
