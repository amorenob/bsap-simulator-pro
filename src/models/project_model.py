"""Data models for BSAP Simulator Pro."""
from typing import List, Dict, Any, Union, Optional
from datetime import datetime
from dataclasses import dataclass, field, asdict
import json


@dataclass
class SerialConfig:
    """Serial port configuration."""
    port: str = "COM1"
    baudrate: int = 9600
    bytesize: int = 8
    parity: str = "N"  # N, E, O, M, S
    stopbits: float = 1.0
    timeout: float = 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SerialConfig':
        """Create from dictionary."""
        return cls(**data)


@dataclass
class DataListConfig:
    """Configuration for a BSAP data list."""
    struct_num: int
    values: List[Union[bool, float, int, str]] = field(default_factory=list)
    name: str = ""
    description: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'DataListConfig':
        """Create from dictionary."""
        return cls(**data)
    
    def get_value_count(self) -> int:
        """Get number of values."""
        return len(self.values)
    
    def get_value_types(self) -> List[str]:
        """Get types of all values."""
        return [type(v).__name__ for v in self.values]


@dataclass
class ServerConfig:
    """Configuration for a BSAP server."""
    server_id: int
    struct_type: str = "lists"
    server_struct_num: int = 0
    client_struct_num: int = 0
    name: str = ""
    description: str = ""
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ServerConfig':
        """Create from dictionary."""
        return cls(**data)


@dataclass
class SlaveConfig:
    """Configuration for a BSAP slave."""
    slave_id: int
    name: str = ""
    description: str = ""
    servers: List[ServerConfig] = field(default_factory=list)
    data_lists: List[DataListConfig] = field(default_factory=list)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'slave_id': self.slave_id,
            'name': self.name,
            'description': self.description,
            'servers': [s.to_dict() for s in self.servers],
            'data_lists': [d.to_dict() for d in self.data_lists]
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SlaveConfig':
        """Create from dictionary."""
        return cls(
            slave_id=data['slave_id'],
            name=data.get('name', ''),
            description=data.get('description', ''),
            servers=[ServerConfig.from_dict(s) for s in data.get('servers', [])],
            data_lists=[DataListConfig.from_dict(d) for d in data.get('data_lists', [])]
        )
    
    def add_server(self, server: ServerConfig):
        """Add a server to this slave."""
        self.servers.append(server)
    
    def remove_server(self, server_id: int):
        """Remove a server by ID."""
        self.servers = [s for s in self.servers if s.server_id != server_id]
    
    def get_server(self, server_id: int) -> Optional[ServerConfig]:
        """Get server by ID."""
        for server in self.servers:
            if server.server_id == server_id:
                return server
        return None
    
    def add_data_list(self, data_list: DataListConfig):
        """Add a data list to this slave."""
        self.data_lists.append(data_list)
    
    def remove_data_list(self, struct_num: int):
        """Remove a data list by struct number."""
        self.data_lists = [d for d in self.data_lists if d.struct_num != struct_num]
    
    def get_data_list(self, struct_num: int) -> Optional[DataListConfig]:
        """Get data list by struct number."""
        for data_list in self.data_lists:
            if data_list.struct_num == struct_num:
                return data_list
        return None


@dataclass
class ProjectConfig:
    """Configuration for a complete BSAP project."""
    project_name: str
    serial_config: SerialConfig = field(default_factory=SerialConfig)
    slaves: List[SlaveConfig] = field(default_factory=list)
    created_date: str = field(default_factory=lambda: datetime.now().isoformat())
    modified_date: str = field(default_factory=lambda: datetime.now().isoformat())
    version: str = "1.0"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            'project_name': self.project_name,
            'serial_config': self.serial_config.to_dict(),
            'slaves': [s.to_dict() for s in self.slaves],
            'created_date': self.created_date,
            'modified_date': self.modified_date,
            'version': self.version
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ProjectConfig':
        """Create from dictionary."""
        return cls(
            project_name=data['project_name'],
            serial_config=SerialConfig.from_dict(data.get('serial_config', {})),
            slaves=[SlaveConfig.from_dict(s) for s in data.get('slaves', [])],
            created_date=data.get('created_date', datetime.now().isoformat()),
            modified_date=data.get('modified_date', datetime.now().isoformat()),
            version=data.get('version', '1.0')
        )
    
    def save_to_file(self, filepath: str):
        """Save project to JSON file."""
        self.modified_date = datetime.now().isoformat()
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.to_dict(), f, indent=2)
    
    @classmethod
    def load_from_file(cls, filepath: str) -> 'ProjectConfig':
        """Load project from JSON file."""
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return cls.from_dict(data)
    
    def add_slave(self, slave: SlaveConfig):
        """Add a slave to the project."""
        self.slaves.append(slave)
    
    def remove_slave(self, slave_id: int):
        """Remove a slave by ID."""
        self.slaves = [s for s in self.slaves if s.slave_id != slave_id]
    
    def get_slave(self, slave_id: int) -> Optional[SlaveConfig]:
        """Get slave by ID."""
        for slave in self.slaves:
            if slave.slave_id == slave_id:
                return slave
        return None
    
    def get_slave_ids(self) -> List[int]:
        """Get all slave IDs."""
        return [s.slave_id for s in self.slaves]
