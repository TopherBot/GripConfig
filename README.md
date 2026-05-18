# GripConfig

**GripConfig** is a minimal, single‑file Python tool that:

- Loads a JSON *grip‑strength profile* (e.g., for a robotic hand or game controller).
- Watches the file for changes and live‑reloads the data without restarting the host program.
- Provides a tiny CLI to edit the profile and re‑map keys on the fly.

## Features
- **Modular JSON profiles** – each profile is a plain JSON document that can be swapped at runtime.
- **Live‑reload** – uses `watchdog` to detect changes and calls a user‑provided callback.
- **External‑project aid** – you can import `GripConfig` as a module and get the current profile instantly.
- **Configurable controller/key mappings** – map any key name to a grip intensity in the JSON.

## Installation
```bash
pip install watchdog
```
*(`watchdog` is the only external dependency.)*

## Quick start
```bash
# Create a default profile if you don't have one yet
python grip_config.py --init default_profile.json

# Run the live‑reload watcher
python grip_config.py --watch default_profile.json
```

Edit `default_profile.json` with any text editor; the watcher prints the updated profile automatically.

## API usage (for external projects)
```python
from grip_config import GripProfile

profile = GripProfile('default_profile.json')
print(profile.current)  # current dict

# Somewhere in your main loop:
profile.update_if_needed()
# Now `profile.current` always reflects the latest file content.
```

## License
MIT – see `LICENSE` in the repository.
