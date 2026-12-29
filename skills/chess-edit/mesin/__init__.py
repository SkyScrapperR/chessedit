"""Mesin chess-edit di atas Blender (paket pip bpy). Di naskah cukup: from mesin import *"""
import math, random
import numpy as np
from .film import Film, letup_waktu
try:
    import bpy
except ImportError:
    bpy = None
if bpy is not None:
    from .dasar import *
    from .benda import *
    from .benda import _HIDUP as HIDUP, _butir
    from .pahat import *
    from .papan import *
    from .dunia import *
    from . import benda as B, dasar as A
    from mathutils import Vector, Matrix, Euler
VERSI = '2.2'
