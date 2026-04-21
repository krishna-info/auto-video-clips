import yaml
import os

DEFAULT_CONFIG_PATH = os.path.join(os.path.dirname(__file__), "settings.yaml")

def load_config(config_path=None):
    """
    Loads configuration from a YAML file.
    """
    path = config_path or DEFAULT_CONFIG_PATH
    
    if not os.path.exists(path):
        raise FileNotFoundError(f"Configuration file not found at {path}")
        
    with open(path, "r") as f:
        try:
            return yaml.safe_load(f)
        except yaml.YAMLError as exc:
            print(f"Error parsing YAML config: {exc}")
            raise

if __name__ == "__main__":
    # Test loading
    config = load_config()
    print("Loaded Config:")
    print(config)
