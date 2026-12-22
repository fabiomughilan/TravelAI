// Shapes returned by the backend /chat endpoint (see backend/app/agents/booking.py).
export interface Transport {
  type: string; provider: string; price: string; duration: string; booking_link?: string; price_note?: string;
  departure?: string; arrival?: string; return_departure?: string; return_arrival?: string; return_duration?: string;
}
export interface Hotel { name: string; rating: number; price_per_night: string; image?: string; booking_link?: string; location?: string }
export interface Activity { name: string; image?: string; price?: string; duration?: string; booking_link?: string }
export interface DayPlan {
  day: number; theme: string; morning: string[]; afternoon: string[]; evening: string[]; activities: Activity[]; image?: string | null;
}
export interface Cost { transport: number; hotel: number; activities: number; total: number; formatted_total: string; pax: number; nights: number; rooms: number }
export interface TripPackage {
  title: string; transport: Transport | null; hotel: Hotel | null; daily_plan: DayPlan[]; cost?: Cost; within_budget?: boolean | null;
}
export type Packages = Record<string, TripPackage>;
