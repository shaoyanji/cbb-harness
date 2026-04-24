#!/usr/bin/env python3
"""
Chinese Black Box (CBB) Agentic Harness – Core Engine
Inspired by Theodorou & Fleckenstein, J Acupunct Res 2019
"""

import json
import random
import math
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple

# ─── Knowledge Base ───────────────────────────────────────────────────────────

AGENTS_4_DIVISIONS = {
    "spring": {"agent": "wind", "element": "wood", "orbis": "liver",   "conduit": "foot_jueyin"},
    "summer": {"agent": "heat", "element": "fire", "orbis": "heart",   "conduit": "hand_shaoyin"},
    "late_summer": {"agent": "dampness", "element": "earth", "orbis": "spleen", "conduit": "foot_taiyin"},
    "autumn": {"agent": "dryness", "element": "metal", "orbis": "lung",   "conduit": "hand_taiyin"},
    "winter": {"agent": "cold", "element": "water", "orbis": "kidney", "conduit": "foot_shaoyin"},
}

ORBIS_CONDUITS = {
    "tai_yang": {"yang": 0.9, "yin": 0.1, "orbis": ["bladder", "small_intestine"], "conduits": ["foot_taiyang", "hand_taiyang"]},
    "yang_ming": {"yang": 0.8, "yin": 0.2, "orbis": ["stomach", "large_intestine"], "conduits": ["foot_yangming", "hand_yangming"]},
    "shao_yang": {"yang": 0.7, "yin": 0.3, "orbis": ["gallbladder", "triple_burner"], "conduits": ["foot_shaoyang", "hand_shaoyang"]},
    "tai_yin": {"yang": 0.2, "yin": 0.8, "orbis": ["spleen", "lung"], "conduits": ["foot_taiyin", "hand_taiyin"]},
    "shao_yin": {"yang": 0.3, "yin": 0.7, "orbis": ["kidney", "heart"], "conduits": ["foot_shaoyin", "hand_shaoyin"]},
    "jue_yin": {"yang": 0.4, "yin": 0.6, "orbis": ["liver", "pericardium"], "conduits": ["foot_jueyin", "hand_jueyin"]},
}

FORAMINA_POINTS = {
    "foot_taiyang": ["BL13", "BL15", "BL17", "BL23", "BL40", "BL60"],
    "hand_taiyang": ["SI3", "SI4", "SI6", "SI7", "SI8", "SI19"],
    "foot_yangming": ["ST25", "ST29", "ST36", "ST40", "ST44", "ST45"],
    "hand_yangming": ["LI4", "LI5", "LI10", "LI11", "LI14", "LI20"],
    "foot_shaoyang": ["GB20", "GB21", "GB30", "GB34", "GB40", "GB41"],
    "hand_shaoyang": ["TB3", "TB5", "TB6", "TB10", "TB15", "TB23"],
    "foot_taiyin": ["SP3", "SP4", "SP6", "SP9", "SP10", "SP21"],
    "hand_taiyin": ["LU5", "LU7", "LU9", "LU10", "LU11"],
    "foot_shaoyin": ["KI1", "KI3", "KI6", "KI7", "KI10", "KI27"],
    "hand_shaoyin": ["HT3", "HT5", "HT6", "HT7", "HT8"],
    "foot_jueyin": ["LR2", "LR3", "LR5", "LR8", "LR13", "LR14"],
    "hand_jueyin": ["PC3", "PC5", "PC6", "PC7", "PC8"],
}

HEXAGRAM_NAMES = [
    "Qian", "Kun", "Zhun", "Meng", "Xu", "Song", "Shi", "Bi",
    "Xiao_Xu", "Lu", "Tai", "Pi", "Tong_Ren", "Da_You", "Qian2", "Yu",
    "Sui", "Gu", "Lin", "Guan", "Shi_He", "Bi2", "Bo", "Fu",
    "Wu_Wang", "Da_Xu", "Yi", "Da_Guo", "Kan", "Li", "Xian", "Heng",
    "Dun", "Da_Zhuang", "Jin", "Ming_Yi", "Jia_Ren", "Kui", "Jian", "Jie",
    "Sun", "Yi2", "Guai", "Gou", "Cui", "Sheng", "Kun2", "Jing",
    "Ge", "Ding", "Zhen", "Gen", "Jian2", "Gui_Mei", "Feng", "Lu2",
    "Xun", "Dui", "Huan", "Jie2", "Zhong_Fu", "Xiao_Guo", "Ji_Ji", "Wei_Ji"
]

