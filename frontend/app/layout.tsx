import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Classical Texts Search Engine",
  description: "A scholarly search engine for Greek and Roman classical texts",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en">
      <body className="bg-parchment text-ink min-h-screen">
        {children}
      </body>
    </html>
  );
}
