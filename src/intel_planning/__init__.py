"""Intel Planning public package API."""

from .options import PlanOption, OptionComparison, compare_options
from .timeline import HashChain, TimelineRecord, GENESIS_HASH
from .evidence import snapshot_files, verify_manifest, manifest_digest
from .memory import ProjectMemory
from .learning import LearningEvent, OutcomeLearner
from .execution import Action, ActionResult, ActionExecutor
from .adaptive import AdaptiveOutcome, IntegrityLedger, BenchmarkCase, AdaptivePlanningController
from .selector import SelectionRequest, SelectionEvidence, AttributeSelection, select_attributes, VALID_LENSES
from .context import ContextAssembler, ContextBundle, ContextItem
from .prompt_compiler import PromptCompiler, PromptCompilation, PromptSection, PROMPT_PROFILES
from .workflow_blocks import WorkflowBlock, WORKFLOW_BLOCKS, get_workflow_block
from .result_tuning import (ResultTuner, TuningProfile, TuningReport, TuningIssue, TUNING_PROFILES, tune_markdown)
from .profiles import (PlanningProfile, TaskingProfile, PLANNING_PROFILES, TASKING_PROFILES,
                       get_planning_profile, get_tasking_profile, recommend_profiles)
from .tags import validate_tags
from .discovery import discover_skills
from .predictive import Forecast, forecast
from .diagrams import dependency_diagram, gantt_diagram
from .graphs import GraphNode, GraphEdge, GraphAnalysis, GraphEngine, analyze_graph, BUILTIN_ENGINES
from .visual_report import prepare_report, render_report, build_report
from .config import load_and_validate_config, ConfigValidationError
from .config_schema import SPEC_PLAN_SCHEMA, EXAMPLE_CONFIG
from .mcp.presets import MCP_PRESETS, INTEL_PLANNING_PRESETS, ALLOWED_STDIO_COMMANDS, UNSAFE_ARG_PATTERNS
from .mcp.validation import is_command_allowed, are_args_safe, validate_stdio_server, find_preset, prepare_preset_install
from .mcp.router import list_presets, install_preset

__all__ = [
    "SelectionRequest", "SelectionEvidence", "AttributeSelection", "select_attributes", "VALID_LENSES",
    "ContextAssembler", "ContextBundle", "ContextItem",
    "PromptCompiler", "PromptCompilation", "PromptSection", "PROMPT_PROFILES",
    "WorkflowBlock", "WORKFLOW_BLOCKS", "get_workflow_block",
    "ResultTuner",
    "TuningProfile",
    "TuningReport",
    "TuningIssue",
    "TUNING_PROFILES",
    "tune_markdown",
    "PlanOption",
    "OptionComparison",
    "compare_options",
    "HashChain",
    "snapshot_files",
    "verify_manifest",
    "manifest_digest",
    "ProjectMemory",
    "LearningEvent", "OutcomeLearner", "Action", "ActionResult", "ActionExecutor",
    "AdaptiveOutcome", "IntegrityLedger", "BenchmarkCase", "AdaptivePlanningController",
    "PlanningProfile",
    "TaskingProfile",
    "PLANNING_PROFILES",
    "TASKING_PROFILES",
    "get_planning_profile",
    "get_tasking_profile",
    "recommend_profiles",
    "TimelineRecord",
    "GENESIS_HASH",
    "validate_tags",
    "discover_skills",
    "Forecast",
    "forecast",
    "dependency_diagram",
    "gantt_diagram",
    "GraphNode", "GraphEdge", "GraphAnalysis", "GraphEngine", "analyze_graph", "BUILTIN_ENGINES",
    "prepare_report", "render_report", "build_report",
    "load_and_validate_config",
    "ConfigValidationError",
    "SPEC_PLAN_SCHEMA",
    "EXAMPLE_CONFIG",
    "MCP_PRESETS",
    "INTEL_PLANNING_PRESETS",
    "ALLOWED_STDIO_COMMANDS",
    "UNSAFE_ARG_PATTERNS",
    "is_command_allowed",
    "are_args_safe",
    "validate_stdio_server",
    "find_preset",
    "prepare_preset_install",
    "list_presets",
    "install_preset",
]

__version__ = "0.4.0"
