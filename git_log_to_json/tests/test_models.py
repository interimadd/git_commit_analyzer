"""Tests for data models."""

import pytest
from datetime import datetime

from src.models import FileChange, CommitInfo, RepositoryInfo, AnalysisResult


class TestFileChange:
    """Test cases for FileChange class."""

    def test_file_change_creation(self):
        """Test FileChange object creation."""
        file_change = FileChange(
            filename="test.py",
            additions=10,
            deletions=5,
            change_type="modified"
        )
        
        assert file_change.filename == "test.py"
        assert file_change.additions == 10
        assert file_change.deletions == 5
        assert file_change.change_type == "modified"

    def test_file_change_to_dict(self):
        """Test FileChange to_dict method."""
        file_change = FileChange(
            filename="src/main.py",
            additions=15,
            deletions=3,
            change_type="modified"
        )
        
        expected_dict = {
            "filename": "src/main.py",
            "additions": 15,
            "deletions": 3,
            "change_type": "modified"
        }
        
        assert file_change.to_dict() == expected_dict

    def test_file_change_binary_file(self):
        """Test FileChange with binary file (zero stats)."""
        file_change = FileChange(
            filename="image.png",
            additions=0,
            deletions=0,
            change_type="added"
        )
        
        assert file_change.additions == 0
        assert file_change.deletions == 0
        assert file_change.change_type == "added"


class TestCommitInfo:
    """Test cases for CommitInfo class."""

    def test_commit_info_creation(self):
        """Test CommitInfo object creation."""
        files = [
            FileChange("file1.py", 10, 5, "modified"),
            FileChange("file2.py", 20, 0, "added")
        ]
        
        commit = CommitInfo(
            commit_hash="abc123",
            timestamp="2024-01-01T10:00:00Z",
            author_name="John Doe",
            author_email="john@example.com",
            message="Test commit",
            message_full=["Test commit", "This is a test commit message"],
            files=files
        )
        
        assert commit.commit_hash == "abc123"
        assert commit.timestamp == "2024-01-01T10:00:00Z"
        assert commit.author_name == "John Doe"
        assert commit.author_email == "john@example.com"
        assert commit.message == "Test commit"
        assert len(commit.files) == 2

    def test_commit_info_statistics(self):
        """Test CommitInfo statistics properties."""
        files = [
            FileChange("file1.py", 10, 5, "modified"),
            FileChange("file2.py", 20, 0, "added"),
            FileChange("file3.py", 0, 15, "deleted")
        ]
        
        commit = CommitInfo(
            commit_hash="abc123",
            timestamp="2024-01-01T10:00:00Z",
            author_name="John Doe",
            author_email="john@example.com",
            message="Test commit",
            message_full=["Test commit", "This is a test commit message"],
            files=files
        )
        
        assert commit.total_files == 3
        assert commit.total_additions == 30  # 10 + 20 + 0
        assert commit.total_deletions == 20  # 5 + 0 + 15

    def test_commit_info_to_dict(self):
        """Test CommitInfo to_dict method."""
        files = [
            FileChange("file1.py", 10, 5, "modified")
        ]
        
        commit = CommitInfo(
            commit_hash="abc123",
            timestamp="2024-01-01T10:00:00Z",
            author_name="John Doe",
            author_email="john@example.com",
            message="Test commit",
            message_full=["Test commit", "This is a test commit message"],
            files=files
        )
        
        result_dict = commit.to_dict()
        
        assert result_dict["commit_hash"] == "abc123"
        assert result_dict["timestamp"] == "2024-01-01T10:00:00Z"
        assert result_dict["author"]["name"] == "John Doe"
        assert result_dict["author"]["email"] == "john@example.com"
        assert result_dict["message"] == "Test commit"
        assert result_dict["message_full"] == ["Test commit", "This is a test commit message"]
        assert result_dict["statistics"]["total_files"] == 1
        assert result_dict["statistics"]["total_additions"] == 10
        assert result_dict["statistics"]["total_deletions"] == 5
        assert len(result_dict["files"]) == 1

    def test_commit_info_empty_files(self):
        """Test CommitInfo with no file changes."""
        commit = CommitInfo(
            commit_hash="abc123",
            timestamp="2024-01-01T10:00:00Z",
            author_name="John Doe",
            author_email="john@example.com",
            message="Empty commit",
            message_full=["Empty commit"],
            files=[]
        )
        
        assert commit.total_files == 0
        assert commit.total_additions == 0
        assert commit.total_deletions == 0


