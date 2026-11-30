"""Expose the base pipeline as a Python package."""

from pathlib import Path


__path__ = [str(Path(__file__).resolve().with_name("base-pipeline"))]
