"""The three ways of producing SQL that the experiments compare."""
from __future__ import annotations

from .agent import run_agent
from .common import MethodResult
from .fixed import run_fixed
from .refine import run_refine

METHODS = {"fixed": run_fixed, "refine": run_refine, "agent": run_agent}

__all__ = ["METHODS", "MethodResult"]
