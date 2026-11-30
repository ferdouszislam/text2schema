"""Expose the verifier pipeline under its existing Python package name."""

from pathlib import Path


__path__ = [str(Path(__file__).resolve().with_name("verifier-pipeline"))]
