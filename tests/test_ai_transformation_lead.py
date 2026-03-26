"""
Tests for harnham-ai-transformation-lead-poc.
Covers WorkflowMappingEngine, AIOpportunityPrioritiser, AIProductivityRoadmapPlanner,
BusinessCaseBuilder, AIGovernanceFramework.
"""
import pytest
from src.ai_transformation_lead import (
    WorkflowMappingEngine,
    AIOpportunityPrioritiser,
    AIProductivityRoadmapPlanner,
    BusinessCaseBuilder,
    AIGovernanceFramework,
)


# ===========================================================================
# WorkflowMappingEngine
# ===========================================================================

class TestWorkflowMappingEngine:

    def setup_method(self):
        self.engine = WorkflowMappingEngine()

    def test_register_workflow(self):
        wf = self.engine.register_workflow("wf1", "Invoice Processing", "Finance")
        assert wf.workflow_id == "wf1"
        assert wf.function == "Finance"

    def test_register_workflow_invalid_function_raises(self):
        with pytest.raises(ValueError, match="function must be one of"):
            self.engine.register_workflow("wf1", "Test", "InvalidDept")

    def test_register_all_valid_functions(self):
        for fn in ["Marketing", "Legal", "Finance", "People", "Operations"]:
            self.engine.register_workflow(f"wf_{fn}", fn, fn)
        assert len(self.engine.workflows) == 5

    def test_add_step(self):
        self.engine.register_workflow("wf1", "Invoice", "Finance")
        step = self.engine.add_step("wf1", "s1", "Data Entry", "Finance Analyst", 30.0, True)
        assert step.step_id == "s1"
        assert step.is_manual is True

    def test_add_step_unknown_workflow_raises(self):
        with pytest.raises(KeyError):
            self.engine.add_step("ghost", "s1", "Step", "Owner", 10.0, True)

    def test_add_step_negative_duration_raises(self):
        self.engine.register_workflow("wf1", "Invoice", "Finance")
        with pytest.raises(ValueError):
            self.engine.add_step("wf1", "s1", "Step", "Owner", -5.0, True)

    def test_compute_automation_potential_all_manual(self):
        self.engine.register_workflow("wf1", "Invoice", "Finance")
        self.engine.add_step("wf1", "s1", "Data Entry", "Analyst", 30.0, True)
        self.engine.add_step("wf1", "s2", "Review", "Manager", 20.0, True)
        result = self.engine.compute_automation_potential("wf1")
        assert result["automation_potential_pct"] == 100.0

    def test_compute_automation_potential_mixed(self):
        self.engine.register_workflow("wf1", "Invoice", "Finance")
        self.engine.add_step("wf1", "s1", "Manual", "Analyst", 60.0, True)
        self.engine.add_step("wf1", "s2", "Auto", "System", 40.0, False)
        result = self.engine.compute_automation_potential("wf1")
        assert result["automation_potential_pct"] == 60.0

    def test_compute_automation_potential_no_steps(self):
        self.engine.register_workflow("wf1", "Invoice", "Finance")
        result = self.engine.compute_automation_potential("wf1")
        assert result["total_minutes"] == 0.0
        assert result["automation_potential_pct"] == 0.0

    def test_compute_automation_potential_unknown_raises(self):
        with pytest.raises(KeyError):
            self.engine.compute_automation_potential("ghost")

    def test_pain_points_counted(self):
        self.engine.register_workflow("wf1", "Invoice", "Finance")
        self.engine.add_step("wf1", "s1", "Manual", "Analyst", 30.0, True,
                             pain_points=["slow", "error-prone", "no visibility"])
        result = self.engine.compute_automation_potential("wf1")
        assert result["num_pain_points"] == 3

    def test_set_target_state(self):
        self.engine.register_workflow("wf1", "Invoice", "Finance")
        self.engine.set_target_state("wf1", "Automate 80% of data entry with AI")
        wf = self.engine.workflows["wf1"]
        assert wf.target_state_notes == "Automate 80% of data entry with AI"

    def test_set_target_state_unknown_raises(self):
        with pytest.raises(KeyError):
            self.engine.set_target_state("ghost", "notes")

    def test_has_target_state_flag(self):
        self.engine.register_workflow("wf1", "Invoice", "Finance")
        result = self.engine.compute_automation_potential("wf1")
        assert result["has_target_state"] is False
        self.engine.set_target_state("wf1", "Some target")
        result2 = self.engine.compute_automation_potential("wf1")
        assert result2["has_target_state"] is True

    def test_get_workflows_by_function(self):
        self.engine.register_workflow("wf1", "Contracts", "Legal")
        self.engine.register_workflow("wf2", "Payroll", "Finance")
        self.engine.register_workflow("wf3", "HR Onboarding", "People")
        legal_wfs = self.engine.get_workflows_by_function("Legal")
        assert len(legal_wfs) == 1
        assert legal_wfs[0].workflow_id == "wf1"

    def test_get_function_summary(self):
        self.engine.register_workflow("wf1", "Contracts", "Legal")
        self.engine.register_workflow("wf2", "Payroll", "Finance")
        summary = self.engine.get_function_summary()
        assert summary["total_workflows"] == 2
        assert "Legal" in summary["functions"]


