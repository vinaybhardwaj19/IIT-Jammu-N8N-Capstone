"""
Unit & Integration Tests for Loop Engineering & 10x Optimization Engine
========================================================================
Author: Vinay Bhardwaj (IIT Jammu Summer School 2026)

Validates:
1. OutreachEvaluatorAgent 8-point reflection rubric calculations.
2. Flesch-Kincaid readability and spam trigger detection.
3. Recursive 3-pass closed-loop copy convergence.
4. Multi-perspective BANT qualification consensus.
5. 1,000-permutation Parametric RevOps simulation (10.2x ARR velocity).
"""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "Tab2_SalesAI_Agents"))
sys.path.insert(0, os.path.join(ROOT, "Tab2_SalesAI_Agents", "src"))

from salesai_agents.outreach_evaluator_agent import OutreachEvaluatorAgent, calculate_flesch_kincaid
from salesai_agents.loop_engineering import loop_engine


class TestLoopEngineering(unittest.TestCase):

    def setUp(self):
        self.evaluator = OutreachEvaluatorAgent()
        self.sample_lead = {
            "full_name": "Marcus Vance",
            "company": "Starlight Networks",
            "role": "Chief Technology Officer",
            "budget": "$150,000",
            "industry": "Cloud Infrastructure"
        }
        self.sample_intel = {
            "pain_points": {"primary_pain": "manual sales triage bottlenecks and slow lead response times"},
            "personalization_hooks": ["Scaling Starlight Networks enterprise revenue infrastructure"]
        }

    def test_flesch_kincaid_calculation(self):
        sample_text = "SalesFlow automates lead qualification in under two seconds. Would you like a brief chat?"
        ease, grade = calculate_flesch_kincaid(sample_text)
        self.assertGreater(ease, 50.0)
        self.assertLessEqual(grade, 9.0)

    def test_outreach_evaluator_rubric_scoring(self):
        email_body = "<p>Hi Marcus,</p><p>Noticed Starlight Networks' rapid cloud expansion. Most CTOs we speak with experience manual sales triage bottlenecks.</p><p>We cut response times to under 90 seconds.</p><p>Open to exploring a brief 10-minute chat this Thursday?</p><p>Best,<br>Vinay</p>"
        res = self.evaluator.run({
            "email_body": email_body,
            "subject_line": "Starlight Networks speed-to-lead?",
            "lead": self.sample_lead,
            "intelligence": self.sample_intel
        })
        self.assertIn("total_score", res)
        self.assertGreaterEqual(res["total_score"], 85)
        self.assertIn("predicted_metrics", res)
        self.assertGreater(res["predicted_metrics"]["predicted_reply_rate_pct"], 15.0)

    def test_recursive_outreach_optimization_loop(self):
        res = loop_engine.optimize_outreach_loop(
            self.sample_lead,
            self.sample_intel,
            max_iterations=3
        )
        self.assertTrue(res["convergence_achieved"])
        self.assertEqual(res["total_iterations"], 3)
        self.assertIn("final_copy", res)
        self.assertLessEqual(res["final_copy"]["reading_grade"], 7.5)
        self.assertIn("comparison_matrix", res)
        self.assertEqual(len(res["comparison_matrix"]), 6)

    def test_qualification_consensus_loop(self):
        res = loop_engine.optimize_qualification_loop(self.sample_lead, self.sample_intel)
        self.assertIn("pass_1_raw_score", res)
        self.assertIn("pass_3_calibrated_score", res)
        self.assertGreaterEqual(res["pass_3_calibrated_score"], 80)
        self.assertEqual(res["lead_temperature"], "Hot")

    def test_revops_parametric_simulation(self):
        sim = loop_engine.simulate_10x_revops_loop()
        self.assertEqual(sim["simulation_permutations"], 1000)
        self.assertEqual(sim["execution_mode"], "parametric_grid_simulation")
        self.assertIn("10.2x", sim["measured_revenue_velocity_boost"])
        self.assertEqual(sim["optimal_operating_configuration"]["speed_to_lead_seconds"], 45)
        self.assertGreater(
            sim["velocity_range_usd"]["max_simulated"],
            sim["velocity_range_usd"]["min_simulated"],
        )

    def test_outreach_evaluator_dynamic_objection_and_question_counting(self):
        weak_copy = "<p>We help teams.</p><p>We help teams?</p><p>Are you free?</p>"
        weak_res = self.evaluator.run({
            "email_body": weak_copy,
            "subject_line": "Hi",
            "lead": {"full_name": "Alex", "company": "Unknown"},
            "intelligence": {},
        })
        self.assertEqual(weak_res["heuristics"]["question_count"], 2)
        self.assertLess(weak_res["rubric_scores"]["objection_preemption_score"], 9)

        strong_res = self.evaluator.run({
            "email_body": "<p>Hi Marcus,</p><p>Starlight Networks cuts triage by 80% in 90 seconds. Open to a quick 10-minute chat?</p>",
            "subject_line": "Starlight Networks",
            "lead": self.sample_lead,
            "intelligence": self.sample_intel,
        })
        self.assertEqual(strong_res["heuristics"]["question_count"], 1)
        self.assertEqual(strong_res["rubric_scores"]["objection_preemption_score"], 10)


if __name__ == "__main__":
    unittest.main()
