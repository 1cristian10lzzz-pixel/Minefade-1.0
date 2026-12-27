#!/usr/bin/env python3
"""Creates a disposable world, exits safely, and re-enters its saved world."""
from pathlib import Path
import re
import struct
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

ROOT = Path("dist")
TREE = ROOT / "emulator-ui.xml"
DEVICE_TREE = "/sdcard/minefade-window.xml"
GAMEPLAY_READY = "Minefade: partida lista"
GAMEPLAY_ERROR = "Minefade: error al cargar la partida"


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
        # Surface native crash evidence in the Actions console as well as the
        # downloadable diagnostics artifact, so a failed CI run is actionable.
        crash_markers = (
            "FATAL EXCEPTION", "Fatal signal", "SIGSEGV", "SIGABRT",
            "Abort message:", "backtrace:", "tombstone", "lowmemorykiller",
            "OutOfMemoryError", "ANR in ", "Process: com.minefade.nativeengine",
            "WORLD_ENTRY_READY", "World ready:", "Initial mesh upload complete:",
            "Android back requested", "Returning home: requesting native world save",
            "Native pause/save completed", "Timed out waiting for native save",
            "Home return aborted", "Native world save confirmed",
        )
        evidence = [
            line for line in output.splitlines()
            if any(marker.casefold() in line.casefold() for marker in crash_markers)
        ]
        if evidence:
            print("Relevant Android crash/world-entry diagnostics:", file=sys.stderr)
            for line in evidence[-100:]:
                print(line, file=sys.stderr)
        # Preserve the exact UI and screen when automation cannot locate a control.
        subprocess.run(
            ["adb", "shell", "uiautomator", "dump", DEVICE_TREE],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=45,
        )
        subprocess.run(
            ["adb", "pull", DEVICE_TREE, str(ROOT / "emulator-world-entry-ui.xml")],
            text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30,
        )
        subprocess.run(
            ["adb", "exec-out", "screencap", "-p"],
            stdout=(ROOT / "emulator-world-entry-screen.png").open("wb"),
            stderr=subprocess.PIPE, timeout=30,
        )
    except Exception:
        pass
    raise SystemExit(1)


def hierarchy():
    adb("shell", "rm", "-f", DEVICE_TREE, check=False)
    # Write to shared storage: some emulator images do not expose
    # /data/local/tmp to the uiautomator service.
    dump_output = adb("shell", "uiautomator", "dump", DEVICE_TREE,
                      timeout=45, check=False)
    pull_output = adb("pull", DEVICE_TREE, str(TREE),
                      timeout=30, check=False)
    if not TREE.is_file():
        raise RuntimeError(
            "uiautomator did not create its hierarchy XML. "
            f"dump: {dump_output.strip() or '(no output)'}; "
            f"pull: {pull_output.strip() or '(no output)'}"
        )
    return ET.parse(TREE).getroot()


def labels_from_root(root):
    """Return both visible text and accessibility labels from the UI hierarchy."""
    labels = []
    for node in root.iter("node"):
        for attribute in ("text", "content-desc"):
            value = node.attrib.get(attribute, "").strip()
            if value and value not in labels:
                labels.append(value)
    return labels


def labels_now():
    return labels_from_root(hierarchy())


def dismiss_immersive_mode_tutorial(timeout: int = 8) -> bool:
    """Dismiss Android's first-run full-screen overlay before app UI automation."""
    labels = labels_now()
    markers = ("viewing full screen", "to exit, swipe down from the top")
    if not any(marker in label.casefold() for marker in markers for label in labels):
        return False

    close_target = next(
        (label for label in labels if label.strip().casefold() in {"got it", "ok", "okay"}),
        None,
    )
    if close_target is None:
        fail(
            "Android's immersive-mode tutorial is visible but has no recognized close action. "
            "Visible labels: " + " | ".join(labels[:80])
        )

    tap_text(close_target, timeout=timeout)
    remaining_labels = labels_now()
    if any(marker in label.casefold() for marker in markers for label in remaining_labels):
        fail(
            "Android's immersive-mode tutorial remained visible after its close action. "
            "Visible labels: " + " | ".join(remaining_labels[:80])
        )
    return True


