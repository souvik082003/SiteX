import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "SiteX — Scan your site, Know every mistake",
  description: "SiteX scans your website for security vulnerabilities, performance issues, and tech stack — with proof and fix code for every mistake found.",
  keywords: "website scanner, security audit, performance check, tech stack detector, web security",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="bg-grid" />
        {children}
      </body>
    </html>
  );
}
