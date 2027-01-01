"""Tests for Qt binding discovery errors and fallback handling."""

import os
import subprocess
import sys

import pytest


def _run_qtpy_import(script, qt_api=None):
    env = os.environ.copy()
    env.pop("QT_API", None)
    env.pop("FORCE_QT_API", None)
    if qt_api is not None:
        env["QT_API"] = qt_api
    return subprocess.run(
        [sys.executable, "-c", script],
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def test_exception_direct_construction():
    """QtBindingsNotFoundError remains backwards-compatible with no args."""
    result = _run_qtpy_import(
        """
import importlib.abc
import sys

class BlockQt(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        root = fullname.split(".")[0]
        if root in {"PyQt6", "PySide6", "PyQt5", "PySide2"}:
            raise ModuleNotFoundError(f"No module named {fullname!r}", name=fullname)
        return None

sys.meta_path.insert(0, BlockQt())
try:
    import qtpy
except ImportError as exc:
    cls = type(exc)
    plain = cls()
    assert str(plain) == "No Qt bindings could be found", str(plain)
    assert plain.errors == {}
    custom = cls("custom message")
    assert str(custom) == "custom message", str(custom)
    detailed = cls(
        errors={"PyQt6": ModuleNotFoundError("No module named 'PyQt6'")},
        qt_api="pyqt6",
    )
    text = str(detailed)
    assert "No Qt bindings could be found" in text
    assert "QT_API='pyqt6'" in text
    assert "PyQt6" in text
    assert "pip and conda" in text
    print("OK")
else:
    raise AssertionError("Expected QtBindingsNotFoundError")
""",
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "OK"


def test_no_bindings_lists_all_attempts_and_guidance():
    """When no bindings exist, all attempted bindings and advice are shown."""
    result = _run_qtpy_import(
        """
import importlib.abc
import sys

class BlockQt(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        root = fullname.split(".")[0]
        if root in {"PyQt6", "PySide6", "PyQt5", "PySide2"}:
            raise ModuleNotFoundError(f"No module named {fullname!r}", name=fullname)
        return None

sys.meta_path.insert(0, BlockQt())
try:
    import qtpy
except ImportError as exc:
    assert type(exc).__name__ == "QtBindingsNotFoundError"
    msg = str(exc)
    assert "No Qt bindings could be found" in msg
    for pkg in ("PyQt6", "PySide6", "PyQt5", "PySide2"):
        assert pkg in msg, f"Missing {pkg} in {msg!r}"
        assert pkg in exc.errors
    assert "QT_API=" not in msg
    assert "pip and conda" in msg
    print("OK")
else:
    raise AssertionError("Expected QtBindingsNotFoundError")
""",
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "OK"


def test_no_bindings_with_explicit_qt_api():
    """Explicit QT_API is reported along with the bindings attempted."""
    result = _run_qtpy_import(
        """
import importlib.abc
import sys

class BlockQt(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        root = fullname.split(".")[0]
        if root in {"PyQt6", "PySide6", "PyQt5", "PySide2"}:
            raise ModuleNotFoundError(f"No module named {fullname!r}", name=fullname)
        return None

sys.meta_path.insert(0, BlockQt())
try:
    import qtpy
except ImportError as exc:
    assert type(exc).__name__ == "QtBindingsNotFoundError"
    msg = str(exc)
    assert "QT_API='pyqt5'" in msg
    assert list(exc.errors) == ["PyQt5", "PySide2"]
    assert "PyQt5" in msg
    assert "PySide2" in msg
    print("OK")
else:
    raise AssertionError("Expected QtBindingsNotFoundError")
""",
        qt_api="pyqt5",
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "OK"


@pytest.mark.parametrize("binding", ["PyQt6", "PySide6", "PyQt5", "PySide2"])
def test_broken_binding_import_error_is_not_swallowed(binding):
    """Non-ModuleNotFoundError ImportError from a broken install propagates."""
    result = _run_qtpy_import(
        f"""
import importlib.abc
import sys

class BrokenQt(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        root = fullname.split(".")[0]
        if root == {binding!r}:
            raise ImportError("DLL load failed while importing QtCore")
        if root in {{"PyQt6", "PySide6", "PyQt5", "PySide2"}}:
            raise ModuleNotFoundError(f"No module named {{fullname!r}}", name=fullname)
        return None

sys.meta_path.insert(0, BrokenQt())
try:
    import qtpy
except ImportError as exc:
    assert type(exc) is ImportError, f"Got {{type(exc)!r}}: {{exc}}"
    assert "DLL load failed while importing QtCore" in str(exc)
    print("OK")
else:
    raise AssertionError("Expected ImportError")
""",
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "OK"


def test_missing_transitive_dependency_is_not_swallowed():
    """ModuleNotFoundError for a binding's dependency propagates directly."""
    result = _run_qtpy_import(
        """
import importlib.abc
import sys

class BrokenPySide6(importlib.abc.MetaPathFinder):
    def find_spec(self, fullname, path, target=None):
        if fullname.startswith("PySide6"):
            raise ModuleNotFoundError("No module named 'shiboken6'", name="shiboken6")
        if fullname.split(".")[0] in {"PyQt6", "PyQt5", "PySide2"}:
            raise ModuleNotFoundError(f"No module named {fullname!r}", name=fullname)
        return None

sys.meta_path.insert(0, BrokenPySide6())
try:
    import qtpy
except ModuleNotFoundError as exc:
    assert exc.name == "shiboken6"
    print("OK")
else:
    raise AssertionError("Expected ModuleNotFoundError for shiboken6")
""",
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "OK"


@pytest.mark.parametrize("missing_name", ["PyQt6", "PyQt6.QtCore"])
def test_missing_binding_falls_back_with_warning(missing_name):
    """Missing PyQt6 or PyQt6.QtCore falls back to PySide6 and warns."""
    result = _run_qtpy_import(
        f"""
import importlib.abc
import importlib.machinery
import sys
import types
import warnings

class StubFinder(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, fullname, path, target=None):
        if fullname.startswith("PyQt6"):
            raise ModuleNotFoundError(
                "No module named {missing_name!r}",
                name={missing_name!r},
            )
        if fullname in {{"PySide6", "PySide6.QtCore"}}:
            is_pkg = fullname == "PySide6"
            return importlib.machinery.ModuleSpec(fullname, self, is_package=is_pkg)
        if fullname.split(".")[0] in {{"PyQt5", "PySide2"}}:
            raise ModuleNotFoundError(f"No module named {{fullname!r}}", name=fullname)
        return None

    def create_module(self, spec):
        mod = types.ModuleType(spec.name)
        mod.__version__ = "6.5.0"
        return mod

    def exec_module(self, module):
        pass

sys.meta_path.insert(0, StubFinder())
with warnings.catch_warnings(record=True) as caught:
    warnings.simplefilter("always")
    import qtpy

assert qtpy.API == "pyside6"
assert qtpy.PYSIDE6 is True
assert any(
    "Selected binding 'pyqt6' could not be found; falling back to 'pyside6'"
    in str(w.message)
    for w in caught
)
print("OK")
""",
        qt_api="pyqt6",
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "OK"
