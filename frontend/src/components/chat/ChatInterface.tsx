"use client";

import { Send, Bot, User } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { useChatStore } from "@/lib/store";
import { cn } from "@/lib/utils";
import { sendMessage } from "@/lib/api";
import { useEffect, useRef, useState } from "react";

import dagre from 'dagre';



const getLayoutedElements = (nodes: any[], edges: any[]) => {
  const dagreGraph = new dagre.graphlib.Graph();
  dagreGraph.setDefaultEdgeLabel(() => ({}));

  const nodeWidth = 400;
  const nodeHeight = 200; // Approximate height

  dagreGraph.setGraph({ rankdir: 'LR' });

  nodes.forEach((node) => {
    dagreGraph.setNode(node.id, { width: nodeWidth, height: nodeHeight });
  });

  edges.forEach((edge) => {
    dagreGraph.setEdge(edge.source, edge.target);
  });

  dagre.layout(dagreGraph);

  const layoutedNodes = nodes.map((node) => {
    const nodeWithPosition = dagreGraph.node(node.id);
    return {
      ...node,
      position: {
        x: nodeWithPosition.x - nodeWidth / 2,
        y: nodeWithPosition.y - nodeHeight / 2,
      },
    };
  });

  return { nodes: layoutedNodes, edges };
};



