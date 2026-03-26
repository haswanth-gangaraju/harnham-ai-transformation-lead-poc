"""
AI Transformation Lead — Harnham POC
Pure Python, stdlib only. No external dependencies.

Modules:
  WorkflowMappingEngine       — Current-state and target-state workflow documentation
  AIOpportunityPrioritiser    — Score and rank AI/automation opportunities by impact and feasibility
  AIProductivityRoadmapPlanner — 12-18 month AI roadmap with milestones and workstreams
  BusinessCaseBuilder          — Quantify productivity gains and ROI for AI initiatives
  AIGovernanceFramework        — Risk assessment, responsible AI checks, compliance tracking
"""

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


# ---------------------------------------------------------------------------
# 1. WorkflowMappingEngine
# ---------------------------------------------------------------------------

@dataclass
class WorkflowStep:
    step_id: str
    name: str
    owner: str
    duration_minutes: float
    is_manual: bool
    pain_points: List[str] = field(default_factory=list)
    inputs: List[str] = field(default_factory=list)
    outputs: List[str] = field(default_factory=list)


@dataclass
class WorkflowMap:
    workflow_id: str
    name: str
    function: str       # e.g., "Marketing", "Legal", "Finance", "People", "Operations"
    steps: List[WorkflowStep] = field(default_factory=list)
    target_state_notes: str = ""


class WorkflowMappingEngine:
    """
    Documents current-state and target-state workflows.
    Computes automation potential and inefficiency metrics.
    """

    VALID_FUNCTIONS = {"Marketing", "Legal", "Finance", "People", "Operations"}

    def __init__(self):
        self.workflows: Dict[str, WorkflowMap] = {}

    def register_workflow(self, workflow_id: str, name: str, function: str) -> WorkflowMap:
        if function not in self.VALID_FUNCTIONS:
            raise ValueError(f"function must be one of {self.VALID_FUNCTIONS}, got: '{function}'")
        wf = WorkflowMap(workflow_id=workflow_id, name=name, function=function)
        self.workflows[workflow_id] = wf
        return wf

    def add_step(self, workflow_id: str, step_id: str, name: str, owner: str,
                 duration_minutes: float, is_manual: bool,
                 pain_points: Optional[List[str]] = None,
                 inputs: Optional[List[str]] = None,
                 outputs: Optional[List[str]] = None) -> WorkflowStep:
        if workflow_id not in self.workflows:
            raise KeyError(f"Workflow '{workflow_id}' not registered")
        if duration_minutes < 0:
            raise ValueError("duration_minutes must be >= 0")
        step = WorkflowStep(
            step_id=step_id, name=name, owner=owner,
            duration_minutes=duration_minutes, is_manual=is_manual,
            pain_points=pain_points or [],
            inputs=inputs or [],
            outputs=outputs or [],
        )
        self.workflows[workflow_id].steps.append(step)
        return step

    def set_target_state(self, workflow_id: str, notes: str):
        if workflow_id not in self.workflows:
            raise KeyError(f"Workflow '{workflow_id}' not registered")
        self.workflows[workflow_id].target_state_notes = notes

    def compute_automation_potential(self, workflow_id: str) -> Dict[str, Any]:
        """
        Returns metrics for the workflow:
          - total_minutes: sum of all step durations
          - manual_minutes: sum of manual step durations
          - automation_potential_pct: manual_minutes / total_minutes
          - num_pain_points: total pain points across steps
        """
        if workflow_id not in self.workflows:
            raise KeyError(f"Workflow '{workflow_id}' not found")
        wf = self.workflows[workflow_id]
        if not wf.steps:
            return {
                "workflow": workflow_id, "total_minutes": 0.0,
                "manual_minutes": 0.0, "automation_potential_pct": 0.0,
                "num_pain_points": 0,
                "has_target_state": bool(wf.target_state_notes),
            }
        total = sum(s.duration_minutes for s in wf.steps)
        manual = sum(s.duration_minutes for s in wf.steps if s.is_manual)
        pain = sum(len(s.pain_points) for s in wf.steps)
        return {
            "workflow": workflow_id,
            "total_minutes": round(total, 2),
            "manual_minutes": round(manual, 2),
            "automation_potential_pct": round(manual / total * 100 if total > 0 else 0.0, 2),
            "num_pain_points": pain,
            "has_target_state": bool(wf.target_state_notes),
        }

    def get_workflows_by_function(self, function: str) -> List[WorkflowMap]:
        return [wf for wf in self.workflows.values() if wf.function == function]

    def get_function_summary(self) -> Dict[str, Any]:
        summary: Dict[str, List[str]] = {}
        for wf in self.workflows.values():
            summary.setdefault(wf.function, []).append(wf.workflow_id)
        return {"functions": summary, "total_workflows": len(self.workflows)}