def dismiss_previous_exit_diagnostic(timeout: int = 8) -> bool:
    """Preserve a genuine previous-exit report, then close its localized dialog."""
    labels = labels_now()
    title_marker = "diagnóstico del cierre anterior"
    if not any(title_marker in label.casefold() for label in labels):
        return False

    ROOT.mkdir(parents=True, exist_ok=True)
    report_path = ROOT / "emulator-previous-exit-diagnostic.txt"
    report_path.write_text("\n\n".join(labels) + "\n", encoding="utf-8")

    close_labels = {"cerrar", "close", "got it", "ok"}
    close_target = next(
        (label for label in labels if label.strip().casefold() in close_labels),
        None,
    )
    if close_target is None:
        fail(
            "A previous-exit diagnostic is visible but has no recognized close action. "
            "The full diagnostic was preserved at "
            f"{report_path.as_posix()}. Visible labels: " + " | ".join(labels[:80])
        )

    tap_text(close_target, timeout=timeout)
    remaining_labels = labels_now()
    if any(title_marker in label.casefold() for label in remaining_labels):
        fail(
            "The previous-exit diagnostic remained visible after its close action. "
            "Visible labels: " + " | ".join(remaining_labels[:80])
        )
    return True


def bounds_center(node):
    numbers = [int(part) for part in re.findall(r"-?\d+", node.attrib.get("bounds", ""))]
    if len(numbers) != 4:
        return None
    return ((numbers[0] + numbers[2]) // 2, (numbers[1] + numbers[3]) // 2)


def clickable_target_center(root, target: str):
    """Find a text/content-description node, then climb to its clickable parent."""
    parents = {child: parent for parent in root.iter() for child in list(parent)}
    for node in root.iter("node"):
        text = node.attrib.get("text", "").strip()
        description = node.attrib.get("content-desc", "").strip()
        # Menu labels may append a decorative chevron (›) to their visible text.
        # Match the requested action as a substring while still preferring its
        # clickable parent, so automation survives harmless visual label changes.
        if target.casefold() not in text.casefold() and target.casefold() not in description.casefold():
            continue
        candidate = node
        while candidate is not None:
            if candidate.attrib.get("clickable") == "true":
                center = bounds_center(candidate)
                if center is not None:
                    return center
            candidate = parents.get(candidate)
        center = bounds_center(node)
        if center is not None:
            return center
    return None


def tap_text(target: str, timeout: int = 90):
    deadline = time.monotonic() + timeout
    last_error = ""
    while time.monotonic() < deadline:
        try:
            root = hierarchy()
            center = clickable_target_center(root, target)
            if center is not None:
                adb("shell", "input", "tap", str(center[0]), str(center[1]))
                time.sleep(1.2)
                return
            visible = labels_from_root(root)
            last_error = "Android accessibility tree did not expose target. Visible labels: " + " | ".join(visible[:80])
        except Exception as error:
            last_error = str(error)
        time.sleep(1.5)
    fail(f"Could not find a clickable view for Android UI text: {target}. {last_error}")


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


def world_entry_ready_count() -> int:
    logcat = adb("logcat", "-d", "-t", "8000", check=False)
    return logcat.count("WORLD_ENTRY_READY")


def wait_for_gameplay(stage: str, previous_ready_count: int, timeout: int = 120) -> str:
    deadline = time.monotonic() + timeout
    last_state = ""
    error_tokens = (
        "No se pudo iniciar", "No se pudo cargar el motor",
        "El motor encontró un error", "El renderizador dejó de responder",
        "Falló la configuración",
    )
    while time.monotonic() < deadline:
        try:
            labels = labels_now()
            last_state = " | ".join(label for label in labels if label)[:1600]
            if not adb("shell", "pidof", "com.minefade.nativeengine", check=False).strip():
                fail(f"Minefade process exited during {stage}. Last UI state: {last_state}")
            if GAMEPLAY_ERROR in labels:
                fail(f"Minefade native engine rejected the world during {stage}: {last_state}")
            error = next((token for token in error_tokens if any(token in label for label in labels)), None)
            if error:
                fail(f"Minefade reported an engine error during {stage}: {last_state}")
            if "AVATAR" in labels and "AJUSTES" in labels:
                fail(f"Minefade returned to the home menu during {stage}: {last_state}")
            if "MUNDOS" in labels and "JUGAR" in labels:
                fail(f"Minefade returned to the world list instead of gameplay during {stage}: {last_state}")

            # The gameplay itself is rendered on a custom GL surface, so Android's
            # accessibility tree often exposes no "Minefade: partida lista" label.
            # The native event is the authoritative readiness signal; pair it with
            # a live process, world-ready log and successful primary shader link.
            logcat = adb("logcat", "-d", "-t", "8000", check=False)
            ready_count = logcat.count("WORLD_ENTRY_READY")
            native_world_ready = "World ready:" in logcat and "Initial mesh upload complete:" in logcat
            if ready_count > previous_ready_count and native_world_ready:
                if "GLES startup vendor=" not in logcat:
                    fail("OpenGL ES startup diagnostics are missing; the renderer was not verified.")
                if "Full world shader compiled and linked" not in logcat:
                    fail("The primary world shader did not compile and link.")
                return last_state or "Native world-ready event confirmed; GL gameplay surface active."
        except SystemExit:
            raise
        except Exception as error:
            last_state = str(error)
        time.sleep(4)
    fail(f"Timed out waiting for the native world-ready signal during {stage}. Last UI state: {last_state}")



def pause_button_screen_point():
    screenshot = subprocess.run(
        ["adb", "exec-out", "screencap", "-p"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=True,
    ).stdout
    if len(screenshot) < 24 or screenshot[:8] != b"\x89PNG\r\n\x1a\n":
        raise RuntimeError("Could not read emulator screenshot dimensions.")
    screenshot_width, screenshot_height = struct.unpack(">II", screenshot[16:24])
    density_output = adb("shell", "wm", "density")
    match = re.search(r"Override density:\s*(\d+)", density_output)
    if match is None:
        match = re.search(r"Physical density:\s*(\d+)", density_output)
    if match is None:
        raise RuntimeError("Android did not report display density.")
    density = int(match.group(1)) / 160.0

    # UIAutomator bounds and adb shell input tap use the same Android
    # logical display coordinate space. screencap may expose a larger physical
    # framebuffer (1920x1080 vs a 1794x1080 app window); do not scale the tap
    # into framebuffer coordinates or it will miss the in-window control.
    accessibility_hierarchy = hierarchy()
    window_node = accessibility_hierarchy.find("node")
    if window_node is None:
        raise RuntimeError("Android accessibility hierarchy did not expose the app window.")
        values = [int(part) for part in re.findall("[0-9]+", node.attrib.get("bounds", ""))]
    if len(values) != 4:
        raise RuntimeError("Android app-window node did not expose valid bounds.")
    left, top, right, bottom = values
    view_width = right - left
    view_height = bottom - top
    if (screenshot_width <= 0 or screenshot_height <= 0 or
            view_width <= 0 or view_height <= 0 or density <= 0):
        raise RuntimeError("Invalid emulator screenshot or app-window dimensions.")

    # The HUD topbar is a movable 340x38dp group. Its saved normalized
    # position can differ from the screen edge, so derive the pause button
    # from the same shared layout contract instead of guessing from the
    # activity bounds.
    layout = [0.02, 0.60, 0.91, 0.73, 0.34, 0.90,
              0.98, 0.02, 0.98, 0.20, 0.02, 0.86]
    saved_layout = adb(
        "shell", "run-as", "com.minefade.nativeengine",
        "cat", "shared_prefs/minefade_ui.xml", check=False,
    )
    try:
        preferences = ET.fromstring(saved_layout)
        for entry in preferences.findall("string"):
            if entry.attrib.get("name") == "hud_control_layout_v1" and entry.text:
                parsed = [float(value) for value in entry.text.split(",")]
                if len(parsed) == 12 and all(0.0 <= value <= 1.0 for value in parsed):
                    layout = parsed
                break
    except (ET.ParseError, ValueError):
        pass

    # RmlUi receives the EGL framebuffer dimensions, which can be wider
    # than the app-window bounds on landscape Android (navigation strip).
    surface_width_dp = screenshot_width / density
    surface_height_dp = screenshot_height / density
    landscape_navigation_inset_dp = 48.0 if screenshot_width > screenshot_height else 0.0
    effective_width_dp = max(0.0, surface_width_dp - landscape_navigation_inset_dp)
    topbar_left_dp = layout[6] * max(0.0, effective_width_dp - 340.0)
    topbar_top_dp = layout[7] * max(0.0, surface_height_dp - 38.0)
    # Final HUD CSS: 340dp-wide topbar, 36dp high, 6dp from its top;
    # the 32dp pause control is the final right-aligned action.
    x = left + round((topbar_left_dp + 340.0 - 16.0) * density)
    y = top + round((topbar_top_dp + 24.0) * density)
    if not (left <= x < right and top <= y < bottom):
        raise RuntimeError("Calculated pause-button coordinate is outside the app window.")
    return x, y


def screenshot_dimensions():
    screenshot = subprocess.run(
        ["adb", "exec-out", "screencap", "-p"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=True,
    ).stdout
    if len(screenshot) < 24 or screenshot[:8] != b"\x89PNG\r\n\x1a\n":
        raise RuntimeError("Could not read emulator screenshot dimensions.")
    return struct.unpack(">II", screenshot[16:24])


def app_window_metrics():
    root = hierarchy()
    window_node = root.find("node")
    if window_node is None:
        raise RuntimeError("Android accessibility hierarchy did not expose the app window.")
    values = [int(part) for part in re.findall(r"-?\d+", window_node.attrib.get("bounds", ""))]
    if len(values) != 4:
        raise RuntimeError("Android app-window node did not expose valid bounds.")
    left, top, right, bottom = values
    density_output = adb("shell", "wm", "density")
    match = re.search(r"Override density:\s*(\d+)", density_output) or re.search(
        r"Physical density:\s*(\d+)", density_output
    )
    if match is None:
        raise RuntimeError("Android did not report display density.")
    density = int(match.group(1)) / 160.0
    if density <= 0 or right <= left or bottom <= top:
        raise RuntimeError("Invalid app-window bounds or density.")
    return left, top, right-left, bottom-top, density


def app_surface_bounds():
    # RmlUi/touch coordinates are local to GLSurfaceView, not the app window.
    root = hierarchy()
    candidate = None
    for node in root.iter("node"):
        bounds = node.attrib.get("bounds", "")
        values = [int(part) for part in re.findall("[0-9]+", bounds)]
        if len(values) != 4:
            continue
        left, top, right, bottom = values
        if right <= left or bottom <= top:
            continue
        description = node.attrib.get("content-desc", "").strip()
        class_name = node.attrib.get("class", "")
        if description == GAMEPLAY_READY or "SurfaceView" in class_name:
            return left, top, right - left, bottom - top
        # Keep a potential view rectangle as a diagnostic fallback, but prefer
        # the explicitly labelled gameplay surface when it exists.
        if candidate is None and description:
            candidate = (left, top, right - left, bottom - top)
    if candidate is not None:
        return candidate
    raise RuntimeError("Android accessibility hierarchy did not expose the gameplay SurfaceView bounds.")


def minimap_button_screen_point():
    left, top, view_width, view_height, density = app_window_metrics()
    framebuffer_width, framebuffer_height = screenshot_dimensions()
    surface_width_dp = framebuffer_width / density
    landscape_navigation_inset_dp = 48.0 if framebuffer_width > framebuffer_height else 0.0
    effective_width_dp = max(0.0, surface_width_dp - landscape_navigation_inset_dp)
    # Match RmlUiRuntime::ApplyResponsiveLayout(). Using the narrower
    # UIAutomator app-window width moved this tap to the minimap's left edge.
    x = left + round((effective_width_dp - 10.0 - 49.0) * density)
    y = top + round((54.0 + 56.0) * density)
    if not (left <= x < left + view_width and top <= y < top + view_height):
        raise RuntimeError("Calculated minimap tap coordinate is outside the app window.")
    return x, y


def capture_screenshot(name: str):
    ROOT.mkdir(parents=True, exist_ok=True)
    with (ROOT / name).open("wb") as output:
        subprocess.run(["adb", "exec-out", "screencap", "-p"], stdout=output,
                       stderr=subprocess.PIPE, timeout=30, check=True)


def wait_for_log_count(marker: str, previous_count: int, stage: str, timeout: int = 15):
    deadline = time.monotonic() + timeout
    last_log = ""
    while time.monotonic() < deadline:
        last_log = adb("logcat", "-d", "-t", "12000", check=False)
        if last_log.count(marker) > previous_count:
            return last_log
        time.sleep(0.5)
    fail(f"HUD touch verification failed during {stage}: missing {marker!r}.")


def world_map_close_button_screen_point():
    # Read the actual RmlUi hit rectangle after the GL-thread layout pass.
    left, top, view_width, view_height = app_surface_bounds()
    deadline = time.monotonic() + 10
    match = None
    last_log = ""
    pattern = re.compile(
        r"HUD world map close bounds: x=([0-9]+(?:\.[0-9]+)?) "
        r"y=([0-9]+(?:\.[0-9]+)?) width=([0-9]+(?:\.[0-9]+)?) "
        r"height=([0-9]+(?:\.[0-9]+)?)"
    )
    while time.monotonic() < deadline:
        last_log = adb("logcat", "-d", "-t", "12000", check=False)
        matches = list(pattern.finditer(last_log))
        if matches:
            match = matches[-1]
            break
        time.sleep(0.25)
    if match is None:
        raise RuntimeError("RmlUi did not report map-close bounds. " + last_log[-1200:])
    x, y, width, height = (float(value) for value in match.groups())
    if width <= 0.0 or height <= 0.0:
        raise RuntimeError("Native map close button has empty touch bounds.")
    screen_x = left + round(x + width * 0.5)
    screen_y = top + round(y + height * 0.5)
    if not (left <= screen_x < left + view_width and top <= screen_y < top + view_height):
        raise RuntimeError(f"Measured map-close center is outside the app window: {(screen_x, screen_y)}")
    return screen_x, screen_y


def verify_minimap_open_and_close():
    x, y = minimap_button_screen_point()
    logcat = adb("logcat", "-d", "-t", "12000", check=False)
    before = logcat.count("HUD touch action dispatched: map-toggle")
    adb("shell", "input", "tap", str(x), str(y))
    opened = wait_for_log_count("HUD touch action dispatched: map-toggle", before, "opening map")
    if "HUD action received: map-toggle" not in opened:
        fail("The minimap received a tap but the engine did not process the map-toggle action.")
    capture_screenshot("emulator-minimap-open-screen.png")

    close_x, close_y = world_map_close_button_screen_point()
    before_close = opened.count("HUD touch action dispatched: map-close")
    adb("shell", "input", "tap", str(close_x), str(close_y))
    closed = wait_for_log_count("HUD touch action dispatched: map-close", before_close, "closing map")
    if "HUD action received: map-close" not in closed:
        fail("The map close control received a tap but the engine did not process map-close.")
    return "PASS: tapping the minimap opened the world map; its close control closed it."


def pause_resume_button_screen_point():
    # The native runtime records the actual RmlUi button bounds after layout.
    # Use the measured element rectangle, not a CSS-height estimate: fonts,
    # density and landscape insets can change the vertical position.
    left, top, view_width, view_height = app_surface_bounds()
    deadline = time.monotonic() + 10
    match = None
    last_log = ""
    pattern = re.compile(
        r"HUD pause resume bounds: x=([0-9]+(?:\.[0-9]+)?) "
        r"y=([0-9]+(?:\.[0-9]+)?) width=([0-9]+(?:\.[0-9]+)?) "
        r"height=([0-9]+(?:\.[0-9]+)?)"
    )
    while time.monotonic() < deadline:
        last_log = adb("logcat", "-d", "-t", "12000", check=False)
        matches = list(pattern.finditer(last_log))
        if matches:
            match = matches[-1]
            break
        time.sleep(0.25)
    if match is None:
        raise RuntimeError(
            "Native pause menu did not report the real resume-button bounds. "
            + last_log[-1200:]
        )
    x, y, width, height = (float(value) for value in match.groups())
    if width <= 0.0 or height <= 0.0:
        raise RuntimeError("Native resume button has empty touch bounds.")
    resume_center_x = x + width * 0.5
    resume_center_y = y + height * 0.5
    screen_x = left + round(resume_center_x)
    screen_y = top + round(resume_center_y)
    if not (left <= screen_x < left + view_width and
            top <= screen_y < top + view_height):
        raise RuntimeError(
            "Measured resume-button center is outside the app window: "
            f"({screen_x}, {screen_y})"
        )
    return screen_x, screen_y


def verify_pause_button_round_trip():
    x, y = pause_button_screen_point()
    logcat = adb("logcat", "-d", "-t", "12000", check=False)
    action_before = logcat.count("HUD action received: pause")
    dispatch_before = logcat.count("HUD touch action dispatched: pause")
    adb("shell", "input", "tap", str(x), str(y))
    paused_log = wait_for_log_count("HUD action received: pause", action_before, "opening pause")
    if paused_log.count("HUD touch action dispatched: pause") <= dispatch_before:
        fail("Pause button did not complete the pointer-owned touch release on the same control.")
    if "HUD pause state: visible=1 paused=1" not in paused_log:
        fail("Pause button was tapped, but the engine did not enter the paused state.")
    capture_screenshot("emulator-pause-open-screen.png")

    resume_x, resume_y = pause_resume_button_screen_point()
    action_before = paused_log.count("HUD action received: resume")
    dispatch_before = paused_log.count("HUD touch action dispatched: resume")
    adb("shell", "input", "tap", str(resume_x), str(resume_y))
    resumed_log = wait_for_log_count("HUD action received: resume", action_before, "resuming")
    if resumed_log.count("HUD touch action dispatched: resume") <= dispatch_before:
        fail("Resume action did not complete the pointer-owned touch release.")
    if "HUD pause state: visible=0 paused=0" not in resumed_log:
        fail("Resume action did not return the engine to active gameplay.")
    return "PASS: pause opened and the modal resume button restored active gameplay."


def wait_for_menu(timeout: int = 45):
    deadline = time.monotonic() + timeout
    last_state = ""
    while time.monotonic() < deadline:
        try:
            labels = labels_now()
            last_state = " | ".join(label for label in labels if label)[:1200]
            if "JUGAR" in labels and "AVATAR" in labels and "AJUSTES" in labels:
                return
        except Exception:
            pass
        time.sleep(2)
    fail("Could not return safely to the Minefade home menu: " + last_state)


def wait_for_saved_world(timeout: int = 45):
    deadline = time.monotonic() + timeout
    last_state = ""
    while time.monotonic() < deadline:
        try:
            labels = labels_now()
            last_state = " | ".join(label for label in labels if label)[:1200]
            if "MUNDOS" in labels and "MinefadeSmoke" in labels:
                return
        except Exception:
            pass
        time.sleep(2)
    fail("The saved MinefadeSmoke world was not listed after returning to the menu: " + last_state)


def main():
    ROOT.mkdir(parents=True, exist_ok=True)
    # Fresh Android emulator images show a one-time immersive-mode confirmation
    # above the app. Dismiss it before trying to interact with Minefade's menu.
    dismiss_immersive_mode_tutorial(timeout=8)
    dismiss_previous_exit_diagnostic(timeout=8)
    tap_text("JUGAR")
    tap_text("CREAR MI PRIMER MUNDO")
    tap_first_edit_text()
    # The fresh emulator's default world name is eight characters: "Mi mundo".
    adb("shell", "input", "keyevent", "123", "67", "67", "67", "67", "67", "67", "67", "67")
    adb("shell", "input", "text", "MinefadeSmoke")
    adb("shell", "input", "keyevent", "4")  # close the soft keyboard
    first_ready_count = world_entry_ready_count()
    tap_text("CREAR Y JUGAR")
    first_entry = wait_for_gameplay("first entry into the newly-created world", first_ready_count)
    map_result = verify_minimap_open_and_close()
    pause_result = verify_pause_button_round_trip()

    # MainActivity.onBackPressed returns to the menu only after nativePause
    # confirms that the world has been saved successfully.
    adb("shell", "input", "keyevent", "4")
    wait_for_menu()
    tap_text("JUGAR")
    wait_for_saved_world()
    second_ready_count = world_entry_ready_count()
    tap_text("JUGAR")
    second_entry = wait_for_gameplay("re-entry into the saved world", second_ready_count)

    (ROOT / "emulator-world-entry.txt").write_text(
        "PASS: created a world, returned through the save-confirmed menu path, "
        "and re-entered the persisted world.\n"
        "PASS: GLES startup diagnostics present and primary world shader compiled/linked.\n"
        "First entry UI: " + first_entry + "\n"
        + pause_result + "\n"
        "Saved-world re-entry UI: " + second_entry + "\n",
        encoding="utf-8",
    )
    capture_screenshot("emulator-world-entry-screen.png")
    print("Minefade world creation, map, pause/resume and saved-world re-entry passed.")


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as error:
        fail("World-entry smoke test failed: " + str(error))
