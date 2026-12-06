#!/usr/bin/env python3
"""Creates a disposable world through the Android UI and verifies world entry."""
from pathlib import Path
import re
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

ROOT = Path("dist")
TREE = ROOT / "emulator-ui.xml"


def adb(*args: str, timeout: int = 30, check: bool = True) -> str:
    result = subprocess.run(
        ["adb", *args], text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, timeout=timeout,
    )
    if check and result.returncode != 0:
        raise RuntimeError(result.stdout)
    return result.stdout


def fail(message: str) -> None:
    print(message, file=sys.stderr)
    try:
        ROOT.mkdir(parents=True, exist_ok=True)
        output = subprocess.run(
            ["adb", "logcat", "-d", "-t", "16000"],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30,
        ).stdout
        (ROOT / "emulator-world-entry-logcat.txt").write_text(output, encoding="utf-8")
    except Exception:
        pass
    raise SystemExit(1)


def hierarchy():
    adb("shell", "uiautomator", "dump", "--compressed", "/sdcard/minefade-window.xml", timeout=45)
    adb("pull", "/sdcard/minefade-window.xml", str(TREE), timeout=30)
    return ET.parse(TREE).getroot()


def bounds_center(node):
    numbers = [int(part) for part in re.findall(r"-?\d+", node.attrib.get("bounds", ""))]
    if len(numbers) != 4:
        return None
    return ((numbers[0] + numbers[2]) // 2, (numbers[1] + numbers[3]) // 2)


def tap_text(target: str, timeout: int = 35):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            root = hierarchy()
            for node in root.iter("node"):
                if node.attrib.get("text", "").strip() == target and node.attrib.get("clickable") == "true":
                    center = bounds_center(node)
                    if center:
                        adb("shell", "input", "tap", str(center[0]), str(center[1]))
                        time.sleep(1.2)
                        return
        except Exception:
            pass
        time.sleep(1.5)
    fail(f"Could not find clickable Android UI text: {target}")


def tap_first_edit_text(timeout: int = 30):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        root = hierarchy()
        for node in root.iter("node"):
            if node.attrib.get("class") == "android.widget.EditText":
                center = bounds_center(node)
                if center:
                    adb("shell", "input", "tap", str(center[0]), str(center[1]))
                    time.sleep(0.5)
                    return
        time.sleep(1)
    fail("World creation screen did not expose its world-name input.")


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    tap_text("JUGAR")
    tap_text("CREAR MI PRIMER MUNDO")
    tap_first_edit_text()
    # The fresh emulator's default world name is eight characters: "Mi mundo".
    adb("shell", "input", "keyevent", "123", "67", "67", "67", "67", "67", "67", "67", "67")
    adb("shell", "input", "text", "MinefadeSmoke")
    adb("shell", "input", "keyevent", "4")  # close the soft keyboard
    tap_text("CREAR Y JUGAR")
    deadline = time.monotonic() + 120
    last_state = ""
    while time.monotonic() < deadline:
        try:
            root = hierarchy()
            labels = [node.attrib.get("text", "").strip() for node in root.iter("node")]
            last_state = " | ".join(label for label in labels if label)[:1200]
            adb("shell", "pidof", "com.minefade.nativeengine")
            if "No se pudo iniciar el mundo." in last_state:
                fail("Minefade returned an engine startup error after creating a world: " + last_state)
            if "JUGAR" in labels and "CREAR Y JUGAR" not in labels:
                fail("Minefade returned to the home/world menu instead of entering the created world.")
            loading = any(
                token in label
                for label in labels
                for token in ("PREPARANDO MINEFADE", "CARGANDO EL MUNDO", "MUNDO LISTO")
            )
            if not loading and "CREAR Y JUGAR" not in labels:
                (ROOT / "emulator-world-entry.txt").write_text(
                    "World creation flow completed; MainActivity remains in gameplay view.\n" + last_state,
                    encoding="utf-8",
                )
                print("Minefade created a world and remained in the gameplay view.")
                return
        except subprocess.CalledProcessError:
            fail("Minefade process exited while entering the created world.")
        except Exception as error:
            last_state = str(error)
        time.sleep(4)
    fail("Timed out entering the created world. Last UI state: " + last_state)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as error:
        fail("World-entry smoke test failed: " + str(error))
