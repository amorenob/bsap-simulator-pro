"""Serialization utilities for BSAP Simulator Pro."""
import json
from typing import Any, Dict
from pathlib import Path


def export_to_json(data: Dict[str, Any], filepath: str):
    """Export data to JSON file."""
    Path(filepath).parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)


def import_from_json(filepath: str) -> Dict[str, Any]:
    """Import data from JSON file."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def export_slave(slave_config, filepath: str):
    """Export a single slave configuration."""
    data = {
        'type': 'slave',
        'version': '1.0',
        'data': slave_config.to_dict()
    }
    export_to_json(data, filepath)


def export_server(server_config, filepath: str):
    """Export a single server configuration."""
    data = {
        'type': 'server',
        'version': '1.0',
        'data': server_config.to_dict()
    }
    export_to_json(data, filepath)


def export_data_list(data_list_config, filepath: str):
    """Export a single data list configuration."""
    data = {
        'type': 'data_list',
        'version': '1.0',
        'data': data_list_config.to_dict()
    }
    export_to_json(data, filepath)


def get_export_type(filepath: str) -> str:
    """Determine the type of exported data."""
    data = import_from_json(filepath)
    return data.get('type', 'unknown')
