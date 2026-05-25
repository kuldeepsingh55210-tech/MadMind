import type { Metadata } from "next";
import { ClerkProvider } from "@clerk/nextjs";
import { Inter } from "next/font/google";
import ConsentModal from "@/components/ConsentModal";
import "./globals.css";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "MedMind AI - Samjho Apni Health Report",
  description: "AI-powered health literacy for Indian families",
  keywords: ["health report", "blood test", "AI health", "medical assistant", "India", "CBC report"],
  authors: [{ name: "MedMind" }],
};

export default function RootLayout({
  children,
}: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <head>
        <meta charSet="utf-8" />
      </head>
      <body className={`${inter.className} min-h-full flex flex-col`}>
        <ClerkProvider afterSignOutUrl="/">
          {children}
          <ConsentModal />
        </ClerkProvider>
      </body>
    </html>
  );
}
