#!/usr/bin/env python3
"""Main entry point for Git Commit Analyzer.

This script analyzes Git commit logs and exports the results as JSON.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

from src.analyzer import GitCommitAnalyzer
from src.utils import setup_logging, validate_date_format, resolve_repository_path


def create_argument_parser() -> argparse.ArgumentParser:
    """Create and configure argument parser.
    
    Returns:
        Configured ArgumentParser instance
    """
    parser = argparse.ArgumentParser(
        description="Analyze Git commit logs and export as JSON",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s /path/to/repo
  %(prog)s /path/to/repo --output commits.json --limit 100
  %(prog)s /path/to/repo --since "2024-01-01" --until "2024-12-31"
  %(prog)s /path/to/repo --verbose
        """
    )
    
    # Positional arguments
    parser.add_argument(
        "repo_path",
        help="Path to the Git repository to analyze"
    )
    
    # Optional arguments
    parser.add_argument(
        "-o", "--output",
        default="commits.json",
        help="Output JSON file path (default: commits.json)"
    )
    
    parser.add_argument(
        "-l", "--limit",
        type=int,
        help="Maximum number of commits to analyze"
    )
    
    parser.add_argument(
        "--since",
        help="Start date for commit range (ISO 8601 format, e.g., '2024-01-01')"
    )
    
    parser.add_argument(
        "--until",
        help="End date for commit range (ISO 8601 format, e.g., '2024-12-31')"
    )
    
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose logging"
    )
    
    parser.add_argument(
        "--stats-only",
        action="store_true",
        help="Show repository statistics only (no JSON export)"
    )
    
    parser.add_argument(
        "--version",
        action="version",
        version="Git Commit Analyzer 1.0.0"
    )
    
    return parser


def validate_arguments(args: argparse.Namespace) -> bool:
    """Validate command line arguments.
    
    Args:
        args: Parsed command line arguments
        
    Returns:
        True if all arguments are valid, False otherwise
    """
    # Validate repository path
    repo_path = resolve_repository_path(args.repo_path)
    if not repo_path:
        print(f"Error: Invalid repository path: {args.repo_path}", file=sys.stderr)
        return False
    
    # Validate date formats
    if args.since and not validate_date_format(args.since):
        print(f"Error: Invalid date format for --since: {args.since}", file=sys.stderr)
        print("Expected ISO 8601 format (e.g., '2024-01-01' or '2024-01-01T10:00:00')", file=sys.stderr)
        return False
    
    if args.until and not validate_date_format(args.until):
        print(f"Error: Invalid date format for --until: {args.until}", file=sys.stderr)
        print("Expected ISO 8601 format (e.g., '2024-01-01' or '2024-01-01T10:00:00')", file=sys.stderr)
        return False
    
    # Validate limit
    if args.limit is not None and args.limit <= 0:
        print(f"Error: Limit must be a positive integer: {args.limit}", file=sys.stderr)
        return False
    
    return True


def show_repository_stats(analyzer: GitCommitAnalyzer) -> None:
    """Display repository statistics.
    
    Args:
        analyzer: GitCommitAnalyzer instance
    """
    print("\n=== Repository Statistics ===")
    stats = analyzer.get_repository_stats()
    
    if stats:
        print(f"Repository Path: {stats.get('repository_path', 'Unknown')}")
        print(f"Total Commits: {stats.get('total_commits', 0)}")
        print(f"First Commit: {stats.get('first_commit_date', 'Unknown')}")
        print(f"Last Commit: {stats.get('last_commit_date', 'Unknown')}")
    else:
        print("Could not retrieve repository statistics")


def main() -> int:
    """Main function.
    
    Returns:
        Exit code (0 for success, 1 for error)
    """
    # Parse command line arguments
    parser = create_argument_parser()
    args = parser.parse_args()
    
    # Set up logging
    logger = setup_logging(args.verbose)
    
    # Validate arguments
    if not validate_arguments(args):
        return 1
    
    try:
        # Initialize analyzer
        logger.info(f"Initializing analyzer for repository: {args.repo_path}")
        analyzer = GitCommitAnalyzer(args.repo_path)
        
        # Show stats only if requested
        if args.stats_only:
            show_repository_stats(analyzer)
            return 0
        
        # Analyze commits
        logger.info("Starting commit analysis...")
        analysis_result = analyzer.analyze_commits(
            limit=args.limit,
            since=args.since,
            until=args.until
        )
        
        # Display summary
        total_commits = len(analysis_result.commits)
        logger.info(f"Analysis completed. Found {total_commits} commits")
        
        if total_commits == 0:
            logger.warning("No commits found matching the specified criteria")
            return 0
        
        # Export to JSON
        logger.info(f"Exporting results to: {args.output}")
        success = analyzer.export_to_json(analysis_result, args.output)
        
        if success:
            # Show summary statistics
            total_files = sum(commit.total_files for commit in analysis_result.commits)
            total_additions = sum(commit.total_additions for commit in analysis_result.commits)
            total_deletions = sum(commit.total_deletions for commit in analysis_result.commits)
            
            print(f"\n=== Analysis Summary ===")
            print(f"Repository: {analysis_result.repository_info.path}")
            print(f"Analyzed Commits: {total_commits}")
            print(f"Total Files Changed: {total_files}")
            print(f"Total Lines Added: {total_additions}")
            print(f"Total Lines Deleted: {total_deletions}")
            print(f"Output File: {args.output}")
            
            logger.info("Analysis completed successfully")
            return 0
        else:
            logger.error("Failed to export results")
            return 1
            
    except ValueError as e:
        logger.error(f"Invalid repository: {e}")
        return 1
    except KeyboardInterrupt:
        logger.info("Analysis interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())