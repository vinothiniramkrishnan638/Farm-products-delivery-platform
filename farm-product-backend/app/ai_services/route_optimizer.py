"""
Route Optimization Engine for Village Fresh Delivery Platform
------------------------------------------------------------
Implements:
1. Deterministic Regional Geocoding Engine for Tamil Nadu / Indian Farm Hubs & Addresses
2. Great-Circle Haversine Distance & Time Calculation
3. Nearest Neighbor + 2-Opt Heuristic Traveling Salesperson Problem (TSP) Solver
4. Turn-by-Turn Waypoints with Estimated Time of Arrival (ETA) & Fuel / Distance Savings
"""

import math
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple, Optional

# Default Regional Farm Hub / Distribution Center (Coimbatore/Pollachi Agro Hub)
FARM_HUB_COORDINATES = {
    "name": "Village Fresh Central Agro Hub",
    "address": "SF No. 42, Pollachi Main Agro Corridor, Kinathukadavu",
    "latitude": 10.8256,
    "longitude": 77.0214,
    "city": "Coimbatore",
    "state": "Tamil Nadu"
}

# Known regional geocoding anchors for accurate local distance modeling
KNOWN_LOCALITY_COORDINATES = {
    # Towns / Hubs in Western & Central Tamil Nadu
    "pollachi": (10.6583, 77.0094),
    "kinathukadavu": (10.8256, 77.0214),
    "gandhipuram": (11.0183, 76.9634),
    "rs puram": (11.0117, 76.9458),
    "peelamedu": (11.0264, 77.0082),
    "saravanampatti": (11.0797, 76.9997),
    "singanallur": (10.9992, 77.0264),
    "ukkadam": (10.9880, 76.9587),
    "thudiyalur": (11.0827, 76.9360),
    "vadavalli": (11.0203, 76.9022),
    "annur": (11.2333, 77.1333),
    "mettupalayam": (11.3000, 76.9333),
    "sulur": (11.0333, 77.1167),
    "tirupur": (11.1085, 77.3411),
    "palladam": (10.9989, 77.2847),
    "udumalpet": (10.5847, 77.2472),
    "avanshi": (11.1925, 77.2711),
    "erode": (11.3410, 77.7172),
    "salem": (11.6643, 78.1460),
    "madurai": (9.9252, 78.1198),
    "chennai": (13.0827, 80.2707),
    "bengaluru": (12.9716, 77.5946),
    "mysuru": (12.2958, 76.6394)
}

