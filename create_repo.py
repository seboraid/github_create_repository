#!/usr/bin/env python3

import os
import re
import sys
import json
import getpass
import subprocess
import shutil
from pathlib import Path
from typing import Optional

import requests
import git


class GitHubRepoCreator:
    def __init__(self):
        self._check_dependencies()
        self.github_token = self._get_github_token()
        self.headers = {
            'Authorization': f'token {self.github_token}',
            'Accept': 'application/vnd.github.v3+json'
        }
        
    def _get_github_token(self) -> str:
        """Get GitHub token from environment or user input."""
        token = os.getenv('GITHUB_TOKEN')
        if not token:
            print("GitHub token not found in environment variables.")
            print("Please provide your GitHub personal access token:")
            print("(You can create one at: https://github.com/settings/tokens)")
            token = getpass.getpass("GitHub Token: ")
        return token
    
    def _check_dependencies(self) -> None:
        """Check if required dependencies are installed."""
        print("🔍 Checking dependencies...")
        
        missing_deps = []
        
        # Check for uv
        if not shutil.which('uv'):
            missing_deps.append('uv')
        else:
            print("✅ uv is installed")
        
        # Check for gh CLI
        if not shutil.which('gh'):
            missing_deps.append('gh')
        else:
            print("✅ gh CLI is installed")
        
        if missing_deps:
            print(f"\n❌ Missing dependencies: {', '.join(missing_deps)}")
            print("\n📦 To install missing dependencies with Homebrew:")
            for dep in missing_deps:
                if dep == 'uv':
                    print("   brew install uv")
                elif dep == 'gh':
                    print("   brew install gh")
            print("\n💡 After installation, run this script again.")
            sys.exit(1)
    
    def _validate_repo_name(self, repo_name: str) -> bool:
        """Validate repository name format: user/repository-name"""
        pattern = r'^[a-zA-Z0-9._-]+/[a-zA-Z0-9._-]+$'
        if not re.match(pattern, repo_name):
            return False
        
        parts = repo_name.split('/')
        if len(parts) != 2:
            return False
            
        username, repository = parts
        
        # GitHub username/repo name constraints
        if not (1 <= len(username) <= 39) or not (1 <= len(repository) <= 100):
            return False
            
        return True
    
    def _get_repo_name(self) -> tuple[str, str]:
        """Get and validate repository name from user."""
        while True:
            repo_name = input("\nEnter repository name (format: username/repository-name): ").strip()
            
            if self._validate_repo_name(repo_name):
                username, repository = repo_name.split('/')
                return username, repository
            else:
                print("❌ Invalid format! Please use: username/repository-name")
                print("   - Username: 1-39 characters")
                print("   - Repository: 1-100 characters")
                print("   - Allowed characters: letters, numbers, dots, hyphens, underscores")
    
    def _create_github_repo(self, username: str, repository: str) -> bool:
        """Create repository on GitHub."""
        print(f"\n🔄 Creating repository {username}/{repository}...")
        
        # Check if we're creating in our own account or an organization
        user_response = requests.get('https://api.github.com/user', headers=self.headers)
        if user_response.status_code != 200:
            print("❌ Failed to authenticate with GitHub")
            return False
            
        authenticated_user = user_response.json()['login']
        
        if username == authenticated_user:
            # Create in personal account
            url = 'https://api.github.com/user/repos'
        else:
            # Create in organization
            url = f'https://api.github.com/orgs/{username}/repos'
        
        data = {
            'name': repository,
            'private': False,
            'auto_init': False
        }
        
        response = requests.post(url, headers=self.headers, json=data)
        
        if response.status_code == 201:
            print(f"✅ Repository created successfully!")
            return True
        elif response.status_code == 422:
            error = response.json()
            if 'errors' in error:
                for err in error['errors']:
                    if err.get('code') == 'already_exists':
                        print(f"❌ Repository {username}/{repository} already exists!")
                        return False
            print(f"❌ Repository creation failed: {error.get('message', 'Unknown error')}")
            return False
        else:
            print(f"❌ Failed to create repository. Status: {response.status_code}")
            if response.text:
                try:
                    error = response.json()
                    print(f"Error: {error.get('message', 'Unknown error')}")
                except:
                    print(f"Response: {response.text}")
            return False
    
    def _get_directory_files(self) -> list[Path]:
        """Get all files in current directory (excluding hidden files and common ignores)."""
        current_dir = Path.cwd()
        ignore_patterns = {'.git', '__pycache__', '.pytest_cache', '.venv', 'venv', 
                          'node_modules', '.DS_Store', '*.pyc', '*.pyo'}
        
        files = []
        for item in current_dir.iterdir():
            if item.is_file() and not item.name.startswith('.'):
                if not any(pattern in item.name for pattern in ignore_patterns):
                    files.append(item)
        
        return sorted(files)
    
    def _ask_user_choice(self) -> str:
        """Ask user what to do with the repository."""
        print("\n📁 What would you like to do next?")
        print("1. Add existing files from current directory")
        print("2. Create a README.md file")
        
        while True:
            choice = input("\nEnter your choice (1 or 2): ").strip()
            if choice in ['1', '2']:
                return choice
            print("❌ Please enter 1 or 2")
    
    def _initialize_git_repo(self, username: str, repository: str) -> git.Repo:
        """Initialize git repository and set remote."""
        current_dir = Path.cwd()
        
        # Initialize git repo if not already initialized
        try:
            repo = git.Repo(current_dir)
            print("📂 Using existing git repository")
        except git.exc.InvalidGitRepositoryError:
            repo = git.Repo.init(current_dir)
            print("📂 Initialized new git repository")
        
        # Set remote origin
        remote_url = f"git@github.com:{username}/{repository}.git"
        try:
            origin = repo.remote('origin')
            origin.set_url(remote_url)
            print(f"🔗 Updated origin remote to {remote_url}")
        except:
            repo.create_remote('origin', remote_url)
            print(f"🔗 Added origin remote: {remote_url}")
        
        return repo
    
    def _create_readme(self) -> None:
        """Create a basic README.md file."""
        readme_content = """# Repository Name

Description of your project goes here.

## Installation

```bash
# Add installation instructions here
```

## Usage

```bash
# Add usage examples here
```

## Contributing

Pull requests are welcome. For major changes, please open an issue first to discuss what you would like to change.

## License

[MIT](https://choosealicense.com/licenses/mit/)
"""
        
        readme_path = Path.cwd() / 'README.md'
        readme_path.write_text(readme_content)
        print("📝 Created README.md file")
    
    def _commit_and_push(self, repo: git.Repo, username: str, repository: str) -> bool:
        """Add files, create initial commit, and push to GitHub."""
        try:
            print("\n📦 Preparing files for commit...")
            
            # Add all files to staging area
            repo.git.add(A=True)
            print("✅ Added files to staging area")
            
            # Check if there are any changes to commit
            if not repo.index.diff("HEAD"):
                if not repo.untracked_files:
                    print("ℹ️  No changes to commit")
                    return True
            
            # Create initial commit
            repo.index.commit("Initial commit")
            print("📝 Created initial commit")
            
            # Set main as default branch
            try:
                repo.git.branch('-M', 'main')
                print("🌿 Set main as default branch")
            except git.exc.GitCommandError:
                pass  # Branch might already be main
            
            # Push to origin main branch with upstream tracking
            print("🚀 Pushing to GitHub...")
            origin = repo.remote('origin')
            origin.push(refspec='main:main', set_upstream=True)
            print("✅ Successfully pushed to main branch with upstream tracking")
            
            # Create develop branch if requested
            develop_choice = input("\n🌱 Create develop branch? (y/n): ").strip().lower()
            if develop_choice in ['y', 'yes']:
                try:
                    repo.git.checkout('-b', 'develop')
                    origin.push(refspec='develop:develop', set_upstream=True)
                    repo.git.checkout('main')
                    print("🌱 Created and pushed develop branch with upstream tracking")
                except git.exc.GitCommandError as e:
                    print(f"⚠️  Warning: Could not create develop branch: {e}")
            
            return True
            
        except git.exc.GitCommandError as e:
            print(f"❌ Git operation failed: {e}")
            return False
        except Exception as e:
            print(f"❌ Error during commit/push: {e}")
            return False
    
    def _setup_branch_protection(self, username: str, repository: str) -> None:
        """Set up branch protection rules using GitHub CLI."""
        print("\n🛡️  Setting up branch protection rules...")
        
        try:
            # Main branch protection with best practices
            main_protection_cmd = [
                'gh', 'api', f'repos/{username}/{repository}/branches/main/protection',
                '--method', 'PUT',
                '--field', 'required_status_checks[strict]=true',
                '--field', 'required_status_checks[contexts][]=[]',
                '--field', 'enforce_admins=true',
                '--field', 'required_pull_request_reviews[required_approving_review_count]=1',
                '--field', 'required_pull_request_reviews[dismiss_stale_reviews]=true',
                '--field', 'required_pull_request_reviews[require_code_owner_reviews]=false',
                '--field', 'required_pull_request_reviews[require_last_push_approval]=false',
                '--field', 'restrictions=null',
                '--field', 'allow_force_pushes=false',
                '--field', 'allow_deletions=false',
                '--field', 'block_creations=false'
            ]
            
            result = subprocess.run(main_protection_cmd, capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Main branch protection rules applied")
                print("   - Require pull request reviews (1 approval)")
                print("   - Dismiss stale reviews when new commits are pushed")
                print("   - Enforce for administrators")
                print("   - Prevent force pushes and deletions")
            else:
                print(f"⚠️  Warning: Could not set main branch protection: {result.stderr}")
                print("💡 You may need admin permissions or the repository may be too new")
            
            # Check if develop branch exists and protect it too
            develop_check = subprocess.run(
                ['gh', 'api', f'repos/{username}/{repository}/branches/develop'],
                capture_output=True, text=True
            )
            
            if develop_check.returncode == 0:
                develop_protection_cmd = [
                    'gh', 'api', f'repos/{username}/{repository}/branches/develop/protection',
                    '--method', 'PUT',
                    '--field', 'required_status_checks[strict]=true',
                    '--field', 'required_status_checks[contexts][]=[]',
                    '--field', 'enforce_admins=false',
                    '--field', 'required_pull_request_reviews[required_approving_review_count]=1',
                    '--field', 'required_pull_request_reviews[dismiss_stale_reviews]=true',
                    '--field', 'required_pull_request_reviews[require_code_owner_reviews]=false',
                    '--field', 'required_pull_request_reviews[require_last_push_approval]=false',
                    '--field', 'restrictions=null',
                    '--field', 'allow_force_pushes=false',
                    '--field', 'allow_deletions=false',
                    '--field', 'block_creations=false'
                ]
                
                result = subprocess.run(develop_protection_cmd, capture_output=True, text=True)
                if result.returncode == 0:
                    print("✅ Develop branch protection rules applied")
                else:
                    print(f"⚠️  Warning: Could not set develop branch protection: {result.stderr}")
        
        except Exception as e:
            print(f"⚠️  Warning: Could not set up branch protection: {e}")
            print("💡 You can set up branch protection manually in GitHub repository settings")
    
    def run(self):
        """Main execution flow."""
        print("🚀 GitHub Repository Creator")
        print("=" * 40)
        
        # Get repository name
        username, repository = self._get_repo_name()
        
        # Create GitHub repository
        if not self._create_github_repo(username, repository):
            sys.exit(1)
        
        # Initialize git repository
        repo = self._initialize_git_repo(username, repository)
        
        # Ask user what to do
        choice = self._ask_user_choice()
        
        if choice == '1':
            # Add existing files
            files = self._get_directory_files()
            if files:
                print(f"\n📁 Found {len(files)} files in current directory:")
                for file in files[:10]:  # Show first 10 files
                    print(f"   - {file.name}")
                if len(files) > 10:
                    print(f"   ... and {len(files) - 10} more files")
                
                confirm = input(f"\nAdd these files to the repository? (y/n): ").strip().lower()
                if confirm not in ['y', 'yes']:
                    print("❌ Operation cancelled")
                    sys.exit(0)
            else:
                print("📁 No files found in current directory")
                create_readme = input("Create README.md instead? (y/n): ").strip().lower()
                if create_readme in ['y', 'yes']:
                    self._create_readme()
        
        elif choice == '2':
            # Create README.md
            self._create_readme()
        
        # Commit and push
        success = self._commit_and_push(repo, username, repository)
        
        if success:
            # Set up branch protection rules
            self._setup_branch_protection(username, repository)
            
            print(f"\n✅ Repository successfully created and configured!")
            print(f"🔗 Visit: https://github.com/{username}/{repository}")
            print(f"\n📋 What was set up:")
            print(f"   - Repository created on GitHub")
            print(f"   - Local git repository initialized")
            print(f"   - Main branch created and pushed")
            if 'develop' in [ref.name for ref in repo.refs]:
                print(f"   - Develop branch created and pushed")
            print(f"   - Branch protection rules applied")
        else:
            print(f"\n⚠️  Repository created but push failed")
            print(f"🔗 Visit: https://github.com/{username}/{repository}")
            print("💡 You can manually push your changes later")


def main():
    try:
        creator = GitHubRepoCreator()
        creator.run()
    except KeyboardInterrupt:
        print("\n\n❌ Operation cancelled by user")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()