# ─── Core Engine ──────────────────────────────────────────────────────────────

class CBBEngine:
    def __init__(self):
        self.state = {
            "polarity_vector": {"yang": 0.5, "yin": 0.5},
            "eight_criteria": {
                "extima": 0.5, "intima": 0.5,
                "calor": 0.5, "algor": 0.5,
                "repletio": 0.5, "depletio": 0.5
            },
            "current_hexagram": None,
            "diagnostic_path": [],
            "functional_complex": {},
            "orthopathy_score": 0.7,
            "heteropathy_score": 0.3,
            "session_start": datetime.now().isoformat(),
        }
        self.knowledge_base = {
            "agents": AGENTS_4_DIVISIONS,
            "orbis_conduits": ORBIS_CONDUITS,
            "foramina": FORAMINA_POINTS,
        }
        self.bifurcation_thresholds = (0.25, 0.55, 0.85)

    # ── IPO Cycle ─────────────────────────────────────────────────────────────

    def run_diagnostic_cycle(self, patient_input: Dict[str, Any]) -> Dict[str, Any]:
        raw_data = self._collect_input(patient_input)
        qualified = self._qualify_with_8_criteria(raw_data)
        self._update_polarity_vector(qualified)

        level1 = self._apply_8_guiding_criteria(qualified)
        level2 = self._identify_agents_and_seasons(level1)
        level3 = self._synthesize_orbits_and_conduits(level2)

        self.state["functional_complex"] = {
            "matched_orbis": level3["matched_orbis"],
            "orbis": level3["orbis"],
            "conduits": level3["conduits"],
            "polarity_match": level3["polarity_match"],
        }

        self._append_to_diagnostic_path(level3, patient_input)
        bifurcation_level = self._evaluate_bifurcation_level()
        pattern = self._generate_daoist_pattern(level3, bifurcation_level)
        self._update_orthopathy_heteropathy(level3)

        recommendation = self._generate_treatment_plan(pattern)

        return {
            "current_state": self.state,
            "pattern": pattern,
            "recommendation": recommendation,
            "bifurcation_level": bifurcation_level,
            "visualization_data": self._prepare_visualization(pattern, bifurcation_level),
        }

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _collect_input(self, patient_input: Dict[str, Any]) -> Dict[str, Any]:
        defaults = {
            "pulse_rate": 72,
            "skin_temp": 36.5,
            "skin_conductance": 5.0,
            "voice_stress": 0.5,
            "posture_tension": 0.5,
            "subjective_warmth": 0.5,
            "subjective_energy": 0.5,
            "sleep_quality": 0.5,
            "digestion": 0.5,
            "mood": 0.5,
        }
        defaults.update(patient_input)
        return defaults

    def _qualify_with_8_criteria(self, raw_data: Dict[str, Any]) -> Dict[str, float]:
        scores = {}
        # Map raw data to polarities
        scores["extima"] = self._sigmoid(
            (raw_data.get("skin_temp", 36.5) - 36.5) * 0.5 +
            (raw_data.get("pulse_rate", 72) - 72) * 0.02 +
            raw_data.get("subjective_warmth", 0.5) - 0.5
        )
        scores["intima"] = 1.0 - scores["extima"]

        scores["calor"] = self._sigmoid(
            (raw_data.get("skin_temp", 36.5) - 36.5) * 0.8 +
            raw_data.get("subjective_warmth", 0.5) - 0.5 +
            raw_data.get("voice_stress", 0.5) * 0.3
        )
        scores["algor"] = 1.0 - scores["calor"]

        scores["repletio"] = self._sigmoid(
            raw_data.get("voice_stress", 0.5) +
            raw_data.get("posture_tension", 0.5) +
            (raw_data.get("pulse_rate", 72) - 60) * 0.03
        )
        scores["depletio"] = 1.0 - scores["repletio"]

        # Update state with running average
        for key in self.state["eight_criteria"]:
            self.state["eight_criteria"][key] = 0.7 * self.state["eight_criteria"][key] + 0.3 * scores.get(key, 0.5)

        self._enforce_complementarity()
        return scores

    def _sigmoid(self, x: float) -> float:
        return 1.0 / (1.0 + math.exp(-x))

    def _enforce_complementarity(self):
        ec = self.state["eight_criteria"]
        ec["intima"] = 1.0 - ec["extima"]
        ec["algor"] = 1.0 - ec["calor"]
        ec["depletio"] = 1.0 - ec["repletio"]

    def _update_polarity_vector(self, qualified: Dict[str, float]):
        yang_signals = [
            qualified.get("extima", 0.5),
            qualified.get("calor", 0.5),
            qualified.get("repletio", 0.5),
        ]
        yang_avg = sum(yang_signals) / len(yang_signals)
        # Path-dependent bias from history
        path_bias = 0.0
        if self.state["diagnostic_path"]:
            recent = self.state["diagnostic_path"][-5:]
            path_bias = sum(p.get("yang_dominant", 0.5) for p in recent) / len(recent) - 0.5

        new_yang = 0.6 * self.state["polarity_vector"]["yang"] + 0.3 * yang_avg + 0.1 * (0.5 + path_bias)
        new_yang = max(0.05, min(0.95, new_yang))
        self.state["polarity_vector"]["yang"] = new_yang
        self.state["polarity_vector"]["yin"] = 1.0 - new_yang

    def _apply_8_guiding_criteria(self, qualified: Dict[str, float]) -> Dict[str, Any]:
        ec = self.state["eight_criteria"]
        dominant = []
        if ec["extima"] > ec["intima"]:
            dominant.append("extima")
        else:
            dominant.append("intima")
        if ec["calor"] > ec["algor"]:
            dominant.append("calor")
        else:
            dominant.append("algor")
        if ec["repletio"] > ec["depletio"]:
            dominant.append("repletio")
        else:
            dominant.append("depletio")
        return {"dominant_criteria": dominant, "criteria": ec.copy()}

    def _identify_agents_and_seasons(self, level1: Dict[str, Any]) -> Dict[str, Any]:
        month = datetime.now().month
        season_map = {12: "winter", 1: "winter", 2: "winter",
                      3: "spring", 4: "spring", 5: "spring",
                      6: "summer", 7: "summer", 8: "summer",
                      9: "autumn", 10: "autumn", 11: "autumn"}
        # Simplified: no late summer
        season = season_map.get(month, "spring")
        agent_info = self.knowledge_base["agents"][season]

        # Match agent influence to calor/algor
        if "calor" in level1["dominant_criteria"]:
            agent_info = agent_info.copy()
            agent_info["influence"] = "heat_excess"
        elif "algor" in level1["dominant_criteria"]:
            agent_info = agent_info.copy()
            agent_info["influence"] = "cold_deficiency"
        else:
            agent_info = agent_info.copy()
            agent_info["influence"] = "balanced"

        return {"level1": level1, "season": season, "agent": agent_info}

    def _synthesize_orbits_and_conduits(self, level2: Dict[str, Any]) -> Dict[str, Any]:
        pv = self.state["polarity_vector"]
        # Find closest matching orbis based on yang/yin ratio
        best_match = None
        best_diff = float("inf")
        for name, data in self.knowledge_base["orbis_conduits"].items():
            diff = abs(data["yang"] - pv["yang"])
            if diff < best_diff:
                best_diff = diff
                best_match = name

        orbis_data = self.knowledge_base["orbis_conduits"][best_match]
        return {
            "level2": level2,
            "matched_orbis": best_match,
            "orbis": orbis_data["orbis"],
            "conduits": orbis_data["conduits"],
            "polarity_match": {"yang": orbis_data["yang"], "yin": orbis_data["yin"]},
        }

    def _append_to_diagnostic_path(self, level3: Dict[str, Any], raw_input: Dict[str, Any]):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "yang_dominant": self.state["polarity_vector"]["yang"],
            "dominant_criteria": level3["level2"]["level1"]["dominant_criteria"],
            "matched_orbis": level3["matched_orbis"],
            "input_keys": list(raw_input.keys()),
        }
        self.state["diagnostic_path"].append(entry)

    def _evaluate_bifurcation_level(self) -> int:
        pv = self.state["polarity_vector"]
        entropy = - (pv["yang"] * math.log2(pv["yang"] + 1e-9) + pv["yin"] * math.log2(pv["yin"] + 1e-9))
        # Add path length factor
        path_factor = min(len(self.state["diagnostic_path"]) * 0.03, 0.3)
        complexity = entropy / 1.0 + path_factor
        t1, t2, t3 = self.bifurcation_thresholds
        if complexity < t1:
            return 0
        elif complexity < t2:
            return 1
        elif complexity < t3:
            return 2
        else:
            return 3

    def _generate_daoist_pattern(self, level3: Dict[str, Any], bifurcation_level: int) -> Dict[str, Any]:
        pv = self.state["polarity_vector"]
        ec = self.state["eight_criteria"]

        # Encode to 6-bit hexagram: 3 upper (yang/yin) + 3 lower (criteria)
        upper = [
            1 if pv["yang"] > 0.5 else 0,
            1 if ec["calor"] > ec["algor"] else 0,
            1 if ec["repletio"] > ec["depletio"] else 0,
        ]
        lower = [
            1 if ec["extima"] > ec["intima"] else 0,
            1 if pv["yang"] > 0.6 else 0,
            1 if pv["yang"] < 0.4 else 0,
        ]
        bits = upper + lower
        hex_index = int("".join(str(b) for b in bits), 2)
        hexagram = HEXAGRAM_NAMES[hex_index % 64]

        self.state["current_hexagram"] = hexagram

        interpretation = self._interpret_hexagram(hexagram, bifurcation_level, level3)

        return {
            "hexagram_id": hexagram,
            "bits": bits,
            "bifurcation_level": bifurcation_level,
            "interpretation": interpretation,
            "upper_trigram": upper,
            "lower_trigram": lower,
        }

    def _interpret_hexagram(self, hexagram: str, bifurcation_level: int, level3: Dict[str, Any]) -> str:
        interpretations = {
            0: "equilibrium — stable, predictable state. Maintain current yangsheng practices.",
            1: "first bifurcation — oscillation detected. Gentle intervention advised.",
            2: "complex probabilistic states — multiple interacting factors. Targeted therapy on matched conduits.",
            3: "chaotic regime — systemic disruption. Intensive restoration of orthopathy required.",
        }
        base = interpretations.get(bifurcation_level, "unknown regime")
        return f"{hexagram}: {base} Matched orbis: {level3['matched_orbis']}."

    def _update_orthopathy_heteropathy(self, level3: Dict[str, Any]):
        pv = self.state["polarity_vector"]
        # Orthopathy is highest when polarity is balanced (near 0.5 each)
        balance = 1.0 - abs(pv["yang"] - 0.5) * 2.0
        # Heteropathy rises with imbalance and repletio
        ec = self.state["eight_criteria"]
        chaos = abs(pv["yang"] - 0.5) * 2.0 + ec["repletio"] * 0.3
        self.state["orthopathy_score"] = round(balance * 0.8 + 0.1, 3)
        self.state["heteropathy_score"] = round(min(chaos, 0.95), 3)

    def _generate_treatment_plan(self, pattern: Dict[str, Any]) -> Dict[str, Any]:
        hs = self.state["heteropathy_score"]
        conduits = self.state.get("functional_complex", {}).get("conduits", [])
        if not conduits:
            conduits = ["foot_taiyang", "hand_taiyang"]

        # Select foramina from matched conduits
        points = []
        for c in conduits:
            pool = self.knowledge_base["foramina"].get(c, ["LI4"])
            n = max(1, int(hs * len(pool)))
            points.extend(random.sample(pool, min(n, len(pool))))

        # Butterfly effect scale: small stimulus when heteropathy is low, stronger when high
        intensity = round(hs * 10, 1)

        lifestyle = self._generate_yangsheng()

        return {
            "conduits_points": list(set(points)),
            "intensity": intensity,
            "lifestyle_advice": lifestyle,
            "target_conduits": conduits,
        }

    def _generate_yangsheng(self) -> List[str]:
        advice = [
            "Maintain regular sleep schedule aligned with circadian rhythm.",
            "Practice diaphragmatic breathing for 10 minutes twice daily.",
            "Moderate physical activity — walking or tai chi.",
        ]
        pv = self.state["polarity_vector"]
        if pv["yang"] > 0.6:
            advice.append("Reduce stimulants (caffeine, spicy foods). Embrace cooling foods: cucumber, mung bean.")
        elif pv["yin"] > 0.6:
            advice.append("Warm foods and beverages preferred. Ginger, cinnamon, and slow-cooked soups.")
        if self.state["heteropathy_score"] > 0.5:
            advice.append("Prioritize rest and reduce mental overstimulation.")
        return advice

    def _prepare_visualization(self, pattern: Dict[str, Any], bifurcation_level: int) -> Dict[str, Any]:
        pv = self.state["polarity_vector"]
        ec = self.state["eight_criteria"]
        return {
            "polarity_vector": pv,
            "eight_criteria": ec,
            "hexagram": pattern["hexagram_id"],
            "hex_bits": pattern["bits"],
            "bifurcation_level": bifurcation_level,
            "orthopathy": self.state["orthopathy_score"],
            "heteropathy": self.state["heteropathy_score"],
            "path_length": len(self.state["diagnostic_path"]),
        }

    # ── LLM Observer Interface (prompt builder) ───────────────────────────────

    def build_observer_prompt(self, user_query: str) -> str:
        state_json = json.dumps(self.state, indent=2)
        return f"""You are the Observer in a Chinese Black Box diagnostic system.
Current system state:
{state_json}

The user asks: "{user_query}"

Respond as a TCM diagnostician using the 8 Guiding Criteria (extima/intima, calor/algor, repletio/depletio).
Qualify the input in polar abstractions (yang = activity, yin = structivity).
Suggest which functional complex (orbis/conduit) may be involved.
Keep your response concise, clinical, and aligned with the CBB model.
"""

    def process_llm_response(self, response_text: str) -> Dict[str, Any]:
        # Naive parsing: look for yang/yin mentions and criteria keywords
        text_lower = response_text.lower()
        delta = {"yang": 0.0, "yin": 0.0}
        if "yang" in text_lower:
            delta["yang"] += 0.05
        if "yin" in text_lower:
            delta["yin"] += 0.05
        if "heat" in text_lower or "calor" in text_lower:
            self.state["eight_criteria"]["calor"] = min(1.0, self.state["eight_criteria"]["calor"] + 0.05)
        if "cold" in text_lower or "algor" in text_lower:
            self.state["eight_criteria"]["algor"] = min(1.0, self.state["eight_criteria"]["algor"] + 0.05)
        self._enforce_complementarity()
        return {"delta": delta, "parsed": True}

    # ── Session control ───────────────────────────────────────────────────────

    def reset(self):
        self.__init__()

    def get_state(self) -> Dict[str, Any]:
        return self.state.copy()


