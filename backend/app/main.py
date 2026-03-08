"""Service entry placeholder for local module execution.

This backend foundation is dependency-light for offline development environments.
"""

from routes.fit import FitRequest, fit_assess

__all__ = ["FitRequest", "fit_assess"]