# ---------------------------------------------------------------------------
# 2. AIOpportunityPrioritiser
# ---------------------------------------------------------------------------

@dataclass
class AIOpportunity:
    opportunity_id: str
    name: str
    function: str
    workflow_id: str
    productivity_gain_estimate_pct: float
    feasibility_score: float     # 0-10: data readiness, technical complexity, change resistance
    strategic_alignment: float   # 0-10: fit with org AI strategy
    implementation_effort: str   # "low", "medium", "high"
    tooling_category: str        # "llm", "rpa", "workflow_automation", "analytics", "other"
    priority_score: float = 0.0


class AIOpportunityPrioritiser:
    """
    Scores and ranks AI/automation opportunities.
    Priority = f(productivity_gain, feasibility, strategic_alignment, effort).
    """

    EFFORT_WEIGHTS = {"low": 1.0, "medium": 0.7, "high": 0.4}

    def __init__(self):
        self.opportunities: Dict[str, AIOpportunity] = {}

    def register_opportunity(self, opportunity_id: str, name: str, function: str,
                              workflow_id: str, productivity_gain_estimate_pct: float,
                              feasibility_score: float, strategic_alignment: float,
                              implementation_effort: str,
                              tooling_category: str) -> AIOpportunity:
        if not 0.0 <= feasibility_score <= 10.0:
            raise ValueError("feasibility_score must be in [0, 10]")
        if not 0.0 <= strategic_alignment <= 10.0:
            raise ValueError("strategic_alignment must be in [0, 10]")
        if implementation_effort not in self.EFFORT_WEIGHTS:
            raise ValueError(f"implementation_effort must be 'low', 'medium', or 'high'")
        if productivity_gain_estimate_pct < 0:
            raise ValueError("productivity_gain_estimate_pct must be >= 0")
        opp = AIOpportunity(
            opportunity_id=opportunity_id, name=name, function=function,
            workflow_id=workflow_id,
            productivity_gain_estimate_pct=productivity_gain_estimate_pct,
            feasibility_score=feasibility_score,
            strategic_alignment=strategic_alignment,
            implementation_effort=implementation_effort,
            tooling_category=tooling_category,
        )
        self.opportunities[opportunity_id] = opp
        return opp

    def compute_priority_scores(self) -> List[AIOpportunity]:
        """
        Priority score = (productivity_gain_norm * 0.4)
                       + (feasibility_score/10 * 0.35)
                       + (strategic_alignment/10 * 0.25)
                       * effort_multiplier
        Normalises productivity_gain across all opportunities.
        """
        if not self.opportunities:
            return []
        max_gain = max(o.productivity_gain_estimate_pct for o in self.opportunities.values())
        if max_gain == 0:
            max_gain = 1.0
        for opp in self.opportunities.values():
            gain_norm = opp.productivity_gain_estimate_pct / max_gain
            effort_mult = self.EFFORT_WEIGHTS[opp.implementation_effort]
            raw = (gain_norm * 0.40 + opp.feasibility_score / 10.0 * 0.35
                   + opp.strategic_alignment / 10.0 * 0.25)
            opp.priority_score = round(raw * effort_mult * 100, 2)

        ranked = sorted(self.opportunities.values(), key=lambda x: -x.priority_score)
        return ranked

    def get_top_opportunities(self, n: int = 5) -> List[Dict[str, Any]]:
        ranked = self.compute_priority_scores()
        return [
            {
                "rank": i + 1,
                "opportunity": o.opportunity_id,
                "name": o.name,
                "function": o.function,
                "priority_score": o.priority_score,
                "tooling_category": o.tooling_category,
                "productivity_gain_pct": o.productivity_gain_estimate_pct,
                "implementation_effort": o.implementation_effort,
            }
            for i, o in enumerate(ranked[:n])
        ]

    def get_by_function(self, function: str) -> List[AIOpportunity]:
        opps = [o for o in self.opportunities.values() if o.function == function]
        return sorted(opps, key=lambda x: -x.priority_score)

    def get_by_tooling_category(self, category: str) -> List[AIOpportunity]:
        return [o for o in self.opportunities.values() if o.tooling_category == category]

    def get_quick_wins(self, min_priority_score: float = 60.0) -> List[AIOpportunity]:
        """Quick wins: high score + low effort."""
        self.compute_priority_scores()
        return [
            o for o in self.opportunities.values()
            if o.priority_score >= min_priority_score and o.implementation_effort == "low"
        ]


