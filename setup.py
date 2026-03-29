import sys
from cx_Freeze import setup, Executable

# Dependencies are automatically detected, but some modules need help.
build_exe_options = {
    "packages": [
        "ursina", "PIL", "cv2", "mediapipe", "pyttsx3", "deep_translator", "gtts"
    ],
    "include_files": [
        "assets/",
        "gesture_recognizer.task",
        "hand_landmarker.task",
        "planet_data.py",
        "gesture_tracker.py"
    ],
    "excludes": ["tkinter", "mediapipe.tasks.python.test", "unittest"],
    "optimize": 1,
}

# MSI setup rules
bdist_msi_options = {
    "add_to_path": False,
    "initial_target_dir": r"[ProgramFilesFolder]\NASA 3D Universe Explorer",
    "upgrade_code": "{A1A1A1A1-2B2B-3C3C-4D4D-E5E5E5E5E5E5}"
}

base = None
if sys.platform == "win32":
    base = "gui"

executables = [
    Executable(
        "main.py",
        base=base,
        target_name="NASA_3D_Universe.exe",
        icon="assets/icon.ico",
        shortcut_name="NASA 3D Universe Explorer",
        shortcut_dir="ProgramMenuFolder"
    )
]

setup(
    name="NASA 3D Universe Explorer",
    version="1.0.0",
    description="3D NASA Universe Educational Software",
    author="SpaceDev",
    options={
        "build_exe": build_exe_options,
        "bdist_msi": bdist_msi_options,
    },
    executables=executables
)
