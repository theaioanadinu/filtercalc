"""filtercalc — calculator de filtre active Sallen-Key cu componente din seriile E."""
from .design import design_filter, FilterDesign, Stage

__all__ = ["design_filter", "FilterDesign", "Stage"]
__version__ = "0.1.0"
