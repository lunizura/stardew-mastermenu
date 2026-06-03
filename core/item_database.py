"""
Stardew Valley MasterMenu - 1.6 Item Catalog Database
Comprehensive database of items, tools, weapons, books, and 1.6 additions
with qualified item IDs and category tags for the Item Spawner.
"""

from typing import List, Dict, Optional

# Structured item record: (Name, QualifiedID, Category, Description)
ITEMS_MASTER: List[Dict[str, str]] = [
    # --- RARE, GEMS & MINERALS ---
    {"name": "Prismatic Shard", "id": "(O)74", "cat": "Minerals", "desc": "A very rare and powerful substance with rainbow sheen."},
    {"name": "Diamond", "id": "(O)72", "cat": "Minerals", "desc": "A rare and valuable gem."},
    {"name": "Star Shard", "id": "(O)578", "cat": "Minerals", "desc": "A mysterious glowing shard from a shooting star."},
    {"name": "Cinder Shard", "id": "(O)848", "cat": "Minerals", "desc": "A glowing gem found in the Ginger Island volcano."},
    {"name": "Dragon Tooth", "id": "(O)852", "cat": "Minerals", "desc": "An ancient tooth said to come from a dragon."},
    {"name": "Emerald", "id": "(O)60", "cat": "Minerals", "desc": "A brilliant green gemstone."},
    {"name": "Ruby", "id": "(O)64", "cat": "Minerals", "desc": "A precious stone that is sought after for its rich red color."},
    {"name": "Amethyst", "id": "(O)66", "cat": "Minerals", "desc": "A purple variant of quartz."},
    {"name": "Jade", "id": "(O)70", "cat": "Minerals", "desc": "A pale green ornamental stone."},
    {"name": "Tigerseye", "id": "(O)562", "cat": "Minerals", "desc": "A mineral with golden and brown stripes."},

    # --- BASIC RESOURCES ---
    {"name": "Iridium Ore", "id": "(O)386", "cat": "Resources", "desc": "An exotic ore with many curious properties."},
    {"name": "Iridium Bar", "id": "(O)337", "cat": "Resources", "desc": "A bar of pure forged iridium."},
    {"name": "Gold Bar", "id": "(O)336", "cat": "Resources", "desc": "A bar of pure gold."},
    {"name": "Iron Bar", "id": "(O)335", "cat": "Resources", "desc": "A bar of pure iron."},
    {"name": "Copper Bar", "id": "(O)334", "cat": "Resources", "desc": "A bar of pure copper."},
    {"name": "Radioactive Bar", "id": "(O)910", "cat": "Resources", "desc": "Extremely dangerous and radioactive metal."},
    {"name": "Battery Pack", "id": "(O)787", "cat": "Resources", "desc": "It is filled with useful energy from lightning."},
    {"name": "Hardwood", "id": "(O)709", "cat": "Resources", "desc": "A special kind of wood with superior strength."},
    {"name": "Coal", "id": "(O)382", "cat": "Resources", "desc": "A combustible black rock useful for fuel."},
    {"name": "Refined Quartz", "id": "(O)338", "cat": "Resources", "desc": "A purified form of quartz."},
    {"name": "Moss", "id": "(O)Moss", "cat": "Resources", "desc": "Clump of fresh green moss from 1.6 trees."},
    {"name": "Mystic Tree Seed", "id": "(O)MysticTreeSeed", "cat": "Resources", "desc": "A mysterious seed that grows into a Mystic Tree."},

    # --- CROPS & SEEDS ---
    {"name": "Starfruit", "id": "(O)268", "cat": "Crops", "desc": "An extremely juicy fruit that grows in hot, humid weather."},
    {"name": "Ancient Fruit", "id": "(O)454", "cat": "Crops", "desc": "It has flourished through the ages from dormant seeds."},
    {"name": "Sweet Gem Berry", "id": "(O)417", "cat": "Crops", "desc": "It is not a fruit or vegetable, but something uniquely sweet."},
    {"name": "Strawberry", "id": "(O)400", "cat": "Crops", "desc": "A sweet, juicy favorite with an enticing red color."},
    {"name": "Blueberry", "id": "(O)258", "cat": "Crops", "desc": "A popular berry reported to have many health benefits."},
    {"name": "Carrot", "id": "(O)Carrot", "cat": "Crops", "desc": "A fast-growing crunchy root vegetable (1.6)."},
    {"name": "Summer Squash", "id": "(O)SummerSquash", "cat": "Crops", "desc": "A curved yellow summer gourd (1.6)."},
    {"name": "Broccoli", "id": "(O)Broccoli", "cat": "Crops", "desc": "A hearty green head vegetable (1.6)."},
    {"name": "Powdermelon", "id": "(O)Powdermelon", "cat": "Crops", "desc": "A frosty winter melon that grows in the snow (1.6)."},
    {"name": "Pumpkin", "id": "(O)276", "cat": "Crops", "desc": "A fall favorite, grown for its crunchy seeds and carving."},
    {"name": "Rare Seed", "id": "(O)347", "cat": "Crops", "desc": "Sow in fall. Takes all season to produce a Sweet Gem Berry."},
    {"name": "Ancient Seeds", "id": "(O)499", "cat": "Crops", "desc": "Plant these in spring, summer, or fall."},

    # --- TOOLS & FARM TECH ---
    {"name": "Auto-Petter", "id": "(BC)272", "cat": "Tools & Farm", "desc": "Patented Joja technology that automatically pets animals daily."},
    {"name": "Iridium Sprinkler", "id": "(BC)645", "cat": "Tools & Farm", "desc": "Waters the 24 adjacent tiles every morning."},
    {"name": "Return Scepter", "id": "(T)ReturnScepter", "cat": "Tools & Farm", "desc": "Instantly teleports you right to your front door."},
    {"name": "Iridium Scythe", "id": "(W)66", "cat": "Tools & Farm", "desc": "Harvests any crop and collects extra hay (1.6)."},
    {"name": "Golden Scythe", "id": "(W)60", "cat": "Tools & Farm", "desc": "More effective than a standard scythe."},
    {"name": "Iridium Rod", "id": "(T)IridiumRod", "cat": "Tools & Farm", "desc": "Can cast bait and tackle simultaneously."},
    {"name": "Advanced Iridium Rod", "id": "(T)AdvancedIridiumRod", "cat": "Tools & Farm", "desc": "Allows equipping two bobbers at once (1.6)."},
    {"name": "Deluxe Speed-Gro", "id": "(O)466", "cat": "Tools & Farm", "desc": "Stimulates leaf growth. Guaranteed 25% faster harvest."},

    # --- WEAPONS & COMBAT ---
    {"name": "Infinity Blade", "id": "(W)62", "cat": "Combat", "desc": "The true form of the Galaxy Sword, forged in the volcano."},
    {"name": "Galaxy Sword", "id": "(W)4", "cat": "Combat", "desc": "It is unlike anything you have ever seen."},
    {"name": "Infinity Gavel", "id": "(W)63", "cat": "Combat", "desc": "The ultimate volcanic hammer with tremendous crushing power."},
    {"name": "Infinity Dagger", "id": "(W)64", "cat": "Combat", "desc": "Extremely swift and precise legendary dagger."},
    {"name": "Master Slingshot", "id": "(W)33", "cat": "Combat", "desc": "Requires rocks, ore, or explosive ammo to fire."},
    {"name": "Iridium Band", "id": "(O)527", "cat": "Combat", "desc": "Glows, attracts items, and increases attack damage by 10%."},
    {"name": "Napalm Ring", "id": "(O)811", "cat": "Combat", "desc": "Defeated monsters explode, breaking nearby rocks."},
    {"name": "Lucky Ring", "id": "(O)859", "cat": "Combat", "desc": "Permanently increases daily luck by 1."},

    # --- FOOD & BUFFS ---
    {"name": "Stardrop", "id": "(O)434", "cat": "Food & Buffs", "desc": "A mysterious fruit that permanently increases maximum energy."},
    {"name": "Magic Rock Candy", "id": "(O)279", "cat": "Food & Buffs", "desc": "Bestows massive boosts to Mining, Luck, Speed, Defense, and Attack."},
    {"name": "Lucky Lunch", "id": "(O)242", "cat": "Food & Buffs", "desc": "A special lunch that gives a +3 boost to Luck."},
    {"name": "Spicy Eel", "id": "(O)226", "cat": "Food & Buffs", "desc": "It is spicy! Boosts Speed (+1) and Luck (+1)."},
    {"name": "Seafoam Pudding", "id": "(O)265", "cat": "Food & Buffs", "desc": "Provides a massive +4 Fishing level boost."},
    {"name": "Triple Shot Espresso", "id": "(O)253", "cat": "Food & Buffs", "desc": "Provides a long-lasting speed boost."},
    {"name": "Complete Breakfast", "id": "(O)201", "cat": "Food & Buffs", "desc": "You'll be ready to take on the world! +50 Max Energy, +2 Farming."},

    # --- 1.6 BOOKS & POWERS ---
    {"name": "Book of Stars", "id": "(O)Book_Stars", "cat": "1.6 Specials", "desc": "Grants high experience across all 5 skills simultaneously."},
    {"name": "Price Catalogue", "id": "(O)Book_PriceCatalogue", "cat": "1.6 Specials", "desc": "Enables viewing the sell price of all items anywhere."},
    {"name": "Monster Compendium", "id": "(O)Book_Monsters", "cat": "1.6 Specials", "desc": "Monsters have a permanent chance to drop double loot."},
    {"name": "Treasure Appraisal Guide", "id": "(O)Book_Artifact", "cat": "1.6 Specials", "desc": "All discovered artifacts sell for 3x their normal price."},
    {"name": "Woodcutter's Weekly", "id": "(O)Book_Woodcutting", "cat": "1.6 Specials", "desc": "Grants permanent extra Foraging experience."},
    {"name": "Mining Monthly", "id": "(O)Book_Mining", "cat": "1.6 Specials", "desc": "Grants permanent extra Mining experience."},
    {"name": "Combat Quarterly", "id": "(O)Book_Combat", "cat": "1.6 Specials", "desc": "Grants permanent extra Combat experience."},
    {"name": "Bait And Bobber", "id": "(O)Book_Fishing", "cat": "1.6 Specials", "desc": "Grants permanent extra Fishing experience."},

    # --- 1.6 TRINKETS ---
    {"name": "Fairy Box", "id": "(TR)FairyBox", "cat": "1.6 Specials", "desc": "Summons a loyal fairy companion that heals you in battle."},
    {"name": "Frog Egg", "id": "(TR)FrogEgg", "cat": "1.6 Specials", "desc": "Summons a frog companion that devours enemy monsters."},
    {"name": "Ice Rod", "id": "(TR)IceRod", "cat": "1.6 Specials", "desc": "Periodically shoots an ice ball that freezes monsters solid."},
    {"name": "Magic Quiver", "id": "(TR)MagicQuiver", "cat": "1.6 Specials", "desc": "Periodically fires magic arrows at nearby enemies."},
    {"name": "Basilisk Paw", "id": "(TR)BasiliskPaw", "cat": "1.6 Specials", "desc": "Grants complete immunity to all negative debuffs."},
    {"name": "Golden Spur", "id": "(TR)GoldenSpur", "cat": "1.6 Specials", "desc": "Critical hits grant a temporary surge of speed."},
    {"name": "Parrot Egg", "id": "(TR)ParrotEgg", "cat": "1.6 Specials", "desc": "Summons a parrot companion that helps locate coins."}
]

CATEGORIES = ["All", "Minerals", "Resources", "Crops", "Tools & Farm", "Combat", "Food & Buffs", "1.6 Specials"]

def search_items(query: str = "", category: str = "All") -> List[Dict[str, str]]:
    """Filters the master item catalog by keyword and category."""
    query_lower = query.strip().lower()
    results = []
    for item in ITEMS_MASTER:
        if category != "All" and item["cat"] != category:
            continue
        if query_lower:
            if query_lower not in item["name"].lower() and query_lower not in item["desc"].lower():
                continue
        results.append(item)
    return results
