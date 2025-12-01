"use client";

import { useCallback, useEffect } from 'react';
import ReactFlow, {
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
  addEdge,
  Connection,
  Edge,
  NodeTypes,
  BackgroundVariant,
} from 'reactflow';
import 'reactflow/dist/style.css';
import { TripNode } from './nodes/TripNode';
import { RichTripNode } from './nodes/RichTripNode';
import { TransportCard } from './nodes/TransportCard';
import { HotelCard } from './nodes/HotelCard';
import { DayPlanCard } from './nodes/DayPlanCard';
import { useChatStore } from '@/lib/store';

const nodeTypes: NodeTypes = {
  trip: TripNode,
  richTrip: RichTripNode,
  transport: TransportCard,
  hotel: HotelCard,
  day: DayPlanCard,
};

const initialNodes = [
  {
    id: '1',
    type: 'richTrip',
    position: { x: 250, y: 50 },
    data: { label: 'Start Planning', description: 'Tell me where you want to go!' },
  },
];

export function TripCanvas() {
  const { nodes, edges, setGraph } = useChatStore();
  
  const [localNodes, setLocalNodes, onNodesChange] = useNodesState(initialNodes);
  const [localEdges, setLocalEdges, onEdgesChange] = useEdgesState([]);

  // Sync store to local state when store updates
  useEffect(() => {
    if (nodes.length > 0) {
        setLocalNodes(nodes);
        setLocalEdges(edges);
    }
  }, [nodes, edges, setLocalNodes, setLocalEdges]);

  const onConnect = useCallback(
    (params: Connection | Edge) => setLocalEdges((eds) => addEdge(params, eds)),
    [setLocalEdges]
  );

  return (
    <div className="h-full w-full bg-transparent">
      <ReactFlow
        nodes={localNodes}
        edges={localEdges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        nodeTypes={nodeTypes}
        defaultEdgeOptions={{ type: 'smoothstep', animated: true, style: { stroke: '#6366f1', strokeWidth: 2 } }}
        fitView
        className="bg-transparent"
      >
        <Background color="#444" gap={20} size={1} variant={BackgroundVariant.Dots} className="opacity-40" />
        <Controls className="glass-panel border-white/10 text-white fill-white" />
        <MiniMap 
            className="glass-panel border-white/10 rounded-lg overflow-hidden" 
            maskColor="rgba(0, 0, 0, 0.6)"
            nodeColor={(n) => {
                if (n.type === 'transport') return '#3b82f6';
                if (n.type === 'hotel') return '#eab308';
                if (n.type === 'day') return '#10b981';
                return '#fff';
            }}
        />
      </ReactFlow>
    </div>
  );
}
