"""Guided practice for this day — run:  python practice.py   (check | hint | reset)"""
import importlib.util
import os
import sys

_here = os.path.dirname(os.path.abspath(__file__))
_engine_path = os.path.join(_here, "..", "..", "practice.py")
_spec = importlib.util.spec_from_file_location("_practice_engine", _engine_path)
_engine = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_engine)

if __name__ == "__main__":
    _engine.main(sys.argv[1:], day_folder=_here)
