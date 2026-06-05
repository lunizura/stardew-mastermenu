"""
Stardew Valley MasterMenu - Warp Destinations & Coordinates Database
Locations and exact tile coordinates for instant player teleportation.
"""

from typing import List, Dict, Any

WARP_LOCATIONS: List[Dict[str, Any]] = [
    {"name": "Farm (Porch)", "location": "Farm", "tileX": 64, "tileY": 15, "desc": "Directly outside the farmhouse door."},
    {"name": "Farmhouse (Interior)", "location": "FarmHouse", "tileX": 9, "tileY": 9, "desc": "Inside your warm home living room."},
    {"name": "Greenhouse", "location": "Greenhouse", "tileX": 10, "tileY": 11, "desc": "Inside the climate-controlled greenhouse."},
    {"name": "Pelican Town (Center)", "location": "Town", "tileX": 35, "tileY": 55, "desc": "Town square near the fountain and notice board."},
    {"name": "Pierre's General Store", "location": "Town", "tileX": 43, "tileY": 57, "desc": "Outside Pierre's store and the clinic."},
    {"name": "The Stardrop Saloon", "location": "Town", "tileX": 42, "tileY": 70, "desc": "Directly outside Gus's cozy evening saloon."},
    {"name": "Blacksmith (Clint)", "location": "Town", "tileX": 95, "tileY": 82, "desc": "Across the river near the furnace."},
    {"name": "Museum & Library", "location": "Town", "tileX": 103, "tileY": 89, "desc": "Gunther's archaeological collection hall."},
    {"name": "The Beach (Docks)", "location": "Beach", "tileX": 49, "tileY": 11, "desc": "Near Willy's Fish Shop by the ocean waves."},
    {"name": "The Mountain (Mines)", "location": "Mountain", "tileX": 54, "tileY": 7, "desc": "Entrance to the mountain mine caverns."},
    {"name": "Robin's Carpenter Shop", "location": "Mountain", "tileX": 12, "tileY": 26, "desc": "Outside the mountain carpentry home."},
    {"name": "Cindersap Forest (Marnie)", "location": "Forest", "tileX": 73, "tileY": 15, "desc": "Near Marnie's animal ranch and pasture."},
    {"name": "Wizard's Tower", "location": "Forest", "tileX": 12, "tileY": 34, "desc": "Western border of the forest near the lake."},
    {"name": "Secret Woods", "location": "Woods", "tileX": 16, "tileY": 7, "desc": "Ancient forest clearing rich in hardwood."},
    {"name": "The Sewers", "location": "Sewer", "tileX": 16, "tileY": 11, "desc": "Krobus's subterranean domain."},
    {"name": "Calico Desert (Bus Stop)", "location": "Desert", "tileX": 18, "tileY": 28, "desc": "Next to Pam's bus and the Oasis shop."},
    {"name": "Skull Cavern Entrance", "location": "Desert", "tileX": 7, "tileY": 8, "desc": "Northwest desert cave entrance."},
    {"name": "Ginger Island (South Dock)", "location": "IslandSouth", "tileX": 21, "tileY": 43, "desc": "Where Willy's repaired boat docks."},
    {"name": "Ginger Island (Farm)", "location": "IslandWest", "tileX": 77, "tileY": 40, "desc": "Tropical island farm acreage and farmhouse."},
    {"name": "Qi's Walnut Room", "location": "IslandWest", "tileX": 8, "tileY": 21, "desc": "Mr. Qi's exclusive walnut challenge room."}
]
