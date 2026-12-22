import dagre from 'dagre';
import type { Edge, Node } from 'reactflow';
import type { TripPackage } from './types';

// Approximate rendered heights per node type, so the vertical layout does not overlap.
const HEIGHT: Record<string, number> = { trip: 110, transport: 190, hotel: 300, day: 560 };

function layout(nodes: Node[], edges: Edge[]) {
  const g = new dagre.graphlib.Graph();
  g.setDefaultEdgeLabel(() => ({}));
  g.setGraph({ rankdir: 'TB', ranksep: 60, nodesep: 40 });
  const w = 400;
  nodes.forEach((n) => g.setNode(n.id, { width: w, height: HEIGHT[n.type ?? ''] ?? 220 }));
  edges.forEach((e) => g.setEdge(e.source, e.target));
  dagre.layout(g);
  return nodes.map((n) => {
    const p = g.node(n.id);
    return { ...n, position: { x: p.x - w / 2, y: p.y - (HEIGHT[n.type ?? ''] ?? 220) / 2 } };
  });
}

/** Turns a trip package into React Flow nodes and edges: start -> transport -> hotel -> day 1 -> day 2 ... */
export function buildGraph(pkg: TripPackage): { nodes: Node[]; edges: Edge[] } {
  const nodes: Node[] = [{ id: 'start', type: 'trip', data: { label: pkg.title || 'Trip', description: pkg.cost ? `Total ${pkg.cost.formatted_total}` : 'Itinerary' }, position: { x: 0, y: 0 } }];
  const edges: Edge[] = [];
  let prev = 'start';
  const link = (id: string) => { edges.push({ id: `e-${prev}-${id}`, source: prev, target: id }); prev = id; };

  const t = pkg.transport;
  if (t) {
    nodes.push({ id: 'transport', type: 'transport', position: { x: 0, y: 0 }, data: {
      label: `Transport: ${t.type}`, description: `${t.provider} (${t.price})`, type: t.type, price: t.price, duration: t.duration,
      return_departure: t.return_departure, return_arrival: t.return_arrival, return_duration: t.return_duration } });
    link('transport');
  }
  const h = pkg.hotel;
  if (h) {
    nodes.push({ id: 'hotel', type: 'hotel', position: { x: 0, y: 0 }, data: {
      label: h.name, description: `${h.rating} stars`, rating: h.rating, price: h.price_per_night, image: h.image } });
    link('hotel');
  }
  for (const day of pkg.daily_plan ?? []) {
    const id = `day-${day.day}`;
    nodes.push({ id, type: 'day', position: { x: 0, y: 0 }, data: {
      label: `Day ${day.day}: ${day.theme}`, description: day.theme, activities: day.activities.map((a) => a.name),
      morning: day.morning, afternoon: day.afternoon, evening: day.evening, image: day.image } });
    link(id);
  }
  return { nodes: layout(nodes, edges), edges };
}
