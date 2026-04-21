import sys
import subprocess
import os

def check_python_version(min_version=(3, 10)):
    current_version = sys.version_info
    print(f"Python Version: {current_version.major}.{current_version.minor}.{current_version.micro}")
    if current_version < min_version:
        print(f"Error: Python {min_version[0]}.{min_version[1]} or higher is required.")
        return False
    return True

def check_command_exists(command):
    try:
        subprocess.run([command, "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"{command}: Found")
        return True
    except FileNotFoundError:
        print(f"{command}: Not Found")
        return False

def check_disk_space(path=".", min_gb=2):
    """Checks if there is enough free disk space (default 2GB)."""
    import shutil
    total, used, free = shutil.disk_usage(path)
    free_gb = free // (2**30)
    print(f"Free Disk Space: {free_gb} GB")
    if free_gb < min_gb:
        print(f"Warning: Low disk space detected (< {min_gb} GB).")
        return False
    return True

def validate_environment():
    print("--- Environment Validation ---")
    results = []
    
    results.append(check_python_version())
    results.append(check_command_exists("ffmpeg"))
    results.append(check_command_exists("ffprobe"))
    results.append(check_disk_space())
    
    if all(results):
        print("\nAll environmental checks passed!")
        return True
    else:
        print("\nEnvironmental checks failed. Please install missing dependencies.")
        return False

if __name__ == "__main__":
    validate_environment()
