"use client";

import { useCallback, useEffect, useMemo } from "react";
import ReactFlow, {
  Background, BackgroundVariant, Connection, Controls, Edge, MiniMap, NodeTypes, addEdge, useEdgesState, useNodesState,
} from "reactflow";
import "reactflow/dist/style.css";
import { buildGraph } from "@/lib/graph";
import { useChatStore } from "@/lib/store";
import { DayPlanCard } from "./nodes/DayPlanCard";
import { HotelCard } from "./nodes/HotelCard";
import { RichTripNode } from "./nodes/RichTripNode";
import { TransportCard } from "./nodes/TransportCard";
import { TripNode } from "./nodes/TripNode";

const nodeTypes: NodeTypes = { trip: TripNode, richTrip: RichTripNode, transport: TransportCard, hotel: HotelCard, day: DayPlanCard };

const NODE_COLORS: Record<string, string> = { transport: "#0E7C86", hotel: "#FFB703", day: "#FF6B57" };

export function TripCanvas() {
  const { packages, selectedPackage } = useChatStore();
  const graph = useMemo(() => (packages?.[selectedPackage] ? buildGraph(packages[selectedPackage]) : null), [packages, selectedPackage]);
  const [nodes, setNodes, onNodesChange] = useNodesState(graph?.nodes ?? []);
  const [edges, setEdges, onEdgesChange] = useEdgesState(graph?.edges ?? []);

  useEffect(() => {
    if (graph) { setNodes(graph.nodes); setEdges(graph.edges); }
  }, [graph, setNodes, setEdges]);

  const onConnect = useCallback((p: Connection | Edge) => setEdges((e) => addEdge(p, e)), [setEdges]);

  return (
    <div className="@container h-full w-full">
      <ReactFlow
        key={`${selectedPackage}-${graph?.nodes.length ?? 0}`}
        nodes={nodes} edges={edges} onNodesChange={onNodesChange} onEdgesChange={onEdgesChange} onConnect={onConnect}
        nodeTypes={nodeTypes} minZoom={0.2} fitView
        fitViewOptions={{ nodes: graph?.nodes.slice(0, 3).map((n) => ({ id: n.id })), padding: 0.1, maxZoom: 1 }}
        defaultEdgeOptions={{ type: "smoothstep", animated: true, style: { stroke: "#0E7C86", strokeWidth: 2 } }}
      >
        <Background color="#C9B79C" gap={22} size={1.2} variant={BackgroundVariant.Dots} />
        <Controls className="overflow-hidden rounded-xl border border-border shadow-md" showInteractive={false} />
        <MiniMap className="!hidden overflow-hidden rounded-xl border border-border shadow-md @3xl:!block" style={{ width: 150, height: 100 }} maskColor="rgba(255,248,239,0.7)"
          nodeColor={(n) => NODE_COLORS[n.type ?? ""] ?? "#12313A"} />
      </ReactFlow>
    </div>
  );
}