export function ChatInterface() {
  const { messages, input, setInput, addMessage, isLoading, setLoading, setGraph } = useChatStore();
  const scrollRef = useRef<HTMLDivElement>(null);
  
  const [packages, setPackages] = useState<any>(null);
  const [selectedPackage, setSelectedPackage] = useState<string>('standard');

  // Auto-scroll to bottom
  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollIntoView({ behavior: "smooth" });
    }
  }, [messages]);

  // Update graph when package selection changes
  useEffect(() => {
    if (packages && packages[selectedPackage]) {
        renderGraph(packages[selectedPackage]);
    }
  }, [selectedPackage, packages]);

  const renderGraph = (itinerary: any) => {
    if (!itinerary) return;
    
    const rawNodes: any[] = [];
    const rawEdges: any[] = [];

    // Start Node
    rawNodes.push({
        id: 'start',
        type: 'trip',
        data: { label: itinerary.title || 'Trip Start', description: 'Itinerary Generated' },
        position: { x: 0, y: 0 }
    });

    // Transport Node
    if (itinerary.transport) {
        rawNodes.push({
            id: 'transport',
            type: 'transport',
            data: { 
                label: `Transport: ${itinerary.transport.type}`, 
                description: `${itinerary.transport.provider} (${itinerary.transport.price})`,
                type: itinerary.transport.type,
                price: itinerary.transport.price,
                duration: itinerary.transport.duration,
                return_departure: itinerary.transport.return_departure,
                return_arrival: itinerary.transport.return_arrival,
                return_duration: itinerary.transport.return_duration
            },
            position: { x: 0, y: 0 }
        });
        rawEdges.push({ id: 'e-start-transport', source: 'start', target: 'transport' });
    }

    // Hotel Node
    if (itinerary.hotel) {
        rawNodes.push({
            id: 'hotel',
            type: 'hotel',
            data: { 
                label: itinerary.hotel.name, 
                description: `${itinerary.hotel.rating} stars`,
                rating: itinerary.hotel.rating,
                price: itinerary.hotel.price_per_night,
                image: itinerary.hotel.image
            },
            position: { x: 0, y: 0 }
        });
        if (itinerary.transport) {
            rawEdges.push({ id: 'e-transport-hotel', source: 'transport', target: 'hotel' });
        } else {
            rawEdges.push({ id: 'e-start-hotel', source: 'start', target: 'hotel' });
        }
    }

    // Daily Activities
    let previousNodeId = 'hotel';
    if (itinerary.daily_plan) {
        itinerary.daily_plan.forEach((day: any, index: number) => {
            const dayId = `day-${day.day}`;
            rawNodes.push({
                id: dayId,
                type: 'day',
                data: { 
                    label: `Day ${day.day}: ${day.theme}`, 
                    description: day.theme,
                    activities: day.activities.map((a: any) => a.name),
                    morning: day.morning,
                    afternoon: day.afternoon,
                    evening: day.evening,
                    image: day.image
                },
                position: { x: 0, y: 0 }
            });
            rawEdges.push({ id: `e-${previousNodeId}-${dayId}`, source: previousNodeId, target: dayId });
            previousNodeId = dayId;
        });
    }

    const { nodes: layoutedNodes, edges: layoutedEdges } = getLayoutedElements(rawNodes, rawEdges);
    setGraph(layoutedNodes, layoutedEdges);
  };

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMessage = {
      id: Date.now().toString(),
      role: 'user' as const,
      content: input,
    };

    addMessage(userMessage);
    setInput('');
    setLoading(true);

    try {
      const data = await sendMessage(input);
      
      const aiMessage = {
        id: (Date.now() + 1).toString(),
        role: 'ai' as const,
        content: data.response,
      };
      addMessage(aiMessage);

      // Handle packages
      if (data.state?.packages) {
        setPackages(data.state.packages);
        setSelectedPackage('standard'); // Default
        // Render standard package immediately
        renderGraph(data.state.packages['standard']);
      } else if (data.state?.final_itinerary) {
         // Fallback for non-package responses
         renderGraph(data.state.final_itinerary);
      }

    } catch (error) {
      console.error(error);
      addMessage({
        id: (Date.now() + 1).toString(),
        role: 'ai',
        content: "Sorry, I encountered an error communicating with the server.",
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-full relative bg-white/5 backdrop-blur-sm border-r border-white/10">
      {/* Header */}
      <div className="p-6 border-b border-white/10 flex flex-col gap-4 bg-white/5 backdrop-blur-md">
        <div className="flex items-center gap-3">
            <div className="h-10 w-10 rounded-full bg-gradient-to-br from-primary to-purple-600 flex items-center justify-center shadow-lg shadow-primary/20">
            <Bot className="h-6 w-6 text-white" />
            </div>
            <div>
            <h2 className="font-semibold text-lg text-foreground">Trip Assistant</h2>
            <p className="text-xs text-muted-foreground">AI Travel Specialist</p>
            </div>
        </div>
        
        {/* Package Selector */}
        {packages && (
            <div className="flex p-1 bg-black/20 rounded-lg backdrop-blur-sm border border-white/5">
                {['budget', 'standard', 'premium'].map((pkg) => (
                    <button
                        key={pkg}
                        onClick={() => setSelectedPackage(pkg)}
                        className={cn(
                            "flex-1 px-3 py-1.5 text-xs font-medium rounded-md transition-all capitalize",
                            selectedPackage === pkg 
                                ? "bg-primary text-white shadow-lg shadow-primary/20" 
                                : "text-gray-400 hover:text-white hover:bg-white/5"
                        )}
                    >
                        {pkg}
                    </button>
                ))}
            </div>
        )}
      </div>

      {/* Messages */}
      <ScrollArea className="flex-1 p-6">
        <div className="space-y-6 pb-4">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={cn(
                "flex w-full gap-3",
                msg.role === "user" ? "flex-row-reverse" : "flex-row"
              )}
            >
              <div className={cn(
                "h-8 w-8 rounded-full flex items-center justify-center shrink-0",
                msg.role === "user" ? "bg-primary/20" : "bg-white/10"
              )}>
                {msg.role === "user" ? <User className="h-4 w-4" /> : <Bot className="h-4 w-4" />}
              </div>
              
              <div
                className={cn(
                  "relative px-5 py-3 text-sm shadow-md max-w-[80%]",
                  msg.role === "user"
                    ? "bg-gradient-to-br from-primary to-purple-600 text-white rounded-2xl rounded-tr-sm"
                    : "bg-white/80 dark:bg-white/10 backdrop-blur-md text-foreground border border-white/20 rounded-2xl rounded-tl-sm"
                )}
              >
                {msg.content}
              </div>
            </div>
          ))}
          
          {isLoading && (
             <div className="flex w-full gap-3">
               <div className="h-8 w-8 rounded-full bg-white/10 flex items-center justify-center shrink-0">
                 <Bot className="h-4 w-4" />
               </div>
               <div className="bg-white/5 backdrop-blur-md px-5 py-3 rounded-2xl rounded-tl-sm border border-white/10">
                 <div className="flex gap-1">
                   <span className="w-2 h-2 bg-primary/50 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                   <span className="w-2 h-2 bg-primary/50 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                   <span className="w-2 h-2 bg-primary/50 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                 </div>
               </div>
             </div>
          )}
          <div ref={scrollRef} />
        </div>
      </ScrollArea>

      {/* Input Area */}
      <div className="p-6 bg-gradient-to-t from-background/80 to-transparent backdrop-blur-sm">
        <form
          onSubmit={(e) => {
            e.preventDefault();
            handleSend();
          }}
          className="relative flex items-center"
        >
          <Input
            placeholder="Describe your dream trip..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            disabled={isLoading}
            className="pr-12 h-14 rounded-full bg-white/10 border-white/20 backdrop-blur-md shadow-inner focus-visible:ring-primary/50 text-base px-6"
          />
          <Button 
            type="submit" 
            size="icon" 
            disabled={isLoading || !input.trim()}
            className="absolute right-2 h-10 w-10 rounded-full bg-primary hover:bg-primary/90 shadow-lg shadow-primary/25 transition-all hover:scale-105"
          >
            <Send className="h-4 w-4" />
            <span className="sr-only">Send</span>
          </Button>
        </form>
      </div>
    </div>
  );
}
