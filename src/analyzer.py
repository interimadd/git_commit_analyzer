"""Git commit analyzer implementation."""

import json
import logging
import re
import subprocess
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict, Any

from .models import CommitInfo, FileChange, RepositoryInfo, AnalysisResult


class GitCommitAnalyzer:
    """Analyzes Git commit logs and extracts structured information.
    
    This class provides functionality to extract commit information from
    Git repositories and convert them to structured data formats.
    """

    def __init__(self, repo_path: str):
        """Initialize the analyzer with a repository path.
        
        Args:
            repo_path: Path to the Git repository
            
        Raises:
            ValueError: If the repository path is invalid or not a Git repository
        """
        self.repo_path = Path(repo_path).resolve()
        self.logger = logging.getLogger(__name__)
        
        # Validate repository
        if not self._is_valid_git_repository():
            raise ValueError(f"Invalid Git repository: {self.repo_path}")

    def _is_valid_git_repository(self) -> bool:
        """Check if the given path is a valid Git repository.
        
        Returns:
            True if valid Git repository, False otherwise
        """
        try:
            result = self._execute_git_command(["rev-parse", "--git-dir"])
            return result is not None
        except subprocess.CalledProcessError:
            return False

    def _execute_git_command(self, command: List[str]) -> Optional[str]:
        """Execute a Git command and return the output.
        
        Args:
            command: List of command arguments
            
        Returns:
            Command output as string, or None if command failed
            
        Raises:
            subprocess.CalledProcessError: If Git command fails
        """
        full_command = ["git"] + command
        self.logger.debug(f"Executing command: {' '.join(full_command)}")
        
        try:
            result = subprocess.run(
                full_command,
                cwd=self.repo_path,
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            self.logger.error(f"Git command failed: {e}")
            self.logger.error(f"Error output: {e.stderr}")
            raise

    def analyze_commits(
        self,
        limit: Optional[int] = None,
        since: Optional[str] = None,
        until: Optional[str] = None
    ) -> AnalysisResult:
        """Analyze commits in the repository.
        
        Args:
            limit: Maximum number of commits to analyze
            since: Start date for commit range (ISO 8601 format)
            until: End date for commit range (ISO 8601 format)
            
        Returns:
            AnalysisResult containing repository info and commit data
        """
        self.logger.info(f"Starting commit analysis for repository: {self.repo_path}")
        
        # Build git log command
        command = ["log", "--pretty=format:COMMIT:%H|%ai|%an|%ae|%s%nMESSAGE_FULL:%B%nEND_MESSAGE", "--numstat"]
        
        if limit:
            command.extend(["-n", str(limit)])
        if since:
            command.extend(["--since", since])
        if until:
            command.extend(["--until", until])
            
        # Execute git log command
        log_output = self._execute_git_command(command)
        if not log_output:
            self.logger.warning("No commit data found")
            commits = []
        else:
            commits = self._parse_commit_log(log_output)
        
        # Create repository info
        repo_info = RepositoryInfo(
            path=str(self.repo_path),
            analyzed_at=datetime.now().isoformat(),
            total_commits=len(commits)
        )
        
        self.logger.info(f"Analysis completed. Found {len(commits)} commits")
        return AnalysisResult(repository_info=repo_info, commits=commits)

    def _parse_commit_log(self, log_output: str) -> List[CommitInfo]:
        """Parse git log output into CommitInfo objects.
        
        Args:
            log_output: Raw output from git log command
            
        Returns:
            List of parsed CommitInfo objects
        """
        commits = []
        lines = log_output.split('\n')
        current_commit = None
        current_files = []
        current_message_full = []
        in_message_full = False
        
        for line in lines:
            if line.startswith('COMMIT:'):
                # Save previous commit if exists
                if current_commit:
                    current_commit.files = current_files
                    current_commit.message_full = current_message_full
                    commits.append(current_commit)
                
                # Parse new commit header
                current_commit = self._parse_commit_header(line)
                current_files = []
                current_message_full = []
                in_message_full = False
                
            elif line.startswith('MESSAGE_FULL:'):
                # Start collecting full message
                in_message_full = True
                message_content = line[13:]  # Remove 'MESSAGE_FULL:' prefix
                if message_content.strip():
                    current_message_full.append(message_content)
                    
            elif line == 'END_MESSAGE':
                # End of full message
                in_message_full = False
                
            elif in_message_full:
                # Collect message lines
                current_message_full.append(line)
                
            elif line.strip() and current_commit and '\t' in line:
                # Parse file change line
                file_change = self._parse_file_change(line)
                if file_change:
                    current_files.append(file_change)
        
        # Don't forget the last commit
        if current_commit:
            current_commit.files = current_files
            current_commit.message_full = current_message_full
            commits.append(current_commit)
        
        return commits

    def _parse_commit_header(self, header_line: str) -> CommitInfo:
        """Parse commit header line into CommitInfo.
        
        Args:
            header_line: Line starting with 'COMMIT:' containing commit metadata
            
        Returns:
            CommitInfo object with basic commit information
        """
        # Remove 'COMMIT:' prefix and split by '|'
        parts = header_line[7:].split('|', 4)
        
        if len(parts) != 5:
            raise ValueError(f"Invalid commit header format: {header_line}")
        
        commit_hash, timestamp, author_name, author_email, message = parts
        
        return CommitInfo(
            commit_hash=commit_hash,
            timestamp=timestamp,
            author_name=author_name,
            author_email=author_email,
            message=message,
            message_full=[],  # Will be populated later
            files=[]  # Will be populated later
        )

    def _parse_file_change(self, file_line: str) -> Optional[FileChange]:
        """Parse a file change line from git log --numstat output.
        
        Args:
            file_line: Line containing file change statistics
            
        Returns:
            FileChange object or None if line cannot be parsed
        """
        parts = file_line.split('\t')
        if len(parts) < 3:
            return None
        
        additions_str, deletions_str, filename = parts[0], parts[1], parts[2]
        
        # Handle binary files (marked with '-')
        try:
            additions = 0 if additions_str == '-' else int(additions_str)
            deletions = 0 if deletions_str == '-' else int(deletions_str)
        except ValueError:
            self.logger.warning(f"Could not parse file stats: {file_line}")
            return None
        
        # Determine change type
        change_type = self._determine_change_type(additions, deletions, filename)
        
        return FileChange(
            filename=filename,
            additions=additions,
            deletions=deletions,
            change_type=change_type
        )

    def _determine_change_type(self, additions: int, deletions: int, filename: str) -> str:
        """Determine the type of file change.
        
        Args:
            additions: Number of lines added
            deletions: Number of lines deleted
            filename: Name of the file
            
        Returns:
            String describing the change type
        """
        if additions > 0 and deletions == 0:
            return "added"
        elif additions == 0 and deletions > 0:
            return "deleted"
        elif additions > 0 and deletions > 0:
            return "modified"
        else:
            return "unchanged"

    def export_to_json(
        self,
        analysis_result: AnalysisResult,
        output_path: str,
        indent: int = 2
    ) -> bool:
        """Export analysis result to JSON file.
        
        Args:
            analysis_result: The analysis result to export
            output_path: Path to the output JSON file
            indent: JSON indentation level
            
        Returns:
            True if export successful, False otherwise
        """
        try:
            output_file = Path(output_path)
            output_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(analysis_result.to_dict(), f, indent=indent, ensure_ascii=False)
            
            self.logger.info(f"Analysis result exported to: {output_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to export JSON: {e}")
            return False

    def get_repository_stats(self) -> Dict[str, Any]:
        """Get basic statistics about the repository.
        
        Returns:
            Dictionary containing repository statistics
        """
        try:
            # Get total commit count
            total_commits_output = self._execute_git_command(["rev-list", "--count", "HEAD"])
            total_commits = int(total_commits_output) if total_commits_output else 0
            
            # Get first and last commit dates
            first_commit_output = self._execute_git_command([
                "log", "--reverse", "--pretty=format:%ai", "-1"
            ])
            last_commit_output = self._execute_git_command([
                "log", "--pretty=format:%ai", "-1"
            ])
            
            return {
                "total_commits": total_commits,
                "first_commit_date": first_commit_output,
                "last_commit_date": last_commit_output,
                "repository_path": str(self.repo_path)
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get repository stats: {e}")
            return {}