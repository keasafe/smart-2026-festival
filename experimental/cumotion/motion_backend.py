"""Select the GPU backend for existing scripts with SMART_USE_CUMOTION=1."""
import os


def gpu_pipeline(original):
    return 'cumotion' if os.environ.get('SMART_USE_CUMOTION') == '1' else original


def gpu_planner(original):
    if os.environ.get('SMART_USE_CUMOTION') != '1':
        return original
    # Preserve path semantics. CIRC is explicitly rejected by the GPU plugin.
    return original if original in ('LIN', 'CIRC') else 'cuMotion'