# ===========================================================================
# AIOpportunityPrioritiser
# ===========================================================================

class TestAIOpportunityPrioritiser:

    def setup_method(self):
        self.prioritiser = AIOpportunityPrioritiser()

    def _add_basic_opportunities(self):
        self.prioritiser.register_opportunity(
            "opp1", "Invoice Automation", "Finance", "wf1",
            productivity_gain_estimate_pct=40.0, feasibility_score=8.0,
            strategic_alignment=9.0, implementation_effort="low", tooling_category="rpa"
        )
        self.prioritiser.register_opportunity(
            "opp2", "Contract Summarisation", "Legal", "wf2",
            productivity_gain_estimate_pct=25.0, feasibility_score=6.0,
            strategic_alignment=7.0, implementation_effort="medium", tooling_category="llm"
        )
        self.prioritiser.register_opportunity(
            "opp3", "HR Policy Chatbot", "People", "wf3",
            productivity_gain_estimate_pct=15.0, feasibility_score=9.0,
            strategic_alignment=8.0, implementation_effort="low", tooling_category="llm"
        )

    def test_register_opportunity(self):
        self.prioritiser.register_opportunity(
            "opp1", "Test", "Finance", "wf1", 30.0, 7.0, 8.0, "medium", "rpa"
        )
        assert "opp1" in self.prioritiser.opportunities

    def test_register_invalid_feasibility_raises(self):
        with pytest.raises(ValueError, match="feasibility_score"):
            self.prioritiser.register_opportunity(
                "o1", "Test", "Finance", "wf1", 30.0, 11.0, 5.0, "low", "rpa"
            )

    def test_register_invalid_alignment_raises(self):
        with pytest.raises(ValueError, match="strategic_alignment"):
            self.prioritiser.register_opportunity(
                "o1", "Test", "Finance", "wf1", 30.0, 5.0, -1.0, "low", "rpa"
            )

    def test_register_invalid_effort_raises(self):
        with pytest.raises(ValueError):
            self.prioritiser.register_opportunity(
                "o1", "Test", "Finance", "wf1", 30.0, 5.0, 5.0, "extreme", "rpa"
            )

    def test_register_negative_gain_raises(self):
        with pytest.raises(ValueError):
            self.prioritiser.register_opportunity(
                "o1", "Test", "Finance", "wf1", -5.0, 5.0, 5.0, "low", "rpa"
            )

    def test_compute_priority_scores_returns_sorted(self):
        self._add_basic_opportunities()
        ranked = self.prioritiser.compute_priority_scores()
        scores = [o.priority_score for o in ranked]
        assert scores == sorted(scores, reverse=True)

    def test_compute_priority_scores_positive(self):
        self._add_basic_opportunities()
        ranked = self.prioritiser.compute_priority_scores()
        assert all(o.priority_score > 0 for o in ranked)

    def test_high_effort_scores_lower_than_low_effort(self):
        self.prioritiser.register_opportunity(
            "low_effort", "Low Effort", "Finance", "wf1", 50.0, 9.0, 9.0, "low", "rpa"
        )
        self.prioritiser.register_opportunity(
            "high_effort", "High Effort", "Finance", "wf2", 50.0, 9.0, 9.0, "high", "rpa"
        )
        self.prioritiser.compute_priority_scores()
        assert (self.prioritiser.opportunities["low_effort"].priority_score >
                self.prioritiser.opportunities["high_effort"].priority_score)

    def test_get_top_opportunities(self):
        self._add_basic_opportunities()
        top = self.prioritiser.get_top_opportunities(2)
        assert len(top) == 2
        assert top[0]["rank"] == 1
        assert top[1]["rank"] == 2

    def test_get_top_opportunities_more_than_available(self):
        self._add_basic_opportunities()
        top = self.prioritiser.get_top_opportunities(10)
        assert len(top) == 3

    def test_get_by_function(self):
        self._add_basic_opportunities()
        finance_opps = self.prioritiser.get_by_function("Finance")
        assert len(finance_opps) == 1
        assert finance_opps[0].function == "Finance"

    def test_get_by_tooling_category(self):
        self._add_basic_opportunities()
        llm_opps = self.prioritiser.get_by_tooling_category("llm")
        assert len(llm_opps) == 2

    def test_get_quick_wins(self):
        self._add_basic_opportunities()
        self.prioritiser.compute_priority_scores()
        quick_wins = self.prioritiser.get_quick_wins(min_priority_score=0.0)
        # Quick wins = low effort only
        assert all(o.implementation_effort == "low" for o in quick_wins)

    def test_empty_prioritiser(self):
        result = self.prioritiser.compute_priority_scores()
        assert result == []


