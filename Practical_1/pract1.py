class SmartGardenAgent:
    """A simple Goal-Based Agent that waters dry zones until all zones reach the goal state."""

    def __init__(self, goal_state="Moist"):
        self.goal_state = goal_state

    def perceive(self, zone, status):
        return (zone, status)

    def act(self, percept):
        zone, status = percept
        if status == "Dry":
            return f"WATER_{zone}"
        return "NO_OP"

    def run(self, garden_zones):
        print(f"Initial Garden State: {garden_zones}")
        print(f"Target Goal: All zones '{self.goal_state}'\n")

        for zone in list(garden_zones.keys()):
            percept = self.perceive(zone, garden_zones[zone])
            action = self.act(percept)

            print(f"Percept: Zone {zone} is {garden_zones[zone]} -> Action: {action}")
            if action.startswith("WATER"):
                garden_zones[zone] = self.goal_state
                print(f"   [Status Update] Zone {zone} is now {self.goal_state}.\n")
            else:
                print(f"   [Status Update] Zone {zone} already meets goal.\n")

        if all(state == self.goal_state for state in garden_zones.values()):
            print("Goal Achieved! Final Garden State:", garden_zones)


if __name__ == "__main__":
    # Toy environment: dictionary mapping garden zones to moisture levels
    environment = {
        "A": "Moist",
        "B": "Dry",
        "C": "Dry",
        "D": "Moist",
        "E": "Dry"
    }

    agent = SmartGardenAgent(goal_state="Moist")
    agent.run(environment)