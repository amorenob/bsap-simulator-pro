"""Main controller for BSAP Simulator Pro."""
import logging
from typing import Optional
from src.models import ProjectConfig

logger = logging.getLogger(__name__)


class MainController:
    """Main application controller."""
    
    def __init__(self):
        self.project: Optional[ProjectConfig] = None
        self.project_path: Optional[str] = None
        self.is_modified = False
    
    def create_project(self, name: str) -> ProjectConfig:
        """Create a new project."""
        self.project = ProjectConfig(project_name=name)
        self.project_path = None
        self.is_modified = False
        logger.info(f"Created new project: {name}")
        return self.project
    
    def load_project(self, filepath: str) -> ProjectConfig:
        """Load project from file."""
        self.project = ProjectConfig.load_from_file(filepath)
        self.project_path = filepath
        self.is_modified = False
        logger.info(f"Loaded project from: {filepath}")
        return self.project
    
    def save_project(self, filepath: Optional[str] = None) -> None:
        """Save project to file."""
        if not self.project:
            raise ValueError("No project to save")
        
        save_path = filepath or self.project_path
        if not save_path:
            raise ValueError("No save path specified")
        
        self.project.save_to_file(save_path)
        self.project_path = save_path
        self.is_modified = False
        logger.info(f"Saved project to: {save_path}")
    
    def mark_modified(self):
        """Mark project as modified."""
        self.is_modified = True
    
    def get_project_name(self) -> str:
        """Get current project name."""
        if self.project:
            return self.project.project_name
        return "Untitled"