# ===========================================================================
# AIProductivityRoadmapPlanner
# ===========================================================================

class TestAIProductivityRoadmapPlanner:

    def setup_method(self):
        self.planner = AIProductivityRoadmapPlanner("AI Transformation Roadmap", horizon_months=18)

    def test_add_milestone(self):
        m = self.planner.add_milestone("m1", "Workflow Discovery", 1, "discovery",
                                       ["Current-state maps for 5 functions"])
        assert m.milestone_id == "m1"
        assert m.status == "planned"

    def test_add_milestone_out_of_range_raises(self):
        with pytest.raises(ValueError, match="month must be between"):
            self.planner.add_milestone("m1", "Bad", 19, "discovery", ["deliverable"])

    def test_add_milestone_month_zero_raises(self):
        with pytest.raises(ValueError):
            self.planner.add_milestone("m1", "Bad", 0, "discovery", ["deliverable"])

    def test_add_milestone_invalid_workstream_raises(self):
        with pytest.raises(ValueError, match="workstream"):
            self.planner.add_milestone("m1", "Test", 3, "bad_stream", ["deliverable"])

    def test_add_milestone_empty_deliverables_raises(self):
        with pytest.raises(ValueError, match="deliverables"):
            self.planner.add_milestone("m1", "Test", 3, "discovery", [])

    def test_update_milestone_status(self):
        self.planner.add_milestone("m1", "Discovery", 1, "discovery", ["Map"])
        self.planner.update_milestone_status("m1", "in_progress")
        assert self.planner.milestones["m1"].status == "in_progress"

    def test_update_milestone_invalid_status_raises(self):
        self.planner.add_milestone("m1", "Discovery", 1, "discovery", ["Map"])
        with pytest.raises(ValueError):
            self.planner.update_milestone_status("m1", "done")

    def test_update_milestone_unknown_raises(self):
        with pytest.raises(KeyError):
            self.planner.update_milestone_status("ghost", "planned")

    def test_get_milestones_by_month(self):
        self.planner.add_milestone("m1", "M1", 2, "discovery", ["D1"])
        self.planner.add_milestone("m2", "M2", 2, "foundation", ["D2"])
        self.planner.add_milestone("m3", "M3", 5, "quick_wins", ["D3"])
        result = self.planner.get_milestones_by_month(2)
        assert len(result) == 2

    def test_get_milestones_by_workstream(self):
        self.planner.add_milestone("m1", "M1", 1, "discovery", ["D1"])
        self.planner.add_milestone("m2", "M2", 4, "quick_wins", ["D2"])
        result = self.planner.get_milestones_by_workstream("discovery")
        assert len(result) == 1

    def test_check_dependency_violations_no_violation(self):
        self.planner.add_milestone("m1", "M1", 1, "discovery", ["D1"])
        self.planner.add_milestone("m2", "M2", 3, "foundation", ["D2"], dependencies=["m1"])
        violations = self.planner.check_dependency_violations()
        assert violations == []

    def test_check_dependency_violations_detected(self):
        self.planner.add_milestone("m1", "M1", 5, "discovery", ["D1"])
        self.planner.add_milestone("m2", "M2", 3, "foundation", ["D2"], dependencies=["m1"])
        violations = self.planner.check_dependency_violations()
        assert len(violations) == 1
        assert "m2" in violations[0]

    def test_check_dependency_unknown_milestone(self):
        self.planner.add_milestone("m1", "M1", 3, "discovery", ["D1"], dependencies=["ghost"])
        violations = self.planner.check_dependency_violations()
        assert any("ghost" in v for v in violations)

    def test_get_roadmap_summary(self):
        self.planner.add_milestone("m1", "M1", 1, "discovery", ["D1"])
        self.planner.add_milestone("m2", "M2", 6, "quick_wins", ["D2"])
        summary = self.planner.get_roadmap_summary()
        assert summary["total_milestones"] == 2
        assert "discovery" in summary["milestones_by_workstream"]

    def test_get_phase_overview(self):
        self.planner.add_milestone("m1", "M1", 2, "discovery", ["D1"])   # discovery
        self.planner.add_milestone("m2", "M2", 7, "quick_wins", ["D2"])  # implementation
        self.planner.add_milestone("m3", "M3", 15, "scaled_deployment", ["D3"])  # scale
        phases = self.planner.get_phase_overview()
        assert "m1" in phases["discovery"]
        assert "m2" in phases["implementation"]
        assert "m3" in phases["scale"]

    def test_horizon_months_invalid_raises(self):
        with pytest.raises(ValueError):
            AIProductivityRoadmapPlanner("Bad", horizon_months=0)


