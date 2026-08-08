export default function MethodologyPage() {
  return (
    <div className="space-y-8 max-w-4xl">
      <div>
        <h1 className="text-2xl font-bold text-gray-100">Methodology & Caveats</h1>
        <p className="text-gray-400 mt-1">
          Full transparency on how these benchmarks were conducted.
        </p>
      </div>

      {/* Dataset */}
      <section className="glass-card p-6 space-y-4">
        <h2 className="text-lg font-semibold text-gray-200">Dataset</h2>
        <div className="space-y-2 text-sm text-gray-300">
          <p><strong>Source:</strong> SNAP soc-pokec (Slovak social network, May 2012 crawl)</p>
          <p><strong>Full dataset:</strong> 1,632,803 nodes, 30,622,564 edges</p>
          <p><strong>Sampled subgraph:</strong> 20,000 nodes, 298,871 edges</p>
          <p><strong>Sampling method:</strong> Induced subgraph on first 20,000 node IDs.
            Only edges where BOTH endpoints are in the node set are retained, preserving
            graph connectivity for traversal benchmarks.</p>
          <p><strong>Node attributes:</strong> id, public, completion_pct, gender, region, age
            (extracted from profile data)</p>
          <p><strong>Edge type:</strong> FRIEND_OF (directed friendship relation)</p>
        </div>
      </section>

      {/* Platform Specs */}
      <section className="glass-card p-6 space-y-4">
        <h2 className="text-lg font-semibold text-gray-200">Platform Specifications</h2>
        <div className="caveat-banner mb-4">
          <p className="text-sm text-amber-200/80">
            <strong>These platforms are NOT on equal resource tiers.</strong> Direct
            performance comparisons must account for the hardware differences below.
          </p>
        </div>
        <div className="overflow-x-auto">
          <table className="data-table">
            <thead>
              <tr>
                <th>Platform</th>
                <th>Plan</th>
                <th>RAM</th>
                <th>vCPU</th>
                <th>Storage</th>
                <th>Architecture</th>
                <th>Query Lang</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td className="text-blue-400 font-semibold">CognoDB Cloud</td>
                <td>Free</td><td className="font-mono">512 MB</td><td className="font-mono">0.5</td>
                <td>Shared disk</td><td>Native graph, disk-based</td><td>Cypher</td>
              </tr>
              <tr>
                <td className="text-purple-400 font-semibold">Neo4j AuraDB</td>
                <td>Free</td><td className="font-mono">512 MB</td><td className="font-mono">0.5</td>
                <td>Shared disk</td><td>Native graph, disk-based</td><td>Cypher</td>
              </tr>
              <tr>
                <td className="text-cyan-400 font-semibold">Memgraph Cloud</td>
                <td>Free</td><td className="font-mono">2 GB</td><td className="font-mono">2.0</td>
                <td>In-memory</td><td>In-memory graph engine</td><td>Cypher</td>
              </tr>
              <tr>
                <td className="text-emerald-400 font-semibold">ArangoDB Oasis</td>
                <td>Free</td><td className="font-mono">~512 MB</td><td className="font-mono">Shared</td>
                <td>Shared disk</td><td>Multi-model, disk-based</td><td>AQL</td>
              </tr>
              <tr>
                <td className="text-amber-400 font-semibold">FalkorDB Cloud</td>
                <td>Free</td><td className="font-mono">~1 GB</td><td className="font-mono">Shared</td>
                <td>In-memory (Redis)</td><td>Redis-based graph</td><td>Cypher dialect</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      {/* Fairness */}
      <section className="glass-card p-6 space-y-4">
        <h2 className="text-lg font-semibold text-gray-200">Fairness Controls</h2>
        <ul className="space-y-2 text-sm text-gray-300 list-disc list-inside">
          <li>Same dataset (identical CSV files) loaded into all 5 platforms</li>
          <li>Same random seed (42) for start-node selection across all platforms</li>
          <li>Same client machine, sequential execution from one script</li>
          <li>Warm-up pass before every timed benchmark on every platform</li>
          <li>Same indexes created: node id, age, region (where supported)</li>
          <li>100 iterations per read workload, 50 for aggregations</li>
          <li>p50 and p95 percentiles reported (not just mean)</li>
        </ul>
      </section>

      {/* Caveats */}
      <section className="glass-card p-6 space-y-4">
        <h2 className="text-lg font-semibold text-gray-200">Known Caveats</h2>
        <div className="space-y-3 text-sm text-gray-300">
          <div className="flex items-start gap-3">
            <span className="text-amber-400 mt-0.5">1.</span>
            <p><strong>Resource asymmetry:</strong> Memgraph has 4x the RAM and 4x the CPU
              of CognoDB/Neo4j. This is a significant advantage for in-memory workloads.</p>
          </div>
          <div className="flex items-start gap-3">
            <span className="text-amber-400 mt-0.5">2.</span>
            <p><strong>Query language:</strong> ArangoDB uses AQL (not Cypher). Queries were
              manually translated and may not be optimally tuned for AQL idioms.</p>
          </div>
          <div className="flex items-start gap-3">
            <span className="text-amber-400 mt-0.5">3.</span>
            <p><strong>Network latency:</strong> All platforms are in different cloud regions.
              The client machine&apos;s network path to each platform varies.</p>
          </div>
          <div className="flex items-start gap-3">
            <span className="text-amber-400 mt-0.5">4.</span>
            <p><strong>Free-tier throttling:</strong> Some platforms may throttle requests
              on free tiers, particularly under concurrent workloads.</p>
          </div>
          <div className="flex items-start gap-3">
            <span className="text-amber-400 mt-0.5">5.</span>
            <p><strong>Storage metrics:</strong> Not all platforms expose storage footprint
              via API on free tiers. Where unavailable, marked as not_observable.</p>
          </div>
          <div className="flex items-start gap-3">
            <span className="text-amber-400 mt-0.5">6.</span>
            <p><strong>FalkorDB Cypher dialect:</strong> FalkorDB&apos;s Cypher implementation
              may differ from Neo4j&apos;s standard Cypher in edge cases.</p>
          </div>
        </div>
      </section>

      {/* Reproduction */}
      <section className="glass-card p-6 space-y-4">
        <h2 className="text-lg font-semibold text-gray-200">Reproduction Instructions</h2>
        <div className="space-y-3 text-sm text-gray-300">
          <div className="p-4 rounded-lg bg-gray-900/50 border border-gray-700/50 font-mono text-xs space-y-1">
            <p className="text-gray-500"># 1. Clone and install</p>
            <p>git clone &lt;repo-url&gt; && cd cognobench</p>
            <p>pip install -r requirements.txt</p>
            <p className="text-gray-500 mt-2"># 2. Configure credentials</p>
            <p>cp .env.example .env</p>
            <p className="text-gray-500"># Edit .env with real credentials</p>
            <p className="text-gray-500 mt-2"># 3. Run full benchmark suite</p>
            <p className="text-green-400">python scripts/run_all.py</p>
            <p className="text-gray-500 mt-2"># 4. Generate AI insights</p>
            <p className="text-green-400">python scripts/generate_insights.py</p>
            <p className="text-gray-500 mt-2"># 5. Launch dashboard</p>
            <p>cd dashboard && npm install && npm run dev</p>
          </div>
        </div>
      </section>
    </div>
  );
}