# ---------------------------------------------------------------------------
# 3. AIProductivityRoadmapPlanner
# ---------------------------------------------------------------------------

@dataclass
class RoadmapMilestone:
    milestone_id: str
    name: str
    month: int              # 1-18
    workstream: str
    deliverables: List[str]
    dependencies: List[str] = field(default_factory=list)
    status: str = "planned"  # "planned", "in_progress", "completed", "at_risk"


class AIProductivityRoadmapPlanner:
    """
    Builds and manages a 12-18 month AI productivity roadmap.
    Tracks milestones, workstreams, and dependencies.
    """

    VALID_WORKSTREAMS = {
        "discovery", "foundation", "quick_wins", "scaled_deployment",
        "governance", "change_management", "measurement"
    }

    def __init__(self, roadmap_name: str, horizon_months: int = 18):
        if horizon_months < 1:
            raise ValueError("horizon_months must be >= 1")
        self.roadmap_name = roadmap_name
        self.horizon_months = horizon_months
        self.milestones: Dict[str, RoadmapMilestone] = {}

    def add_milestone(self, milestone_id: str, name: str, month: int,
                      workstream: str, deliverables: List[str],
                      dependencies: Optional[List[str]] = None) -> RoadmapMilestone:
        if not 1 <= month <= self.horizon_months:
            raise ValueError(f"month must be between 1 and {self.horizon_months}, got {month}")
        if workstream not in self.VALID_WORKSTREAMS:
            raise ValueError(f"workstream must be one of {self.VALID_WORKSTREAMS}")
        if not deliverables:
            raise ValueError("deliverables must not be empty")
        m = RoadmapMilestone(
            milestone_id=milestone_id, name=name, month=month,
            workstream=workstream, deliverables=deliverables,
            dependencies=dependencies or [],
        )
        self.milestones[milestone_id] = m
        return m

    def update_milestone_status(self, milestone_id: str, status: str):
        if milestone_id not in self.milestones:
            raise KeyError(f"Milestone '{milestone_id}' not found")
        valid = {"planned", "in_progress", "completed", "at_risk"}
        if status not in valid:
            raise ValueError(f"status must be one of {valid}")
        self.milestones[milestone_id].status = status

    def get_milestones_by_month(self, month: int) -> List[RoadmapMilestone]:
        return [m for m in self.milestones.values() if m.month == month]

    def get_milestones_by_workstream(self, workstream: str) -> List[RoadmapMilestone]:
        return [m for m in self.milestones.values() if m.workstream == workstream]

    def check_dependency_violations(self) -> List[str]:
        """
        Returns list of violations where a dependency milestone has a later month
        than the dependent milestone.
        """
        violations = []
        for m in self.milestones.values():
            for dep_id in m.dependencies:
                if dep_id not in self.milestones:
                    violations.append(f"{m.milestone_id} depends on unknown milestone '{dep_id}'")
                    continue
                dep = self.milestones[dep_id]
                if dep.month > m.month:
                    violations.append(
                        f"{m.milestone_id} (month {m.month}) depends on "
                        f"{dep_id} (month {dep.month}) — dependency comes after"
                    )
        return violations

    def get_roadmap_summary(self) -> Dict[str, Any]:
        workstreams: Dict[str, int] = {}
        status_counts: Dict[str, int] = {}
        for m in self.milestones.values():
            workstreams[m.workstream] = workstreams.get(m.workstream, 0) + 1
            status_counts[m.status] = status_counts.get(m.status, 0) + 1
        return {
            "roadmap": self.roadmap_name,
            "horizon_months": self.horizon_months,
            "total_milestones": len(self.milestones),
            "milestones_by_workstream": workstreams,
            "milestones_by_status": status_counts,
        }

    def get_phase_overview(self) -> Dict[str, List[str]]:
        """Groups milestones into discovery (1-3), implementation (4-12), scale (13-18)."""
        phases: Dict[str, List[str]] = {"discovery": [], "implementation": [], "scale": []}
        for m in self.milestones.values():
            if m.month <= 3:
                phases["discovery"].append(m.milestone_id)
            elif m.month <= 12:
                phases["implementation"].append(m.milestone_id)
            else:
                phases["scale"].append(m.milestone_id)
        return phases


