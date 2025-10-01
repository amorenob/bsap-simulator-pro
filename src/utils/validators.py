"""Validation utilities for BSAP Simulator Pro."""
from typing import List, Optional, Tuple


def validate_slave_id(slave_id: int, existing_ids: List[int] = None) -> Tuple[bool, str]:
    """
    Validate slave ID.
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not isinstance(slave_id, int):
        return False, "Slave ID must be an integer"
    
    if slave_id < 0 or slave_id > 255:
        return False, "Slave ID must be between 0 and 255"
    
    if existing_ids and slave_id in existing_ids:
        return False, f"Slave ID {slave_id} already exists"
    
    return True, ""


def validate_server_id(server_id: int) -> Tuple[bool, str]:
    """
    Validate server ID.
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not isinstance(server_id, int):
        return False, "Server ID must be an integer"
    
    if server_id < 0 or server_id > 255:
        return False, "Server ID must be between 0 and 255"
    
    return True, ""


def validate_struct_num(struct_num: int) -> Tuple[bool, str]:
    """
    Validate struct number.
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not isinstance(struct_num, int):
        return False, "Struct number must be an integer"
    
    if struct_num < 0 or struct_num > 255:
        return False, "Struct number must be between 0 and 255"
    
    return True, ""


def validate_serial_port(port: str) -> Tuple[bool, str]:
    """
    Validate serial port name.
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not port or not isinstance(port, str):
        return False, "Port name cannot be empty"
    
    return True, ""


def validate_baudrate(baudrate: int) -> Tuple[bool, str]:
    """
    Validate baud rate.
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    valid_rates = [300, 600, 1200, 2400, 4800, 9600, 14400, 19200, 38400, 57600, 115200]
    
    if baudrate not in valid_rates:
        return False, f"Baud rate must be one of: {', '.join(map(str, valid_rates))}"
    
    return True, ""


def validate_project_name(name: str) -> Tuple[bool, str]:
    """
    Validate project name.
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not name or not isinstance(name, str):
        return False, "Project name cannot be empty"
    
    if len(name) > 255:
        return False, "Project name too long (max 255 characters)"
    
    # Check for invalid filename characters
    invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']
    for char in invalid_chars:
        if char in name:
            return False, f"Project name contains invalid character: {char}"
    
    return True, ""
