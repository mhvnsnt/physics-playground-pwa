"""Prelude for ORIGINAL-02 build: import MPFB from the cloned source tree so
build_original_02.py's dynamic_import finds it in sys.modules.
This avoids the extension-install step and the build script's fallback
(which references HERE before it is defined). Run as the FIRST --python
script, then build_original_02.py as the second.
"""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "tools-src", "src"))
import mpfb.services.humanservice  # noqa: F401
import mpfb.services.targetservice  # noqa: F401
import mpfb.entities.objectproperties  # noqa: F401
import mpfb.services.locationservice  # noqa: F401
print("MPFB_PRELUDE_OK", flush=True)
