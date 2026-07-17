import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "SolutionForge",
  description: "AI Multi-Agent Cloud Solution Architect Copilot",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="font-sans antialiased">{children}</body>
    </html>
  );
}