class TestRepositoryInfo:
    """Test cases for RepositoryInfo class."""

    def test_repository_info_creation(self):
        """Test RepositoryInfo object creation."""
        repo_info = RepositoryInfo(
            path="/path/to/repo",
            analyzed_at="2024-01-01T12:00:00Z",
            total_commits=100
        )
        
        assert repo_info.path == "/path/to/repo"
        assert repo_info.analyzed_at == "2024-01-01T12:00:00Z"
        assert repo_info.total_commits == 100

    def test_repository_info_to_dict(self):
        """Test RepositoryInfo to_dict method."""
        repo_info = RepositoryInfo(
            path="/path/to/repo",
            analyzed_at="2024-01-01T12:00:00Z",
            total_commits=50
        )
        
        expected_dict = {
            "path": "/path/to/repo",
            "analyzed_at": "2024-01-01T12:00:00Z",
            "total_commits": 50
        }
        
        assert repo_info.to_dict() == expected_dict


class TestAnalysisResult:
    """Test cases for AnalysisResult class."""

    def test_analysis_result_creation(self):
        """Test AnalysisResult object creation."""
        repo_info = RepositoryInfo(
            path="/path/to/repo",
            analyzed_at="2024-01-01T12:00:00Z",
            total_commits=2
        )
        
        commits = [
            CommitInfo(
                commit_hash="abc123",
                timestamp="2024-01-01T10:00:00Z",
                author_name="John Doe",
                author_email="john@example.com",
                message="First commit",
                message_full=["First commit", "Initial implementation"],
                files=[FileChange("file1.py", 10, 0, "added")]
            ),
            CommitInfo(
                commit_hash="def456",
                timestamp="2024-01-01T11:00:00Z",
                author_name="Jane Doe",
                author_email="jane@example.com",
                message="Second commit",
                message_full=["Second commit", "Bug fixes and improvements"],
                files=[FileChange("file2.py", 5, 2, "modified")]
            )
        ]
        
        analysis_result = AnalysisResult(
            repository_info=repo_info,
            commits=commits
        )
        
        assert analysis_result.repository_info == repo_info
        assert len(analysis_result.commits) == 2

    def test_analysis_result_to_dict(self):
        """Test AnalysisResult to_dict method."""
        repo_info = RepositoryInfo(
            path="/path/to/repo",
            analyzed_at="2024-01-01T12:00:00Z",
            total_commits=1
        )
        
        commits = [
            CommitInfo(
                commit_hash="abc123",
                timestamp="2024-01-01T10:00:00Z",
                author_name="John Doe",
                author_email="john@example.com",
                message="Test commit",
                message_full=["Test commit", "This is a test commit message"],
                files=[FileChange("file1.py", 10, 5, "modified")]
            )
        ]
        
        analysis_result = AnalysisResult(
            repository_info=repo_info,
            commits=commits
        )
        
        result_dict = analysis_result.to_dict()
        
        assert "repository_info" in result_dict
        assert "commits" in result_dict
        assert result_dict["repository_info"]["path"] == "/path/to/repo"
        assert len(result_dict["commits"]) == 1
        assert result_dict["commits"][0]["commit_hash"] == "abc123"

    def test_analysis_result_empty_commits(self):
        """Test AnalysisResult with no commits."""
        repo_info = RepositoryInfo(
            path="/path/to/repo",
            analyzed_at="2024-01-01T12:00:00Z",
            total_commits=0
        )
        
        analysis_result = AnalysisResult(
            repository_info=repo_info,
            commits=[]
        )
        
        result_dict = analysis_result.to_dict()
        
        assert len(result_dict["commits"]) == 0
        assert result_dict["repository_info"]["total_commits"] == 0