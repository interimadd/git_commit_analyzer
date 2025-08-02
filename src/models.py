"""Data models for Git commit analysis."""

from dataclasses import dataclass
from typing import Dict, List, Any
from datetime import datetime


@dataclass
class FileChange:
    """Represents a file change in a commit.
    
    Attributes:
        filename: The path of the changed file
        additions: Number of lines added
        deletions: Number of lines deleted
        change_type: Type of change (added, deleted, modified, renamed)
    """
    filename: str
    additions: int
    deletions: int
    change_type: str

    def to_dict(self) -> Dict[str, Any]:
        """Convert FileChange to dictionary for JSON serialization.
        
        Returns:
            Dictionary representation of the file change
        """
        return {
            "filename": self.filename,
            "additions": self.additions,
            "deletions": self.deletions,
            "change_type": self.change_type
        }


@dataclass
class CommitInfo:
    """Represents information about a Git commit.
    
    Attributes:
        commit_hash: The SHA hash of the commit
        timestamp: ISO 8601 formatted timestamp
        author_name: Name of the commit author
        author_email: Email of the commit author
        message: Commit message (first line only)
        message_full: Complete commit message as list of lines
        files: List of file changes in this commit
    """
    commit_hash: str
    timestamp: str
    author_name: str
    author_email: str
    message: str
    message_full: List[str]
    files: List[FileChange]

    @property
    def total_files(self) -> int:
        """Get total number of files changed.
        
        Returns:
            Number of files changed in this commit
        """
        return len(self.files)

    @property
    def total_additions(self) -> int:
        """Get total number of lines added.
        
        Returns:
            Total lines added across all files
        """
        return sum(file_change.additions for file_change in self.files)

    @property
    def total_deletions(self) -> int:
        """Get total number of lines deleted.
        
        Returns:
            Total lines deleted across all files
        """
        return sum(file_change.deletions for file_change in self.files)

    def to_dict(self) -> Dict[str, Any]:
        """Convert CommitInfo to dictionary for JSON serialization.
        
        Returns:
            Dictionary representation of the commit info
        """
        return {
            "commit_hash": self.commit_hash,
            "timestamp": self.timestamp,
            "author": {
                "name": self.author_name,
                "email": self.author_email
            },
            "message": self.message,
            "message_full": self.message_full,
            "statistics": {
                "total_files": self.total_files,
                "total_additions": self.total_additions,
                "total_deletions": self.total_deletions
            },
            "files": [file_change.to_dict() for file_change in self.files]
        }


@dataclass
class RepositoryInfo:
    """Represents information about the analyzed repository.
    
    Attributes:
        path: Path to the repository
        analyzed_at: Timestamp when analysis was performed
        total_commits: Total number of commits analyzed
    """
    path: str
    analyzed_at: str
    total_commits: int

    def to_dict(self) -> Dict[str, Any]:
        """Convert RepositoryInfo to dictionary for JSON serialization.
        
        Returns:
            Dictionary representation of the repository info
        """
        return {
            "path": self.path,
            "analyzed_at": self.analyzed_at,
            "total_commits": self.total_commits
        }


@dataclass
class AnalysisResult:
    """Represents the complete analysis result.
    
    Attributes:
        repository_info: Information about the analyzed repository
        commits: List of commit information
    """
    repository_info: RepositoryInfo
    commits: List[CommitInfo]

    def to_dict(self) -> Dict[str, Any]:
        """Convert AnalysisResult to dictionary for JSON serialization.
        
        Returns:
            Dictionary representation of the complete analysis result
        """
        return {
            "repository_info": self.repository_info.to_dict(),
            "commits": [commit.to_dict() for commit in self.commits]
        }