import os
from jinja2 import Template
import yaml

def render_query(template_path: str, config_path: str = "config/sector.yaml") -> str:
    """Reads a Jinja2-templated SQL file and renders it using configuration parameters.
    
    Args:
        template_path: Relative or absolute path to the .sql.j2 template.
        config_path: Path to the sector.yaml configuration file.
        
    Returns:
        Rendered SQL query string ready for execution.
    """
    if not os.path.isabs(config_path):
        # Resolve relative to project root if executed from various working directories
        possible_roots = [os.getcwd(), os.path.dirname(os.path.dirname(os.path.dirname(__file__)))]
        for root in possible_roots:
            candidate = os.path.join(root, config_path)
            if os.path.exists(candidate):
                config_path = candidate
                break

    with open(config_path, "r", encoding="utf-8") as cf:
        params = yaml.safe_load(cf)
        
    if not os.path.isabs(template_path):
        for root in [os.getcwd(), os.path.dirname(os.path.dirname(os.path.dirname(__file__)))]:
            candidate = os.path.join(root, template_path)
            if os.path.exists(candidate):
                template_path = candidate
                break

    with open(template_path, "r", encoding="utf-8") as qf:
        template = Template(qf.read())
        
    return template.render(**params)