# ===========================================================================
# BusinessCaseBuilder
# ===========================================================================

class TestBusinessCaseBuilder:

    def setup_method(self):
        self.bcb = BusinessCaseBuilder(discount_rate_annual=0.08)

    def _add_initiative(self, confidence="high"):
        return self.bcb.add_initiative(
            "init1", "Invoice Automation", "Finance",
            annual_hours_saved=2000, avg_hourly_rate=45.0,
            implementation_cost=50000, ongoing_annual_cost=10000,
            go_live_month=3, confidence_level=confidence
        )

    def test_add_initiative(self):
        init = self._add_initiative()
        assert init.initiative_id == "init1"
        assert init.confidence_level == "high"

    def test_add_initiative_negative_hours_raises(self):
        with pytest.raises(ValueError, match="annual_hours_saved"):
            self.bcb.add_initiative("i1", "Test", "Finance", -100, 45.0, 50000, 10000, 3, "high")

    def test_add_initiative_negative_rate_raises(self):
        with pytest.raises(ValueError, match="avg_hourly_rate"):
            self.bcb.add_initiative("i1", "Test", "Finance", 100, -5.0, 50000, 10000, 3, "high")

    def test_add_initiative_negative_cost_raises(self):
        with pytest.raises(ValueError, match="implementation_cost"):
            self.bcb.add_initiative("i1", "Test", "Finance", 100, 45.0, -100, 10000, 3, "high")

    def test_add_initiative_zero_go_live_month_raises(self):
        with pytest.raises(ValueError, match="go_live_month"):
            self.bcb.add_initiative("i1", "Test", "Finance", 100, 45.0, 50000, 10000, 0, "high")

    def test_add_initiative_invalid_confidence_raises(self):
        with pytest.raises(ValueError):
            self.bcb.add_initiative("i1", "Test", "Finance", 100, 45.0, 50000, 10000, 3, "certain")

    def test_compute_annual_benefit_high_confidence(self):
        self._add_initiative("high")
        benefit = self.bcb.compute_annual_benefit("init1")
        assert benefit == 2000 * 45.0 * 1.0  # 90000

    def test_compute_annual_benefit_medium_confidence(self):
        self._add_initiative("medium")
        benefit = self.bcb.compute_annual_benefit("init1")
        assert benefit == pytest.approx(2000 * 45.0 * 0.75)

    def test_compute_annual_benefit_low_confidence(self):
        self._add_initiative("low")
        benefit = self.bcb.compute_annual_benefit("init1")
        assert benefit == pytest.approx(2000 * 45.0 * 0.5)

    def test_compute_annual_benefit_unknown_raises(self):
        with pytest.raises(KeyError):
            self.bcb.compute_annual_benefit("ghost")

    def test_compute_net_annual_benefit(self):
        self._add_initiative()
        net = self.bcb.compute_net_annual_benefit("init1")
        assert net == pytest.approx(90000 - 10000)  # 80000

    def test_compute_payback_months(self):
        self._add_initiative()
        payback = self.bcb.compute_payback_months("init1")
        # Net monthly benefit = 80000/12 ≈ 6666.67
        # Payback = 50000/6666.67 + 3 ≈ 7.5 + 3 = ~10.5
        assert payback is not None
        assert payback > 3.0  # At least go_live_month

    def test_compute_payback_none_when_no_benefit(self):
        self.bcb.add_initiative("i1", "Zero Benefit", "Finance",
                                 annual_hours_saved=0, avg_hourly_rate=45.0,
                                 implementation_cost=10000, ongoing_annual_cost=5000,
                                 go_live_month=1, confidence_level="high")
        payback = self.bcb.compute_payback_months("i1")
        assert payback is None

    def test_compute_3year_npv_positive_for_high_benefit(self):
        self._add_initiative()
        npv = self.bcb.compute_3year_npv("init1")
        assert npv > 0

    def test_compute_3year_npv_unknown_raises(self):
        with pytest.raises(KeyError):
            self.bcb.compute_3year_npv("ghost")

    def test_negative_discount_rate_raises(self):
        with pytest.raises(ValueError):
            BusinessCaseBuilder(discount_rate_annual=-0.01)

    def test_get_portfolio_summary(self):
        self._add_initiative()
        summary = self.bcb.get_portfolio_summary()
        assert summary["total_initiatives"] == 1
        assert summary["total_implementation_investment"] == 50000
        assert summary["total_annual_benefit_adjusted"] == 90000

    def test_rank_by_npv_sorted_descending(self):
        self._add_initiative()
        self.bcb.add_initiative("init2", "Small", "Operations",
                                 annual_hours_saved=100, avg_hourly_rate=30.0,
                                 implementation_cost=5000, ongoing_annual_cost=1000,
                                 go_live_month=1, confidence_level="medium")
        ranked = self.bcb.rank_by_npv()
        assert ranked[0]["3year_npv"] >= ranked[1]["3year_npv"]
        assert ranked[0]["rank"] == 1


