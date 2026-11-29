class Rule:
    def __init__(self, rule_id, conditions, conclusion, explanation):
        self.rule_id = rule_id
        self.conditions = set(conditions)
        self.conclusion = conclusion
        self.explanation = explanation


class ForwardChainingEngine:
    def __init__(self, rules):
        self.rules = rules

    def infer(self, initial_facts):
        working_memory = set(initial_facts)
        fired_rules = []
        new_fact_added = True

        while new_fact_added:
            new_fact_added = False
            for rule in self.rules:
                if rule.conclusion not in working_memory and rule.conditions.issubset(working_memory):
                    working_memory.add(rule.conclusion)
                    fired_rules.append(rule)
                    new_fact_added = True

        return working_memory, fired_rules


def build_agro_knowledge_base():
    return [
        # Stage 1: Symptom-to-Condition Rules
        Rule(
            "R1",
            ["yellow_lower_leaves", "stunted_growth"],
            "nitrogen_deficiency",
            "Older lower leaves turning pale yellow with slow growth indicates Nitrogen deficiency."
        ),
        Rule(
            "R2",
            ["white_powdery_spots", "high_humidity"],
            "powdery_mildew",
            "White dusty fungal patches under humid conditions indicate Powdery Mildew infection."
        ),
        Rule(
            "R3",
            ["wilting_leaves", "waterlogged_soil"],
            "root_rot",
            "Wilting despite excess moisture points to fungal Root Rot."
        ),
        Rule(
            "R4",
            ["brown_leaf_tips", "dry_cracked_soil"],
            "severe_water_stress",
            "Browning tips paired with parched soil indicate acute drought stress."
        ),

        # Stage 2: Diagnosis-to-Advisory Rules (Multi-hop inference)
        Rule(
            "R5",
            ["nitrogen_deficiency"],
            "advisory_apply_urea_or_compost",
            "Apply balanced nitrogen-rich organic compost or split-dose urea."
        ),
        Rule(
            "R6",
            ["powdery_mildew"],
            "advisory_sulfur_fungicide_and_pruning",
            "Prune crowded foliage for airflow and spray wettable sulfur fungicide."
        ),
        Rule(
            "R7",
            ["root_rot"],
            "advisory_halt_irrigation_and_improve_drainage",
            "Stop watering immediately, aerate soil, and apply bio-fungicide (Trichoderma)."
        ),
        Rule(
            "R8",
            ["severe_water_stress"],
            "advisory_deep_drip_irrigation_and_mulching",
            "Schedule early-morning drip irrigation and add organic mulch to retain moisture."
        ),
    ]


def run_diagnostic_case(engine, case_title, observed_symptoms):
    print(f"=== {case_title} ===")
    print("Observed Facts:", ", ".join(observed_symptoms))

    final_facts, trace = engine.infer(observed_symptoms)

    print("\nInference Trace (Rules Fired):")
    if not trace:
        print("  No rules matched the observed symptoms.")
    else:
        for step, rule in enumerate(trace, start=1):
            print(f"  {step}. [{rule.rule_id}] IF {sorted(rule.conditions)} -> THEN '{rule.conclusion}'")
            print(f"     Reason: {rule.explanation}")

    advisories = [f for f in final_facts if f.startswith("advisory_")]
    print("\nFinal Actionable Advisory:", advisories if advisories else "Consult an agronomist")
    print("-" * 68 + "\n")


if __name__ == "__main__":
    kb_rules = build_agro_knowledge_base()
    expert_system = ForwardChainingEngine(kb_rules)

    # Test Case 1: Combined fungal & nutrient issue
    run_diagnostic_case(
        expert_system,
        "Case 1: Greenhouse Tomato Crop",
        ["white_powdery_spots", "high_humidity", "yellow_lower_leaves", "stunted_growth"]
    )

    # Test Case 2: Over-irrigation issue
    run_diagnostic_case(
        expert_system,
        "Case 2: Open-Field Chili Crop",
        ["wilting_leaves", "waterlogged_soil"]
    )