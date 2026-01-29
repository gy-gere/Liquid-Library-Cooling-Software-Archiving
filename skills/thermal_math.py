import random
import statistics
from typing import List, Dict, Tuple

# Constants for Thermal thresholds (simulated if sensors unavailable)
TEMP_COOL_MAX = 50.0
TEMP_MODERATE_MAX = 75.0

# Ethiopian Flag Colors for UI
COLOR_GREEN = "#009A44"  # Safe / Efficient
COLOR_YELLOW = "#FEDD00" # Caution / Moderate
COLOR_RED = "#D21034"    # Danger / Inefficient

class ThermalMath:
    """
    A lightweight skill module for thermal calculations and efficiency mapping.
    Designed to be imported by the AQUA-1 dashboard.
    """

    @staticmethod
    def classify_efficiency(temperature: float) -> Dict[str, str]:
        """
        Classifies the thermal efficiency based on temperature.
        Returns a dictionary with status label and associated color.
        """
        if temperature <= TEMP_COOL_MAX:
            return {"status": "COOL (Efficient)", "color": COLOR_GREEN, "level": "safe"}
        elif temperature <= TEMP_MODERATE_MAX:
            return {"status": "MODERATE (Caution)", "color": COLOR_YELLOW, "level": "warning"}
        else:
            return {"status": "HOT (Inefficient)", "color": COLOR_RED, "level": "critical"}

    @staticmethod
    def calculate_trend(history: List[float]) -> str:
        """
        Calculates the temperature trend from a history list.
        Returns 'Rising', 'Falling', or 'Stable'.
        """
        if len(history) < 2:
            return "Stable"
        
        # Simple linear slope estimation based on last 5 points to reduce noise
        recent = history[-5:]
        if len(recent) < 2:
            return "Stable"
            
        start = recent[0]
        end = recent[-1]
        diff = end - start
        
        if diff > 1.0:
            return "Rising 🔺"
        elif diff < -1.0:
            return "Falling 🔻"
        else:
            return "Stable ➡"

    @staticmethod
    def estimate_thermal_load(cpu_percent: float) -> float:
        """
        Estimates 'Virtual Thermal Units' (VTU) based on CPU percentage.
        This is a heuristic for tracking relative heat generation potential.
        """
        # Non-linear scaling: Higher load generates disproportionately more heat
        return (cpu_percent ** 1.2) / 10.0

    @staticmethod
    def simulate_temp_reading_if_needed(current_simulated_temp: float) -> float:
        """
        Generates a realistic semi-random walk for temperature if sensors are unavailable.
        """
        delta = random.uniform(-1.5, 2.0)
        new_temp = current_simulated_temp + delta
        # Clamp to realistic bounds
        return max(30.0, min(95.0, new_temp))