# ---------------------------------------------------------------------------
# 4. BusinessCaseBuilder
# ---------------------------------------------------------------------------

@dataclass
class ProductivityInitiative:
    initiative_id: str
    name: str
    function: str
    annual_hours_saved: float
    avg_hourly_rate: float
    implementation_cost: float
    ongoing_annual_cost: float
    go_live_month: int
    confidence_level: str  # "low", "medium", "high"


class BusinessCaseBuilder:
    """
    Quantifies productivity gains and ROI for AI transformation initiatives.
    Computes NPV, payback period, and confidence-weighted impact.
    """

    CONFIDENCE_MULTIPLIERS = {"low": 0.5, "medium": 0.75, "high": 1.0}

    def __init__(self, discount_rate_annual: float = 0.08):
        if discount_rate_annual < 0:
            raise ValueError("discount_rate_annual must be >= 0")
        self.discount_rate_annual = discount_rate_annual
        self.initiatives: Dict[str, ProductivityInitiative] = {}

    def add_initiative(self, initiative_id: str, name: str, function: str,
                       annual_hours_saved: float, avg_hourly_rate: float,
                       implementation_cost: float, ongoing_annual_cost: float,
                       go_live_month: int, confidence_level: str) -> ProductivityInitiative:
        if annual_hours_saved < 0:
            raise ValueError("annual_hours_saved must be >= 0")
        if avg_hourly_rate < 0:
            raise ValueError("avg_hourly_rate must be >= 0")
        if implementation_cost < 0:
            raise ValueError("implementation_cost must be >= 0")
        if go_live_month < 1:
            raise ValueError("go_live_month must be >= 1")
        if confidence_level not in self.CONFIDENCE_MULTIPLIERS:
            raise ValueError("confidence_level must be 'low', 'medium', or 'high'")
        init = ProductivityInitiative(
            initiative_id=initiative_id, name=name, function=function,
            annual_hours_saved=annual_hours_saved, avg_hourly_rate=avg_hourly_rate,
            implementation_cost=implementation_cost,
            ongoing_annual_cost=ongoing_annual_cost,
            go_live_month=go_live_month,
            confidence_level=confidence_level,
        )
        self.initiatives[initiative_id] = init
        return init

    def compute_annual_benefit(self, initiative_id: str) -> float:
        """Confidence-adjusted annual benefit = hours_saved * hourly_rate * confidence."""
        if initiative_id not in self.initiatives:
            raise KeyError(f"Initiative '{initiative_id}' not found")
        init = self.initiatives[initiative_id]
        conf = self.CONFIDENCE_MULTIPLIERS[init.confidence_level]
        return init.annual_hours_saved * init.avg_hourly_rate * conf

    def compute_net_annual_benefit(self, initiative_id: str) -> float:
        return self.compute_annual_benefit(initiative_id) - self.initiatives[initiative_id].ongoing_annual_cost

    def compute_payback_months(self, initiative_id: str) -> Optional[float]:
        """Returns payback period in months, or None if net benefit <= 0."""
        init = self.initiatives[initiative_id]
        net_monthly = self.compute_net_annual_benefit(initiative_id) / 12.0
        if net_monthly <= 0:
            return None
        return round(init.implementation_cost / net_monthly + init.go_live_month, 2)

    def compute_3year_npv(self, initiative_id: str) -> float:
        """
        3-year NPV discounted at self.discount_rate_annual.
        Cash flows: -implementation_cost at month go_live_month,
                    then net monthly benefit from go_live_month to 36.
        """
        if initiative_id not in self.initiatives:
            raise KeyError(f"Initiative '{initiative_id}' not found")
        init = self.initiatives[initiative_id]
        net_annual = self.compute_net_annual_benefit(initiative_id)
        monthly_rate = (1 + self.discount_rate_annual) ** (1 / 12) - 1
        npv = -init.implementation_cost / ((1 + monthly_rate) ** init.go_live_month)
        monthly_benefit = net_annual / 12.0
        for month in range(init.go_live_month, 37):
            npv += monthly_benefit / ((1 + monthly_rate) ** month)
        return round(npv, 2)

    def get_portfolio_summary(self) -> Dict[str, Any]:
        total_investment = sum(i.implementation_cost for i in self.initiatives.values())
        total_annual_benefit = sum(
            self.compute_annual_benefit(iid) for iid in self.initiatives
        )
        total_npv = sum(self.compute_3year_npv(iid) for iid in self.initiatives)
        return {
            "total_initiatives": len(self.initiatives),
            "total_implementation_investment": round(total_investment, 2),
            "total_annual_benefit_adjusted": round(total_annual_benefit, 2),
            "total_3year_npv": round(total_npv, 2),
            "portfolio_roi_pct": round(
                (total_npv / total_investment * 100) if total_investment > 0 else 0.0, 2
            ),
        }

    def rank_by_npv(self) -> List[Dict[str, Any]]:
        ranked = sorted(
            self.initiatives.keys(),
            key=lambda iid: -self.compute_3year_npv(iid)
        )
        return [
            {
                "rank": i + 1,
                "initiative": iid,
                "name": self.initiatives[iid].name,
                "3year_npv": self.compute_3year_npv(iid),
                "payback_months": self.compute_payback_months(iid),
                "confidence": self.initiatives[iid].confidence_level,
            }
            for i, iid in enumerate(ranked)
        ]


