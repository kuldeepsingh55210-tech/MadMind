"use client";

import { SignInButton, SignUpButton, UserButton, useAuth } from "@clerk/nextjs";
import Link from "next/link";
import { useState, useEffect, type ReactNode } from "react";

function SignedIn({ children }: { children: ReactNode }) {
  const { isLoaded, isSignedIn } = useAuth();
  if (!isLoaded || !isSignedIn) return null;
  return <>{children}</>;
}

function SignedOut({ children }: { children: ReactNode }) {
  const { isLoaded, isSignedIn } = useAuth();
  if (!isLoaded || isSignedIn) return null;
  return <>{children}</>;
}

export default function LandingPage() {
  const [scrolled, setScrolled] = useState(false);

  useEffect(() => {
    const handleScroll = () => setScrolled(window.scrollY > 20);
    window.addEventListener("scroll", handleScroll);
    return () => window.removeEventListener("scroll", handleScroll);
  }, []);

  return (
    <div className="min-h-screen bg-[var(--surface-alt)] font-sans">
      
      {/* â”€â”€ SECTION 1: NAVBAR â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
      <nav 
        className={`fixed top-0 w-full z-50 transition-all duration-200 border-b ${
          scrolled ? "bg-white/90 backdrop-blur-md border-[var(--border)] shadow-sm py-3" : "bg-white border-transparent py-4"
        }`}
      >
        <div className="max-w-[1200px] mx-auto px-6 flex items-center justify-between">
          <Link href="/" className="text-xl font-bold text-[var(--primary)] tracking-tight">
            MedMind AI
          </Link>

          {/* Desktop Nav Links */}
          <div className="hidden md:flex items-center gap-8 text-sm font-medium text-[var(--text-secondary)]">
            <Link href="#technology" className="hover:text-[var(--primary)] transition-colors">Technology</Link>
            <Link href="#validation" className="hover:text-[var(--primary)] transition-colors">Validation</Link>
            <Link href="#pricing" className="hover:text-[var(--primary)] transition-colors">Pricing</Link>
          </div>

          <div className="flex items-center gap-3">
            <SignedOut>
              <SignInButton mode="modal">
                <button className="hidden md:inline-flex px-5 py-2 rounded-full border border-[var(--border)] text-sm font-semibold text-[var(--primary)] hover:bg-[var(--surface-alt)] transition-colors">
                  Login
                </button>
              </SignInButton>
            </SignedOut>
            <SignedIn>
              <UserButton />
            </SignedIn>
            <SignedOut>
              <SignUpButton mode="modal">
                <button className="px-5 py-2 rounded-full bg-[var(--secondary)] text-white text-sm font-semibold hover:bg-[var(--secondary-light)] transition-colors shadow-sm">
                  Get Started
                </button>
              </SignUpButton>
            </SignedOut>
          </div>
        </div>
      </nav>

      <main className="pt-24 md:pt-32">
        
        {/* â”€â”€ SECTION 2: HERO â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
        <section className="max-w-[1200px] mx-auto px-6 pb-16 md:pb-24 relative">
          <div className="absolute inset-0 opacity-40 pointer-events-none" style={{ backgroundImage: "radial-gradient(circle at 2px 2px, var(--border) 1px, transparent 0)", backgroundSize: "24px 24px" }}></div>
          
          <div className="relative z-10 flex flex-col md:flex-row items-center gap-12">
            
            {/* Left Side */}
            <div className="w-full md:w-[60%] flex flex-col gap-6">
              <div className="inline-flex items-center self-start px-3 py-1 rounded-full border border-[var(--secondary)] bg-[var(--teal-bg)]">
                <span className="text-[10px] font-bold tracking-widest text-[var(--secondary)] uppercase">
                  India's Clinical AI Frontier
                </span>
              </div>
              
              <h1 className="text-4xl md:text-5xl lg:text-[48px] font-bold text-[var(--primary)] leading-[1.15] tracking-tight">
                MedMind AI: Samjho Apni <br className="hidden md:block"/>
                Health Report in <span className="text-[var(--secondary)]">60 Seconds.</span>
              </h1>
              
              <p className="text-[18px] text-[var(--text-secondary)] leading-relaxed max-w-xl">
                Democratizing clinical intelligence for 1.4 billion people.<br className="hidden md:block" />
                Plain-language explanations in English or Hinglish.<br className="hidden md:block" />
                Starting at just Rs.99/month.
              </p>

              <div className="flex flex-col sm:flex-row items-start gap-4 mt-2">
                <Link href="/upload" className="px-6 py-3 rounded-full bg-[var(--secondary)] text-white font-semibold hover:bg-[var(--secondary-light)] transition-colors shadow-md flex items-center gap-2">
                  Explain My Lab Report
                </Link>
                <Link href="/chat" className="px-6 py-3 rounded-full border-2 border-[var(--primary)] text-[var(--primary)] font-semibold hover:bg-[var(--primary-light)] hover:text-white hover:border-[var(--primary-light)] transition-colors flex items-center gap-2">
                  Ask Symptoms
                </Link>
              </div>

              <div className="flex items-center gap-3 mt-4">
                <div className="flex -space-x-2">
                  <div className="w-8 h-8 rounded-full border-2 border-white bg-blue-100 flex items-center justify-center text-xs font-bold text-blue-800">A</div>
                  <div className="w-8 h-8 rounded-full border-2 border-white bg-green-100 flex items-center justify-center text-xs font-bold text-green-800">R</div>
                  <div className="w-8 h-8 rounded-full border-2 border-white bg-purple-100 flex items-center justify-center text-xs font-bold text-purple-800">S</div>
                </div>
                <p className="text-sm font-medium text-[var(--text-muted)]">
                  Join 50,000+ patients across India
                </p>
              </div>
            </div>

            {/* Right Side (Floating Card Mockup) */}
            <div className="w-full md:w-[40%] perspective-1000">
              <div 
                className="bg-white rounded-2xl p-6 shadow-xl border-l-4 border-l-[var(--secondary)]"
                style={{ transform: "rotate(-2deg)", boxShadow: "0 20px 40px rgba(10, 22, 40, 0.08)" }}
              >
                <div className="flex justify-between items-start mb-6">
                  <div>
                    <h3 className="font-bold text-[var(--primary)]">Lab Report Analysis</h3>
                    <p className="text-xs text-[var(--text-muted)]">Complete Blood Count</p>
                  </div>
                  <span className="px-2 py-1 bg-[var(--teal-bg)] text-[var(--secondary)] text-xs font-bold rounded-md">
                    Processed
                  </span>
                </div>
                
                <div className="bg-[var(--surface-alt)] rounded-xl p-4 border border-[var(--border)]">
                  <div className="flex items-center gap-2 mb-2">
                    <h4 className="font-semibold text-sm text-[var(--primary)]">Key Insight</h4>
                  </div>
                  <p className="text-sm text-[var(--text-secondary)] leading-relaxed">
                    Elevated HbA1c levels suggest a shift in metabolic markers. We recommend a consultation with a metabolic specialist.
                  </p>
                </div>
              </div>
            </div>

          </div>
        </section>

        {/* â”€â”€ SECTION 3: STATS BAR â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
        <section className="bg-white border-y border-[var(--border)] py-8">
          <div className="max-w-[1200px] mx-auto px-6 grid grid-cols-1 md:grid-cols-3 gap-8 md:gap-4 divide-y md:divide-y-0 md:divide-x divide-[var(--border)]">
            
            <div className="flex flex-col md:px-6 pt-4 md:pt-0">
              <div className="flex items-center gap-2 mb-2">
                <span className="text-[10px] font-bold tracking-widest text-[var(--text-muted)] uppercase">Potential Market</span>
              </div>
              <p className="text-3xl font-bold text-[var(--primary)] mb-1">Rs.4.5 Lakh Cr</p>
              <p className="text-xs text-[var(--text-secondary)]">Consumer Health AI Annual Recurring Revenue</p>
            </div>

            <div className="flex flex-col md:px-6 pt-6 md:pt-0">
              <div className="flex items-center gap-2 mb-2">
                <span className="text-[10px] font-bold tracking-widest text-[var(--text-muted)] uppercase">Travel Barrier</span>
              </div>
              <p className="text-3xl font-bold text-[var(--primary)] mb-1">4-6 Hours</p>
              <p className="text-xs text-[var(--text-secondary)]">Average travel time for rural patient to consult specialist</p>
            </div>

            <div className="flex flex-col md:px-6 pt-6 md:pt-0">
              <div className="flex items-center gap-2 mb-2">
                <span className="text-[10px] font-bold tracking-widest text-[var(--text-muted)] uppercase">Delay Risk</span>
              </div>
              <p className="text-3xl font-bold text-[var(--primary)] mb-1">72% Cases</p>
              <p className="text-xs text-[var(--text-secondary)]">Critical health escalations due to delayed diagnosis</p>
            </div>

          </div>
        </section>

        {/* â”€â”€ SECTION 4: FEATURES â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
        <section id="technology" className="py-24 max-w-[1200px] mx-auto px-6">
          <div className="text-center max-w-2xl mx-auto mb-16">
            <h2 className="text-3xl md:text-4xl font-bold text-[var(--primary)] mb-4 tracking-tight">
              Precision Diagnostics, Everywhere.
            </h2>
            <p className="text-[var(--text-secondary)]">
              We're bridging the gap between clinical expertise and everyday accessibility through powerful AI orchestration.
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            <div className="bg-white rounded-xl p-8 shadow-sm border border-[var(--border)] hover:shadow-md transition-shadow">
              <div className="w-12 h-12 rounded-xl bg-[var(--secondary)] flex items-center justify-center text-white text-xl mb-6 shadow-sm" />
              <h3 className="text-lg font-bold text-[var(--primary)] mb-3">60-Second Analysis</h3>
              <p className="text-sm text-[var(--text-secondary)] leading-relaxed">
                Upload any lab report in English or Hinglish. Our AI identifies anomalies and explains them in simple language instantly.
              </p>
            </div>

            <div className="bg-white rounded-xl p-8 shadow-sm border border-[var(--border)] hover:shadow-md transition-shadow">
              <div className="w-12 h-12 rounded-xl bg-[var(--secondary)] flex items-center justify-center text-white text-xl mb-6 shadow-sm" />
              <h3 className="text-lg font-bold text-[var(--primary)] mb-3">Differential Explanation</h3>
              <p className="text-sm text-[var(--text-secondary)] leading-relaxed">
                We don't just find one answer. We look at the full clinical picture to provide a range of possible explanations for your doctor.
              </p>
            </div>

            <div className="bg-white rounded-xl p-8 shadow-sm border border-[var(--border)] hover:shadow-md transition-shadow">
              <div className="w-12 h-12 rounded-xl bg-[var(--secondary)] flex items-center justify-center text-white text-xl mb-6 shadow-sm" />
              <h3 className="text-lg font-bold text-[var(--primary)] mb-3">Doctor Preparation</h3>
              <p className="text-sm text-[var(--text-secondary)] leading-relaxed">
                Go to your appointment with the right questions. Make every consultation count â€” in Hinglish or English.
              </p>
            </div>
          </div>
        </section>

        {/* â”€â”€ SECTION 5: DARK SECTION â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
        <section className="bg-[var(--dark-section)] py-24 text-white">
          <div className="max-w-[1200px] mx-auto px-6 grid grid-cols-1 md:grid-cols-2 gap-16 items-center">
            
            <div className="flex flex-col gap-6">
              <h2 className="text-4xl font-bold leading-tight text-white tracking-tight">
                Solving India's <br/>
                Healthcare Crisis.
              </h2>
              <p className="text-[var(--text-muted)] text-lg leading-relaxed">
                In India, there is only 1 doctor for every 1,457 citizens. We are leveraging AI to ensure that quality medical advice isn't a luxury limited to metros.
              </p>

              <div className="flex items-center gap-4 mt-4">
                <div className="bg-white/5 border border-white/10 rounded-xl p-4 flex-1">
                  <p className="text-2xl font-bold text-[var(--secondary)] mb-1">45%</p>
                  <p className="text-xs text-[var(--text-muted)] font-medium">Error Reduction</p>
                </div>
                <div className="bg-white/5 border border-white/10 rounded-xl p-4 flex-1">
                  <p className="text-2xl font-bold text-[var(--secondary)] mb-1">1M+</p>
                  <p className="text-xs text-[var(--text-muted)] font-medium">Reports Analyzed</p>
                </div>
              </div>

              <div className="flex flex-wrap gap-2 mt-4">
                {["Bhopal", "Nagpur", "Patna", "Lucknow"].map(city => (
                  <span key={city} className="px-3 py-1 rounded-full text-xs font-semibold bg-[var(--secondary)]/20 text-[var(--secondary)] border border-[var(--secondary)]/30">
                    {city}
                  </span>
                ))}
              </div>
            </div>

            <div className="bg-[var(--primary-light)] rounded-2xl p-6 border-l-4 border-l-[var(--secondary)] shadow-2xl relative overflow-hidden">
              <div className="absolute inset-0 opacity-20" style={{ background: "linear-gradient(135deg, var(--secondary) 0%, transparent 100%)" }}></div>
              <div className="relative z-10 flex flex-col gap-4">
                <div className="flex items-center justify-between border-b border-white/10 pb-4">
                  <div className="flex gap-2">
                    <div className="w-3 h-3 rounded-full bg-red-500"></div>
                    <div className="w-3 h-3 rounded-full bg-amber-500"></div>
                    <div className="w-3 h-3 rounded-full bg-green-500"></div>
                  </div>
                  <span className="text-[10px] font-bold text-white/50 tracking-widest uppercase">MEDMIND CORE V2.0</span>
                </div>
                
                <div className="flex flex-col gap-3 py-4">
                  <div className="h-4 bg-white/10 rounded w-3/4"></div>
                  <div className="h-4 bg-white/10 rounded w-1/2"></div>
                  <div className="flex gap-2 mt-2">
                    <div className="h-20 bg-[var(--secondary)]/20 rounded w-1/3 border border-[var(--secondary)]/30"></div>
                    <div className="h-20 bg-white/5 rounded w-1/3"></div>
                    <div className="h-20 bg-white/5 rounded w-1/3"></div>
                  </div>
                </div>

                <div className="text-xs text-[var(--secondary)] font-medium flex items-center gap-2 pt-2">
                  <span className="w-2 h-2 rounded-full bg-[var(--secondary)] animate-pulse"></span>
                  Live Beta: Processing queries daily
                </div>
              </div>
            </div>

          </div>
        </section>

        {/* â”€â”€ SECTION 6: CONFIDENCE STATS â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
        <section id="validation" className="bg-[var(--dark-section)] pb-24 text-white border-t border-white/10">
          <div className="max-w-[1200px] mx-auto px-6 grid grid-cols-1 md:grid-cols-2 gap-8 items-stretch pt-24">
            
            <div className="bg-gradient-to-br from-white/5 to-transparent border border-white/10 rounded-2xl p-8 flex flex-col relative overflow-hidden">
              <div className="absolute top-0 right-0 w-32 h-32 bg-[var(--secondary)] opacity-10 rounded-full blur-3xl"></div>
              
              <div className="inline-block self-start px-2 py-1 rounded text-[10px] font-bold bg-[var(--secondary)]/20 text-[var(--secondary)] mb-6">
                INVESTMENT VERIFIED
              </div>
              <h2 className="text-2xl font-bold mb-3">Quantifiable Institutional Confidence</h2>
              <p className="text-[var(--text-muted)] text-sm mb-8 max-w-sm leading-relaxed">
                Our platform has been assessed against AI-Med Maturity Framework.
              </p>
              
              <div className="flex items-center gap-8 mt-auto">
                <div>
                  <p className="text-3xl font-bold text-white mb-1">94%</p>
                  <p className="text-xs text-[var(--text-muted)] font-medium">Recall Accuracy</p>
                </div>
                <div>
                  <p className="text-3xl font-bold text-white mb-1">A+</p>
                  <p className="text-xs text-[var(--text-muted)] font-medium">Data Governance</p>
                </div>
              </div>
            </div>

            <div className="bg-gradient-to-bl from-white/5 to-transparent border border-white/10 rounded-2xl p-8 flex flex-col items-center justify-center text-center">
              <div className="relative w-40 h-40 flex items-center justify-center mb-6">
                <svg viewBox="0 0 36 36" className="w-full h-full transform -rotate-90">
                  <path
                    className="text-white/10"
                    strokeWidth="3"
                    stroke="currentColor"
                    fill="none"
                    d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                  />
                  <path
                    className="text-[var(--secondary)]"
                    strokeDasharray="81, 100"
                    strokeWidth="3"
                    strokeLinecap="round"
                    stroke="currentColor"
                    fill="none"
                    d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831"
                  />
                </svg>
                <div className="absolute inset-0 flex flex-col items-center justify-center">
                  <span className="text-4xl font-bold text-white">81</span>
                  <span className="text-[10px] font-bold text-[var(--secondary)] uppercase tracking-wider mt-1">Strong Go</span>
                </div>
              </div>

              <p className="text-sm font-bold tracking-widest text-[var(--text-muted)] uppercase mb-4">Index Score</p>
              
              <div className="flex gap-3">
                <span className="px-3 py-1.5 bg-white/10 rounded-full text-xs font-semibold text-white">Reliability 98.2%</span>
                <span className="px-3 py-1.5 bg-white/10 rounded-full text-xs font-semibold text-white">Market Fit: High</span>
              </div>
            </div>

          </div>
        </section>

        {/* â”€â”€ SECTION 7: PRICING â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
        <section id="pricing" className="py-24 bg-white border-b border-[var(--border)]">
          <div className="max-w-[1200px] mx-auto px-6">
            <div className="text-center max-w-2xl mx-auto mb-16">
              <h2 className="text-3xl font-bold text-[var(--primary)] mb-4 tracking-tight">Transparent Care Pricing</h2>
              <p className="text-[var(--text-secondary)]">Quality diagnostics at the price of a coffee.</p>
            </div>

            <div className="max-w-[400px] mx-auto bg-white rounded-2xl border border-[var(--border)] shadow-xl overflow-hidden relative">
              <div className="bg-[var(--secondary)] text-white text-[10px] font-bold tracking-widest uppercase text-center py-2">
                Most Popular for Families
              </div>
              <div className="p-8">
                <h3 className="text-xl font-bold text-[var(--primary)] mb-2">Basic Care</h3>
                <div className="flex items-end gap-1 mb-6">
                  <span className="text-4xl font-bold text-[var(--primary)]">Rs.99</span>
                  <span className="text-sm font-medium text-[var(--text-muted)] mb-1">/month</span>
                </div>

                <ul className="flex flex-col gap-4 mb-8">
                  {[
                    "Unlimited Lab Report Analysis",
                    "Bilingual Support (Hinglish/English)",
                    "Risk Assessment Dashboard",
                    "1 Specialist Consultation/Year"
                  ].map((feature, i) => (
                    <li key={i} className="flex items-center gap-3 text-sm text-[var(--text-primary)] font-medium">
                      <span className="text-[var(--secondary)] font-bold">-</span>
                      {feature}
                    </li>
                  ))}
                </ul>

                <Link href="/chat" className="block w-full py-3 rounded-full bg-[var(--primary)] text-white text-center font-semibold hover:bg-[var(--primary-light)] transition-colors mb-3 shadow-md">
                  Get Started Now
                </Link>
                <p className="text-xs text-center text-[var(--text-muted)] font-medium">
                  Cancel anytime. No hidden fees.
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* â”€â”€ SECTION 8: CTA BANNER â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
        <section className="bg-gradient-to-r from-[var(--secondary)] to-[var(--secondary-light)] py-20 text-center px-6">
          <h2 className="text-3xl md:text-4xl font-bold text-[var(--primary)] mb-4 tracking-tight">
            Take Control of Your Health Today.
          </h2>
          <p className="text-[var(--primary)] font-medium max-w-lg mx-auto mb-8 opacity-90">
            Don't wait for symptoms to worsen. Get AI-powered insights in plain language.
          </p>
          <div className="flex flex-col sm:flex-row justify-center items-center gap-4">
            <Link href="/chat" className="px-8 py-3 rounded-full bg-[var(--primary)] text-white font-semibold hover:bg-[var(--primary-light)] transition-colors shadow-lg w-full sm:w-auto">
              Get Started Free
            </Link>
            <Link href="/upload" className="px-8 py-3 rounded-full border-2 border-[var(--primary)] text-[var(--primary)] font-semibold hover:bg-[var(--primary)] hover:text-white transition-colors w-full sm:w-auto">
              View Sample Report
            </Link>
          </div>
        </section>

      </main>

      {/* â”€â”€ SECTION 9: FOOTER â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€ */}
      <footer className="bg-[var(--primary)] text-white pt-16">
        <div className="max-w-[1200px] mx-auto px-6 flex flex-col md:flex-row justify-between items-start gap-8 border-b border-white/10 pb-12">
          <div className="flex flex-col gap-3 max-w-sm">
            <span className="text-2xl font-bold tracking-tight">MedMind AI</span>
            <p className="text-sm text-[var(--text-muted)] font-medium">
              Â© 2026 MedMind AI. Advanced Clinical Intelligence for All India.
            </p>
          </div>

          <div className="flex gap-6 text-sm text-[var(--text-muted)] font-medium">
            <Link href="#" className="hover:text-white transition-colors">Privacy Policy</Link>
            <Link href="#" className="hover:text-white transition-colors">Clinical Guidelines</Link>
            <Link href="#" className="hover:text-white transition-colors">About</Link>
            <Link href="#" className="hover:text-white transition-colors">Contact</Link>
          </div>
        </div>

        <div className="bg-black/20 py-4 text-center px-6">
          <p className="mx-auto max-w-4xl text-sm font-semibold leading-relaxed text-white">
            MedMind provides educational health information only. It is NOT a
            medical diagnosis tool and is not regulated by CDSCO or any medical
            authority. Always consult a qualified doctor.
          </p>
        </div>
      </footer>

    </div>
  );
}


