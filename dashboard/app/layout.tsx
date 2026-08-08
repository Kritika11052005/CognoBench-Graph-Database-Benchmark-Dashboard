import type { Metadata, Viewport } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import Sidebar from "./components/Sidebar";

const inter = Inter({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

export const viewport: Viewport = {
  themeColor: "#0a0e1a",
  colorScheme: "dark",
};

export const metadata: Metadata = {
  metadataBase: new URL("https://cogno-bench-graph-database-benchmar.vercel.app/"),
  title: {
    default: "CognoBench — Managed Graph Database Benchmark Suite",
    template: "%s | CognoBench",
  },
  description:
    "Comprehensive performance benchmarking of CognoDB Cloud against Neo4j AuraDB, Memgraph Cloud, ArangoDB Oasis, and FalkorDB Cloud on the SNAP Pokec social network dataset.",
  applicationName: "CognoBench",
  authors: [{ name: "CognoBench Team" }],
  creator: "CognoBench Team",
  publisher: "CognoBench",
  keywords: [
    "CognoBench",
    "Graph Database Benchmark",
    "CognoDB Cloud",
    "Neo4j AuraDB",
    "Memgraph Cloud",
    "ArangoDB Oasis",
    "FalkorDB Cloud",
    "Cypher",
    "AQL",
    "Graph Analytics",
    "SNAP Pokec Dataset",
  ],
  robots: {
    index: true,
    follow: true,
  },
  icons: {
    icon: [
      { url: "/icon.png", type: "image/png" },
      { url: "/favicon.ico", sizes: "any" },
    ],
    shortcut: ["/favicon.ico"],
    apple: [{ url: "/apple-touch-icon.png", sizes: "180x180", type: "image/png" }],
  },
  openGraph: {
    type: "website",
    locale: "en_US",
    url: "https://cognobench.vercel.app",
    title: "CognoBench — Managed Graph Database Benchmark Suite",
    description:
      "Comprehensive performance benchmarking of CognoDB Cloud against Neo4j AuraDB, Memgraph Cloud, ArangoDB Oasis, and FalkorDB Cloud.",
    siteName: "CognoBench",
    images: [
      {
        url: "/og-image.png",
        width: 1024,
        height: 1024,
        alt: "CognoBench Graph Database Benchmark Dashboard",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "CognoBench — Managed Graph Database Benchmark Suite",
    description:
      "Benchmarking CognoDB Cloud, Neo4j, Memgraph, ArangoDB, and FalkorDB on identical social network graph workloads.",
    images: ["/og-image.png"],
  },
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={`${inter.variable} h-full antialiased dark`}>
      <head>
        <link rel="icon" href="/favicon.ico" sizes="any" />
        <link rel="icon" href="/icon.png" type="image/png" />
        <link rel="apple-touch-icon" href="/apple-touch-icon.png" />
      </head>
      <body className="min-h-full flex bg-[#0a0e1a]">
        <Sidebar />
        <main className="flex-1 ml-64 p-8 page-enter">
          {children}
        </main>
      </body>
    </html>
  );
}

