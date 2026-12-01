# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller build specification for TaskFlow AI cross-platform releases."""

import os
from pathlib import Path
from PyInstaller.utils.hooks import collect_all, collect_submodules

ROOT = Path(SPECPATH).resolve().parent
LITE_MODE = os.getenv("TASKFLOW_BUILD_LITE", "0") == "1"
APP_NAME = os.getenv("TASKFLOW_APP_NAME", "TaskFlowAI")

datas = [
    (str(ROOT / "django_backend" / "templates"), "django_backend/templates"),
    (str(ROOT / "django_backend" / "staticfiles"), "django_backend/staticfiles"),
    (str(ROOT / "django_backend" / "accounts" / "migrations"), "django_backend/accounts/migrations"),
    (str(ROOT / "django_backend" / "tasks" / "migrations"), "django_backend/tasks/migrations"),
]

hiddenimports = [
    "config",
    "config.settings",
    "config.urls",
    "config.wsgi",
    "accounts",
    "accounts.forms",
    "accounts.urls",
    "accounts.views",
    "tasks",
    "tasks.admin",
    "tasks.api_views",
    "tasks.forms",
    "tasks.models",
    "tasks.serializers",
    "tasks.urls",
    "tasks.views",
    "tasks.services",
    "tasks.services.analytics",
    "tasks.services.ml_client",
    "rest_framework",
    "whitenoise",
    "whitenoise.middleware",
    "flask_ml_service",
    "flask_ml_service.app",
    "flask_ml_service.routes",
    "flask_ml_service.routes.predict",
    "flask_ml_service.services",
    "flask_ml_service.services.classifier",
]

hiddenimports += collect_submodules("django.contrib")
hiddenimports += collect_submodules("rest_framework")

for pkg in ("backports", "jaraco", "setuptools"):
    d, b, h = collect_all(pkg)
    datas += d
    binaries += b
    hiddenimports += h

excludes = ["pytest", "ruff"]
binaries = []

d_drf, b_drf, h_drf = collect_all("rest_framework")
datas += d_drf
binaries += b_drf
hiddenimports += h_drf

if LITE_MODE:
    excludes += ["torch", "fastai", "fastcore", "spacy", "matplotlib", "scipy", "pandas"]
else:
    model_pkl = ROOT / "ml" / "models" / "priority_model.pkl"
    model_meta = ROOT / "ml" / "models" / "model_metadata.json"
    if model_pkl.exists():
        datas.append((str(model_pkl), "ml/models"))
    if model_meta.exists():
        datas.append((str(model_meta), "ml/models"))

    for pkg in ("fastai", "fastcore", "fastprogress"):
        d, b, h = collect_all(pkg)
        datas += d
        binaries += b
        hiddenimports += h

a = Analysis(
    [str(ROOT / "release_packaging" / "desktop_launcher.py")],
    pathex=[str(ROOT), str(ROOT / "django_backend")],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=excludes,
    noarchive=False,
)

ONEFILE_MODE = os.getenv("TASKFLOW_ONEFILE", "0") == "1"

pyz = PYZ(a.pure)

if ONEFILE_MODE:
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.datas,
        [],
        name=APP_NAME,
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        console=True,
    )
else:
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name=APP_NAME,
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        console=True,
    )
    coll = COLLECT(
        exe,
        a.binaries,
        a.datas,
        strip=False,
        upx=False,
        name=APP_NAME,
    )

if os.name == "posix" and os.uname().sysname == "Darwin":
    app = BUNDLE(
        coll,
        name=f"{APP_NAME}.app",
        icon=None,
        bundle_identifier="com.taskflow.ai",
    )