# ===========================================================================
# AIGovernanceFramework
# ===========================================================================

class TestAIGovernanceFramework:

    def setup_method(self):
        self.gov = AIGovernanceFramework()

    def _register_basic(self):
        self.gov.register_use_case(
            "uc1", "Invoice AI", "Finance",
            data_sensitivity="medium", decision_automation_level="augmented",
            regulatory_exposure=False, third_party_data=False
        )

    def test_register_use_case(self):
        self._register_basic()
        assert "uc1" in self.gov.use_cases

    def test_register_invalid_data_sensitivity_raises(self):
        with pytest.raises(ValueError, match="data_sensitivity"):
            self.gov.register_use_case("uc1", "Test", "Finance", "ultra_high",
                                        "assisted", False, False)

    def test_register_invalid_automation_level_raises(self):
        with pytest.raises(ValueError, match="decision_automation_level"):
            self.gov.register_use_case("uc1", "Test", "Finance", "low",
                                        "fully_autonomous", False, False)

    def test_compute_risk_score_no_extras(self):
        self._register_basic()
        # medium=3, augmented=3, no_regulatory=0, no_third_party=0 → 6
        score = self.gov.compute_risk_score("uc1")
        assert score == 6.0

    def test_compute_risk_score_with_all_extras(self):
        self.gov.register_use_case("uc2", "HR AI", "People", "critical",
                                    "automated", True, True)
        # critical=10, automated=6, regulatory=3, third_party=2 → 21
        score = self.gov.compute_risk_score("uc2")
        assert score == 21.0

    def test_compute_risk_score_unknown_raises(self):
        with pytest.raises(KeyError):
            self.gov.compute_risk_score("ghost")

    def test_get_risk_tier_low(self):
        self.gov.register_use_case("uc_low", "Low Risk", "Finance", "low",
                                    "assisted", False, False)
        # low=1, assisted=1 → 2 → low tier
        assert self.gov.get_risk_tier("uc_low") == "low"

    def test_get_risk_tier_medium(self):
        self._register_basic()
        # score=6 → medium
        assert self.gov.get_risk_tier("uc1") == "medium"

    def test_get_risk_tier_high(self):
        self.gov.register_use_case("uc_high", "High Risk", "Legal", "critical",
                                    "automated", True, True)
        assert self.gov.get_risk_tier("uc_high") == "high"

    def test_run_responsible_ai_checklist_all_pass(self):
        self._register_basic()
        result = self.gov.run_responsible_ai_checklist(
            "uc1", True, True, True, True, True
        )
        assert result["overall"] == "approved"
        assert result["passed"] == 5

    def test_run_responsible_ai_checklist_all_fail(self):
        self._register_basic()
        result = self.gov.run_responsible_ai_checklist(
            "uc1", False, False, False, False, False
        )
        assert result["overall"] == "blocked"
        assert result["passed"] == 0

    def test_run_responsible_ai_checklist_conditional(self):
        self._register_basic()
        result = self.gov.run_responsible_ai_checklist(
            "uc1", True, True, True, False, False
        )
        assert result["overall"] == "conditional"

    def test_run_checklist_unknown_raises(self):
        with pytest.raises(KeyError):
            self.gov.run_responsible_ai_checklist("ghost", True, True, True, True, True)

    def test_add_mitigation_action(self):
        self._register_basic()
        self.gov.add_mitigation_action("uc1", "Conduct bias audit before deployment")
        assert len(self.gov.use_cases["uc1"].mitigation_actions) == 1

    def test_add_mitigation_unknown_raises(self):
        with pytest.raises(KeyError):
            self.gov.add_mitigation_action("ghost", "action")

    def test_get_high_risk_use_cases(self):
        self.gov.register_use_case("uc_high", "HR Decision AI", "People", "critical",
                                    "automated", True, True)
        self._register_basic()
        high_risk = self.gov.get_high_risk_use_cases()
        assert len(high_risk) == 1
        assert high_risk[0].use_case_id == "uc_high"

    def test_get_portfolio_risk_summary(self):
        self._register_basic()
        self.gov.register_use_case("uc_low", "Low Risk", "Finance", "low",
                                    "assisted", False, False)
        summary = self.gov.get_portfolio_risk_summary()
        assert summary["total_use_cases"] == 2
        assert summary["risk_tiers"]["medium"] == 1
        assert summary["risk_tiers"]["low"] == 1

    def test_approved_count_in_summary(self):
        self._register_basic()
        self.gov.run_responsible_ai_checklist("uc1", True, True, True, True, True)
        summary = self.gov.get_portfolio_risk_summary()
        assert summary["approved"] == 1
