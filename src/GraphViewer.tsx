import React, { useEffect, useRef, useState } from 'react';
import Graph from 'graphology';
import Sigma from 'sigma';
import forceAtlas2 from 'graphology-layout-forceatlas2';
import Fuse from 'fuse.js';
import { Search, Info, AlertTriangle, Activity, Layers } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';

// Colors for communities
const COLORS = [
  '#ef4444', '#f97316', '#f59e0b', '#84cc16', '#22c55e', 
  '#10b981', '#14b8a6', '#06b6d4', '#0ea5e9', '#3b82f6',
  '#6366f1', '#8b5cf6', '#a855f7', '#d946ef', '#ec4899', '#f43f5e'
];

export default function GraphViewer() {
  const containerRef = useRef<HTMLDivElement>(null);
  const [graphData, setGraphData] = useState<any>(null);
  const [sigmaInstance, setSigmaInstance] = useState<Sigma | null>(null);
  const [searchQuery, setSearchQuery] = useState('');
  const [searchResults, setSearchResults] = useState<any[]>([]);
  const [fuse, setFuse] = useState<Fuse<any> | null>(null);
  const [selectedNode, setSelectedNode] = useState<any>(null);
  const [collapsedCommunities, setCollapsedCommunities] = useState<Set<string>>(new Set());

  useEffect(() => {
    fetch('/graph.json')
      .then(res => res.json())
      .then(data => {
        setGraphData(data);
        
        // Setup Fuse.js for search
        const searchItems = data.nodes.map((n: any) => ({
          id: n[0],
          ...n[1]
        }));
        setFuse(new Fuse(searchItems, { keys: ['id', 'name', 'file'], threshold: 0.3 }));
      })
      .catch(err => console.error("Failed to load graph data", err));
  }, []);

  useEffect(() => {
    if (!containerRef.current || !graphData) return;

    const graph = new Graph();

    // Add nodes
    graphData.nodes.forEach((n: any) => {
      const id = n[0];
      const data = n[1];
      const community = data.community !== undefined ? data.community : 0;
      const color = COLORS[community % COLORS.length];
      
      // Preserve original semantic type in 'metaType' so Sigma's 'type' attribute is free for renderers
      const attrs: any = {
        x: Math.random() * 100,
        y: Math.random() * 100,
        size: data.type === 'file' ? 10 : 5,
        color: color,
        label: data.name || id,
        ...data
      };
      if (attrs.type) {
        attrs.metaType = attrs.type;
        delete attrs.type;
      }
      
      graph.addNode(id, attrs);
    });

    // Add edges
    graphData.edges.forEach((e: any) => {
      if (graph.hasNode(e[0]) && graph.hasNode(e[1])) {
        // Avoid adding duplicate edges which graphology throws on
        if (!graph.hasEdge(e[0], e[1])) {
          const attrs: any = {
            color: '#334155',
            size: 1,
            ...(e[2] || {})
          };
          // Move any user-provided 'type' to 'metaType' to avoid Sigma program lookup errors
          if (attrs.type) {
            attrs.metaType = attrs.type;
            delete attrs.type;
          }
          graph.addEdge(e[0], e[1], attrs);
        }
      }
    });

    // Run layout
    forceAtlas2.assign(graph, {
      iterations: 100,
      settings: {
        gravity: 1,
        scalingRatio: 10,
        strongGravityMode: true
      }
    });

    const sigma = new Sigma(graph, containerRef.current, {
      renderLabels: true,
      labelFont: 'Inter',
      labelColor: { color: '#94a3b8' },
      labelSize: 12,
    });

    sigma.on('clickNode', (e) => {
      const nodeId = e.node;
      const nodeData = graph.getNodeAttributes(nodeId);
      setSelectedNode({ id: nodeId, ...nodeData });
    });

    sigma.on('clickStage', () => {
      setSelectedNode(null);
    });

    setSigmaInstance(sigma);

    return () => {
      sigma.kill();
    };
  }, [graphData]);

  useEffect(() => {
    if (fuse && searchQuery) {
      const results = fuse.search(searchQuery).slice(0, 10);
      setSearchResults(results);
    } else {
      setSearchResults([]);
    }
  }, [searchQuery, fuse]);

  const handleSearchSelect = (nodeId: string) => {
    if (!sigmaInstance) return;
    
    const graph = sigmaInstance.getGraph();
    if (!graph.hasNode(nodeId)) return;

    const nodeData = graph.getNodeAttributes(nodeId);
    setSelectedNode({ id: nodeId, ...nodeData });
    
    const pos = sigmaInstance.getNodeDisplayData(nodeId);
    if (pos) {
      sigmaInstance.getCamera().animate({ x: pos.x, y: pos.y, ratio: 0.5 }, { duration: 500 });
    }
    setSearchQuery('');
  };

  const toggleCommunity = (communityId: string) => {
    if (!sigmaInstance || !graphData) return;
    
    const newCollapsed = new Set(collapsedCommunities);
    if (newCollapsed.has(communityId)) {
      newCollapsed.delete(communityId);
    } else {
      newCollapsed.add(communityId);
    }
    setCollapsedCommunities(newCollapsed);
    
    const graph = sigmaInstance.getGraph();
    
    // Simple implementation of community collapsing: hide nodes
    graph.forEachNode((node, attributes) => {
      const comm = `community_${attributes.community}`;
      if (newCollapsed.has(comm)) {
        graph.setNodeAttribute(node, 'hidden', true);
      } else {
        graph.setNodeAttribute(node, 'hidden', false);
      }
    });
  };

  if (!graphData) {
    return <div className="flex h-screen items-center justify-center bg-slate-950 text-slate-200">Loading Knowledge Graph...</div>;
  }

  return (
    <div className="flex h-screen w-full bg-slate-950 text-slate-200 overflow-hidden font-sans">
      {/* Sidebar */}
      <div className="w-80 flex-shrink-0 border-r border-slate-800 bg-slate-900/50 backdrop-blur-xl flex flex-col z-10 shadow-2xl">
        <div className="p-4 border-b border-slate-800">
          <h1 className="text-xl font-bold bg-gradient-to-r from-blue-400 to-cyan-300 bg-clip-text text-transparent flex items-center gap-2">
            <Layers className="w-5 h-5 text-blue-400" />
            Project Vertex
          </h1>
          <p className="text-xs text-slate-400 mt-1">Deterministic Knowledge Graph</p>
        </div>

        <div className="p-4 border-b border-slate-800">
          <div className="relative">
            <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-slate-500" />
            <Input
              type="text"
              placeholder="Search symbols, files..."
              className="pl-9 bg-slate-800/50 border-slate-700 text-slate-200 placeholder:text-slate-500 focus-visible:ring-blue-500"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>
          
          {searchResults.length > 0 && (
            <div className="absolute left-4 right-4 mt-1 bg-slate-800 border border-slate-700 rounded-md shadow-lg overflow-hidden z-50">
              {searchResults.map((result) => (
                <div 
                  key={result.item.id}
                  className="px-3 py-2 hover:bg-slate-700 cursor-pointer text-sm"
                  onClick={() => handleSearchSelect(result.item.id)}
                >
                  <div className="font-medium text-slate-200 truncate">{result.item.name || result.item.id}</div>
                  <div className="text-xs text-slate-400 truncate">{result.item.file}</div>
                </div>
              ))}
            </div>
          )}
        </div>

        <ScrollArea className="flex-1">
          <Tabs defaultValue="report" className="w-full">
            <TabsList className="w-full grid grid-cols-2 bg-slate-900/50 rounded-none border-b border-slate-800 p-0 h-auto">
              <TabsTrigger value="report" className="rounded-none py-3 data-[state=active]:bg-slate-800 data-[state=active]:text-blue-400">Executive Report</TabsTrigger>
              <TabsTrigger value="communities" className="rounded-none py-3 data-[state=active]:bg-slate-800 data-[state=active]:text-blue-400">Communities</TabsTrigger>
            </TabsList>
            
            <TabsContent value="report" className="p-4 space-y-6 m-0">
              <div>
                <h3 className="text-sm font-semibold text-slate-300 flex items-center gap-2 mb-3">
                  <Activity className="w-4 h-4 text-blue-400" />
                  Architectural Pillars
                </h3>
                <div className="space-y-2">
                  {graphData.metrics.nexus_nodes?.map((node: any, i: number) => (
                    <div key={i} className="bg-slate-800/50 p-2 rounded border border-slate-700/50 text-xs flex justify-between items-center cursor-pointer hover:bg-slate-700/50" onClick={() => handleSearchSelect(node[0])}>
                      <span className="truncate mr-2 font-mono text-slate-300">{node[0]}</span>
                      <Badge variant="secondary" className="bg-blue-500/10 text-blue-400 border-blue-500/20 shrink-0">{node[1].toFixed(4)}</Badge>
                    </div>
                  ))}
                </div>
              </div>

              <div>
                <h3 className="text-sm font-semibold text-slate-300 flex items-center gap-2 mb-3">
                  <AlertTriangle className="w-4 h-4 text-amber-400" />
                  Fragility Warning
                </h3>
                <div className="space-y-2">
                  {graphData.metrics.impact_radius?.map((node: any, i: number) => (
                    <div key={i} className="bg-slate-800/50 p-2 rounded border border-slate-700/50 text-xs flex justify-between items-center cursor-pointer hover:bg-slate-700/50" onClick={() => handleSearchSelect(node[0])}>
                      <span className="truncate mr-2 font-mono text-slate-300">{node[0]}</span>
                      <Badge variant="secondary" className="bg-amber-500/10 text-amber-400 border-amber-500/20 shrink-0">Radius: {node[1]}</Badge>
                    </div>
                  ))}
                </div>
              </div>

              <div>
                <h3 className="text-sm font-semibold text-slate-300 flex items-center gap-2 mb-3">
                  <Info className="w-4 h-4 text-emerald-400" />
                  Technical Debt
                </h3>
                <Card className="bg-slate-800/50 border-slate-700/50">
                  <CardContent className="p-4 flex flex-col items-center justify-center">
                    <div className="text-3xl font-light text-slate-200 mb-1">
                      {graphData.metrics.rationale_density?.toFixed(2) || "0.00"}
                    </div>
                    <div className="text-xs text-slate-400 text-center">Rationales per Symbol</div>
                  </CardContent>
                </Card>
              </div>
            </TabsContent>

            <TabsContent value="communities" className="p-4 space-y-2 m-0">
              {Object.keys(graphData.communities).map((commId, i) => {
                const count = graphData.communities[commId].length;
                const isCollapsed = collapsedCommunities.has(commId);
                const color = COLORS[i % COLORS.length];
                
                return (
                  <div 
                    key={commId} 
                    className={`p-3 rounded border cursor-pointer transition-colors ${isCollapsed ? 'bg-slate-900 border-slate-800 opacity-60' : 'bg-slate-800/50 border-slate-700/50 hover:bg-slate-700/50'}`}
                    onClick={() => toggleCommunity(commId)}
                  >
                    <div className="flex justify-between items-center">
                      <div className="flex items-center gap-2">
                        <div className="w-3 h-3 rounded-full" style={{ backgroundColor: color }}></div>
                        <span className="text-sm font-medium text-slate-300">Community {i}</span>
                      </div>
                      <Badge variant="outline" className="text-slate-400 border-slate-700">{count} nodes</Badge>
                    </div>
                  </div>
                );
              })}
            </TabsContent>
          </Tabs>
        </ScrollArea>
      </div>

      {/* Main Graph Area */}
      <div className="flex-1 relative">
        <div ref={containerRef} className="w-full h-full" />
        
        {/* Node Details Panel */}
        {selectedNode && (
          <div className="absolute top-4 right-4 w-80 bg-slate-900/90 backdrop-blur-md border border-slate-700 rounded-lg shadow-2xl overflow-hidden flex flex-col max-h-[calc(100vh-2rem)]">
            <div className="p-4 border-b border-slate-700 flex justify-between items-start">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <Badge className="bg-blue-500/20 text-blue-400 border-blue-500/30 hover:bg-blue-500/30">{selectedNode.metaType || selectedNode.type}</Badge>
                  {selectedNode.kind && <Badge variant="outline" className="text-slate-300 border-slate-600">{selectedNode.kind}</Badge>}
                </div>
                <h2 className="text-lg font-bold text-slate-100 break-all">{selectedNode.name || selectedNode.id}</h2>
              </div>
              <button onClick={() => setSelectedNode(null)} className="text-slate-400 hover:text-slate-200">
                &times;
              </button>
            </div>
            
            <ScrollArea className="flex-1 p-4">
              <div className="space-y-4">
                <div>
                  <div className="text-xs text-slate-500 uppercase font-semibold mb-1">File</div>
                  <div className="text-sm text-slate-300 font-mono break-all">{selectedNode.file}</div>
                  {selectedNode.line && <div className="text-xs text-slate-400 mt-1">Line: {selectedNode.line}</div>}
                </div>
                
                {selectedNode.rationales && selectedNode.rationales.length > 0 && (
                  <div>
                    <div className="text-xs text-slate-500 uppercase font-semibold mb-2">Rationales</div>
                    <div className="space-y-2">
                      {selectedNode.rationales.map((r: any, i: number) => (
                        <div key={i} className="bg-slate-800 p-3 rounded border border-slate-700">
                          <Badge variant="secondary" className={
                            r.type === 'WHY' ? 'bg-blue-500/20 text-blue-400' :
                            r.type === 'HACK' ? 'bg-red-500/20 text-red-400' :
                            'bg-amber-500/20 text-amber-400'
                          }>{r.type}</Badge>
                          <p className="text-sm text-slate-300 mt-2">{r.text}</p>
                          <div className="text-xs text-slate-500 mt-2 text-right">Line {r.line}</div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </ScrollArea>
          </div>
        )}
      </div>
    </div>
  );
}