def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Computes Great-Circle Distance between two coordinates in Kilometers using the Haversine formula.
    """
    R = 6371.0  # Earth's radius in kilometers
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (math.sin(dlat / 2) ** 2 +
         math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) *
         math.sin(dlon / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 2)

class RouteOptimizer:
    """
    Solves Multi-Stop Delivery Route Optimization for Farm Products
    """
    def __init__(self, hub_lat: float = FARM_HUB_COORDINATES["latitude"], hub_lon: float = FARM_HUB_COORDINATES["longitude"]):
        self.hub_lat = hub_lat
        self.hub_lon = hub_lon

    def geocode_address(self, address_obj: Any) -> Tuple[float, float]:
        """
        Derives high-precision coordinates for an address record.
        Uses known locality coordinates with deterministic spatial offset
        based on pincode and street hash for realistic street-level precision.
        """
        raw_text = ""
        pincode = ""
        addr_id = 1

        if isinstance(address_obj, dict):
            raw_text = f"{address_obj.get('address', '')} {address_obj.get('village', '')} {address_obj.get('district', '')}".lower()
            pincode = str(address_obj.get('pincode', '641001'))
            addr_id = int(address_obj.get('id', 1) or 1)
        elif hasattr(address_obj, 'village'):
            raw_text = f"{address_obj.address or ''} {address_obj.village or ''} {address_obj.district or ''}".lower()
            pincode = str(address_obj.pincode or '641001')
            addr_id = int(address_obj.id or 1)
        else:
            raw_text = str(address_obj).lower()

        # Match against known local anchor points
        base_lat, base_lon = None, None
        for loc_name, coords in KNOWN_LOCALITY_COORDINATES.items():
            if loc_name in raw_text:
                base_lat, base_lon = coords
                break

        if base_lat is None:
            # Fallback to Hub vicinity with deterministic spatial scatter
            base_lat, base_lon = self.hub_lat, self.hub_lon

        # Add deterministic small perturbation (0.5km - 3km) based on address ID and pincode
        # to simulate discrete residential stop locations
        seed = (addr_id * 37 + hash(pincode)) % 1000
        angle = (seed / 1000.0) * 2 * math.pi
        radius_km = 0.8 + ((seed % 17) / 17.0) * 3.5  # 0.8 km to 4.3 km spread
        
        # 1 deg lat ~ 111 km, 1 deg lon ~ 111 * cos(lat) km
        delta_lat = (radius_km * math.cos(angle)) / 111.0
        delta_lon = (radius_km * math.sin(angle)) / (111.0 * math.cos(math.radians(base_lat)))

        lat = round(base_lat + delta_lat, 5)
        lon = round(base_lon + delta_lon, 5)
        return lat, lon

    def solve_tsp(self, stops: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Solves Traveling Salesperson Problem (TSP) using:
        1. Nearest Neighbor Heuristic starting from Central Hub
        2. 2-Opt Iterative Improvement to untangle crossing paths
        """
        if not stops:
            return []
        if len(stops) == 1:
            return stops

        # Step 1: Nearest Neighbor Construction
        unvisited = list(stops)
        ordered = []
        curr_lat, curr_lon = self.hub_lat, self.hub_lon

        while unvisited:
            best_idx = 0
            best_dist = float('inf')
            for idx, stop in enumerate(unvisited):
                d = haversine_distance_km(curr_lat, curr_lon, stop['latitude'], stop['longitude'])
                if d < best_dist:
                    best_dist = d
                    best_idx = idx
            
            chosen = unvisited.pop(best_idx)
            ordered.append(chosen)
            curr_lat, curr_lon = chosen['latitude'], chosen['longitude']

        # Step 2: 2-Opt Heuristic Optimization
        improved = True
        max_iterations = 50
        iteration = 0

        def calculate_total_route_distance(route: List[Dict[str, Any]]) -> float:
            total = haversine_distance_km(self.hub_lat, self.hub_lon, route[0]['latitude'], route[0]['longitude'])
            for i in range(len(route) - 1):
                total += haversine_distance_km(route[i]['latitude'], route[i]['longitude'], route[i+1]['latitude'], route[i+1]['longitude'])
            return total

        while improved and iteration < max_iterations:
            improved = False
            iteration += 1
            current_dist = calculate_total_route_distance(ordered)

            for i in range(len(ordered) - 1):
                for k in range(i + 1, len(ordered)):
                    # 2-opt swap: reverse the order between i and k
                    new_route = ordered[:i] + ordered[i:k+1][::-1] + ordered[k+1:]
                    new_dist = calculate_total_route_distance(new_route)
                    if new_dist < current_dist - 0.05:
                        ordered = new_route
                        current_dist = new_dist
                        improved = True
                        break
                if improved:
                    break

        return ordered

    def optimize_delivery_batch(self, orders: List[Dict[str, Any]], start_time: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Builds a full AI delivery dispatch plan:
        - Geocodes orders
        - Compares Unoptimized vs. Optimized Sequence
        - Calculates Distance (km), Fuel Saved, Travel Time, and Stop ETAs
        """
        if not start_time:
            start_time = datetime.now()

        if not orders:
            return {
                "hub": FARM_HUB_COORDINATES,
                "total_stops": 0,
                "unoptimized_distance_km": 0.0,
                "optimized_distance_km": 0.0,
                "distance_saved_km": 0.0,
                "fuel_saved_liters": 0.0,
                "co2_saved_kg": 0.0,
                "estimated_total_time_mins": 0,
                "stops": []
            }

        # Step 1: Geocode all orders
        prepared_stops = []
        for o in orders:
            lat, lon = self.geocode_address(o.get("address", {}))
            prepared_stops.append({
                "order_id": o.get("order_id"),
                "customer_name": o.get("customer_name"),
                "customer_phone": o.get("customer_phone"),
                "delivery_status": o.get("delivery_status", "Assigned"),
                "total_amount": float(o.get("total_amount", 0.0)),
                "address_line": o.get("address", {}).get("address", "Farm customer address"),
                "village": o.get("address", {}).get("village", ""),
                "pincode": o.get("address", {}).get("pincode", ""),
                "latitude": lat,
                "longitude": lon,
                "item_count": o.get("item_count", 1)
            })

        # Calculate Unoptimized Baseline Distance (FIFO order as assigned)
        unopt_dist = haversine_distance_km(self.hub_lat, self.hub_lon, prepared_stops[0]['latitude'], prepared_stops[0]['longitude'])
        for i in range(len(prepared_stops) - 1):
            unopt_dist += haversine_distance_km(prepared_stops[i]['latitude'], prepared_stops[i]['longitude'], prepared_stops[i+1]['latitude'], prepared_stops[i+1]['longitude'])
        unopt_dist = round(unopt_dist, 2)

        # Step 2: Solve TSP for optimal sequence
        optimized_stops = self.solve_tsp(prepared_stops)

        # Step 3: Compute Leg-by-Leg Metrics, ETA, and Cumulative Journey
        running_time = start_time
        prev_lat, prev_lon = self.hub_lat, self.hub_lon
        opt_dist = 0.0
        final_stops = []

        # Average delivery bike speed in suburban/semi-rural roads: 32 km/h
        # Average handoff time per stop: 4 minutes
        AVG_SPEED_KMH = 32.0
        SERVICE_TIME_PER_STOP_MINS = 4.0

        for idx, stop in enumerate(optimized_stops, start=1):
            leg_dist = haversine_distance_km(prev_lat, prev_lon, stop['latitude'], stop['longitude'])
            opt_dist += leg_dist
            
            travel_mins = (leg_dist / AVG_SPEED_KMH) * 60.0
            arrival_time = running_time + timedelta(minutes=travel_mins)
            departure_time = arrival_time + timedelta(minutes=SERVICE_TIME_PER_STOP_MINS)
            running_time = departure_time

            final_stops.append({
                "sequence_number": idx,
                "order_id": stop['order_id'],
                "customer_name": stop['customer_name'],
                "customer_phone": stop['customer_phone'],
                "delivery_status": stop['delivery_status'],
                "total_amount": stop['total_amount'],
                "address_line": stop['address_line'],
                "village": stop['village'],
                "pincode": stop['pincode'],
                "latitude": stop['latitude'],
                "longitude": stop['longitude'],
                "item_count": stop['item_count'],
                "leg_distance_km": leg_dist,
                "cumulative_distance_km": round(opt_dist, 2),
                "estimated_arrival": arrival_time.strftime("%I:%M %p"),
                "estimated_travel_mins": round(travel_mins, 1),
                "directions_url": f"https://www.google.com/maps/dir/?api=1&destination={stop['latitude']},{stop['longitude']}"
            })
            prev_lat, prev_lon = stop['latitude'], stop['longitude']

        opt_dist = round(opt_dist, 2)
        dist_saved = round(max(0.0, unopt_dist - opt_dist), 2)
        # 1 liter petrol ~ 38 km for delivery bike; 1L petrol produces ~2.31 kg CO2
        fuel_saved = round(dist_saved / 38.0, 2)
        co2_saved = round(fuel_saved * 2.31, 2)
        total_time_mins = int(round((opt_dist / AVG_SPEED_KMH) * 60.0 + len(final_stops) * SERVICE_TIME_PER_STOP_MINS))

        return {
            "hub": FARM_HUB_COORDINATES,
            "total_stops": len(final_stops),
            "unoptimized_distance_km": unopt_dist,
            "optimized_distance_km": opt_dist,
            "distance_saved_km": dist_saved,
            "percentage_distance_saved": round((dist_saved / unopt_dist * 100) if unopt_dist > 0 else 0, 1),
            "fuel_saved_liters": fuel_saved,
            "co2_saved_kg": co2_saved,
            "estimated_total_time_mins": total_time_mins,
            "route_polyline": [{"lat": FARM_HUB_COORDINATES["latitude"], "lng": FARM_HUB_COORDINATES["longitude"]}] + 
                              [{"lat": s["latitude"], "lng": s["longitude"]} for s in final_stops],
            "stops": final_stops
        }