# ---------------------------------------------------------------------------
# 5. AIGovernanceFramework
# ---------------------------------------------------------------------------

@dataclass
class AIUseCase:
    use_case_id: str
    name: str
    function: str
    data_sensitivity: str      # "low", "medium", "high", "critical"
    decision_automation_level: str  # "assisted", "augmented", "automated"
    regulatory_exposure: bool
    third_party_data: bool
    risk_score: float = 0.0
    approved: Optional[bool] = None
    mitigation_actions: List[str] = field(default_factory=list)


class AIGovernanceFramework:
    """
    Risk assessment, responsible AI checks, and compliance tracking
    for AI transformation initiatives.
    """

    DATA_SENSITIVITY_SCORES = {"low": 1, "medium": 3, "high": 6, "critical": 10}
    AUTOMATION_LEVEL_SCORES = {"assisted": 1, "augmented": 3, "automated": 6}

    def __init__(self):
        self.use_cases: Dict[str, AIUseCase] = {}
        self._checklist_results: Dict[str, Dict[str, bool]] = {}

    def register_use_case(self, use_case_id: str, name: str, function: str,
                          data_sensitivity: str, decision_automation_level: str,
                          regulatory_exposure: bool,
                          third_party_data: bool) -> AIUseCase:
        if data_sensitivity not in self.DATA_SENSITIVITY_SCORES:
            raise ValueError(f"data_sensitivity must be one of {list(self.DATA_SENSITIVITY_SCORES.keys())}")
        if decision_automation_level not in self.AUTOMATION_LEVEL_SCORES:
            raise ValueError(f"decision_automation_level must be one of {list(self.AUTOMATION_LEVEL_SCORES.keys())}")
        uc = AIUseCase(
            use_case_id=use_case_id, name=name, function=function,
            data_sensitivity=data_sensitivity,
            decision_automation_level=decision_automation_level,
            regulatory_exposure=regulatory_exposure,
            third_party_data=third_party_data,
        )
        self.use_cases[use_case_id] = uc
        return uc

    def compute_risk_score(self, use_case_id: str) -> float:
        """
        Risk score = data_sensitivity_score + automation_score
                   + 3 if regulatory_exposure + 2 if third_party_data
        Max possible: 10 + 6 + 3 + 2 = 21
        """
        if use_case_id not in self.use_cases:
            raise KeyError(f"Use case '{use_case_id}' not found")
        uc = self.use_cases[use_case_id]
        score = (self.DATA_SENSITIVITY_SCORES[uc.data_sensitivity]
                 + self.AUTOMATION_LEVEL_SCORES[uc.decision_automation_level]
                 + (3 if uc.regulatory_exposure else 0)
                 + (2 if uc.third_party_data else 0))
        uc.risk_score = float(score)
        return uc.risk_score

    def get_risk_tier(self, use_case_id: str) -> str:
        """Returns 'low' (<= 5), 'medium' (6-12), 'high' (> 12)."""
        score = self.compute_risk_score(use_case_id)
        if score <= 5:
            return "low"
        elif score <= 12:
            return "medium"
        else:
            return "high"

    def run_responsible_ai_checklist(self, use_case_id: str,
                                     has_bias_review: bool,
                                     has_explainability_plan: bool,
                                     has_human_override: bool,
                                     has_data_privacy_review: bool,
                                     has_audit_trail: bool) -> Dict[str, Any]:
        """
        Runs a responsible AI checklist. Returns pass/fail per item and overall result.
        """
        if use_case_id not in self.use_cases:
            raise KeyError(f"Use case '{use_case_id}' not found")
        checks = {
            "bias_review": has_bias_review,
            "explainability_plan": has_explainability_plan,
            "human_override": has_human_override,
            "data_privacy_review": has_data_privacy_review,
            "audit_trail": has_audit_trail,
        }
        self._checklist_results[use_case_id] = checks
        passed = sum(checks.values())
        total = len(checks)
        overall = "approved" if passed == total else ("conditional" if passed >= 3 else "blocked")
        self.use_cases[use_case_id].approved = (overall == "approved")
        return {
            "use_case": use_case_id,
            "checks": checks,
            "passed": passed,
            "total": total,
            "overall": overall,
        }

    def add_mitigation_action(self, use_case_id: str, action: str):
        if use_case_id not in self.use_cases:
            raise KeyError(f"Use case '{use_case_id}' not found")
        self.use_cases[use_case_id].mitigation_actions.append(action)

    def get_high_risk_use_cases(self) -> List[AIUseCase]:
        return [uc for uc in self.use_cases.values() if self.get_risk_tier(uc.use_case_id) == "high"]

    def get_portfolio_risk_summary(self) -> Dict[str, Any]:
        tiers: Dict[str, int] = {"low": 0, "medium": 0, "high": 0}
        for uc in self.use_cases.values():
            tiers[self.get_risk_tier(uc.use_case_id)] += 1
        approved = sum(1 for uc in self.use_cases.values() if uc.approved is True)
        blocked = sum(1 for uc in self.use_cases.values() if uc.approved is False)
        return {
            "total_use_cases": len(self.use_cases),
            "risk_tiers": tiers,
            "approved": approved,
            "blocked": blocked,
            "pending_review": len(self.use_cases) - approved - blocked,
        }