# ─── CLI harness ──────────────────────────────────────────────────────────────

def demo():
    print("=== CBB Agentic Harness Demo ===\n")
    engine = CBBEngine()

    inputs = [
        {"subjective_warmth": 0.8, "skin_temp": 37.2, "pulse_rate": 88, "voice_stress": 0.7, "mood": 0.3},
        {"subjective_warmth": 0.9, "skin_temp": 37.5, "pulse_rate": 95, "voice_stress": 0.8, "mood": 0.2},
        {"subjective_warmth": 0.4, "skin_temp": 36.2, "pulse_rate": 65, "voice_stress": 0.3, "mood": 0.7},
    ]

    for i, inp in enumerate(inputs, 1):
        print(f"--- Cycle {i} ---")
        result = engine.run_diagnostic_cycle(inp)
        viz = result["visualization_data"]
        print(f"  Polarity  -> yang: {viz['polarity_vector']['yang']:.2f}, yin: {viz['polarity_vector']['yin']:.2f}")
        print(f"  Criteria  -> extima: {viz['eight_criteria']['extima']:.2f}, calor: {viz['eight_criteria']['calor']:.2f}, repletio: {viz['eight_criteria']['repletio']:.2f}")
        print(f"  Hexagram  -> {viz['hexagram']}")
        print(f"  Bifurcation level -> {viz['bifurcation_level']}")
        print(f"  Orthopathy: {viz['orthopathy']:.2f} | Heteropathy: {viz['heteropathy']:.2f}")
        rec = result["recommendation"]
        print(f"  Points    -> {rec['conduits_points']}")
        print(f"  Intensity -> {rec['intensity']}")
        print()


if __name__ == "__main__":
    demo()
