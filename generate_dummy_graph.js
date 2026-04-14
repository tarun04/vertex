import fs from 'fs';
import path from 'path';

const nodes = [];
const edges = [];

// Generate 1000 nodes
for (let i = 0; i < 1000; i++) {
  const isFile = Math.random() > 0.8;
  nodes.push([
    `node_${i}`,
    {
      type: isFile ? "file" : "symbol",
      kind: isFile ? null : (Math.random() > 0.5 ? "function" : "class"),
      file: `src/file_${Math.floor(i / 10)}.ts`,
      line: Math.floor(Math.random() * 500),
      community: Math.floor(i / 100),
      rationales: Math.random() > 0.9 ? [{ type: "WHY", text: "Because we need it", line: 10 }] : []
    }
  ]);
}

// Generate 2000 edges
for (let i = 0; i < 2000; i++) {
  const source = `node_${Math.floor(Math.random() * 1000)}`;
  const target = `node_${Math.floor(Math.random() * 1000)}`;
  if (source !== target) {
    edges.push([
      source,
      target,
      { type: Math.random() > 0.5 ? "contains" : "imports" }
    ]);
  }
}

const graphData = {
  nodes,
  edges,
  metrics: {
    nexus_nodes: [["node_0", 0.05], ["node_10", 0.04]],
    impact_radius: [["node_5", 50], ["node_20", 40]],
    entry_points: ["node_100", "node_200"],
    rationale_density: 0.15,
    coupling_anomalies: []
  },
  communities: {}
};

for (let i = 0; i < 10; i++) {
  graphData.communities[`community_${i}`] = nodes.filter(n => n[1].community === i).map(n => n[0]);
}

fs.mkdirSync('public', { recursive: true });
fs.writeFileSync('public/graph.json', JSON.stringify(graphData, null, 2));
console.log('Generated public/graph.json');
