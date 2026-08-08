import { NextRequest, NextResponse } from "next/server";

export async function POST(request: NextRequest) {
  try {
    const { question } = await request.json();
    if (!question || typeof question !== "string") {
      return NextResponse.json({ error: "Missing question" }, { status: 400 });
    }

    const apiKey = process.env.GOOGLE_GEMINI_API_KEY;
    if (!apiKey) {
      return NextResponse.json(
        { answer: "Gemini API key not configured. Set GOOGLE_GEMINI_API_KEY in your environment." },
        { status: 200 }
      );
    }

    // Read results.json for context
    const fs = await import("fs");
    const path = await import("path");
    const resultsPath = path.join(process.cwd(), "public", "data", "results.json");
    let resultsJson = "No benchmark results available.";
    try {
      resultsJson = fs.readFileSync(resultsPath, "utf-8");
    } catch {
      // Results not available
    }

    // Call Gemini
    const response = await fetch(
      `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key=${apiKey}`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          contents: [
            {
              parts: [
                {
                  text: `You are a database benchmarking expert. Answer the user's question based on these benchmark results comparing 5 graph databases (CognoDB, Neo4j AuraDB, Memgraph Cloud, ArangoDB Oasis, FalkorDB Cloud).

BENCHMARK RESULTS:
${resultsJson.substring(0, 8000)}

USER QUESTION: ${question}

Provide a concise, data-grounded answer. Reference specific numbers when possible. Note resource tier differences (Memgraph has 4x resources vs CognoDB/Neo4j).`,
                },
              ],
            },
          ],
        }),
      }
    );

    const data = await response.json();
    const answer =
      data?.candidates?.[0]?.content?.parts?.[0]?.text ||
      "Unable to generate an answer at this time.";

    return NextResponse.json({ answer });
  } catch (error) {
    return NextResponse.json(
      { answer: `Error: ${error instanceof Error ? error.message : "Unknown error"}` },
      { status: 200 }
    );
  }
}
