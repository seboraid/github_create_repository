# GitHub Repository Creator

A Python script that automates GitHub repository creation with best practices, including branch protection rules and proper Git workflow setup.

## Features

- ✅ **Repository Creation**: Creates GitHub repositories via API
- ✅ **Name Validation**: Validates repository names in `user/repository-name` format
- ✅ **Branch Management**: Creates main and optional develop branches
- ✅ **Branch Protection**: Applies enterprise-grade protection rules
- ✅ **File Management**: Add existing files or create README.md
- ✅ **Dependency Checks**: Verifies required tools are installed

## Prerequisites

### Required Tools

The script will check for these dependencies and provide installation instructions:

1. **uv** (Python package manager)
2. **gh** (GitHub CLI)

### Installation with Homebrew

```bash
# Install uv
brew install uv

# Install GitHub CLI
brew install gh
```

### GitHub Authentication

Authenticate with GitHub CLI:

```bash
gh auth login
```

Follow the prompts to authenticate with your GitHub account.

### GitHub Token (Alternative)

If you prefer using a personal access token, set the environment variable:

```bash
export GITHUB_TOKEN="your_personal_access_token"
```

Create a token at: https://github.com/settings/tokens

Required permissions:
- `repo` (Full control of private repositories)
- `admin:repo_hook` (Admin access to repository hooks)

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies using uv**:
   ```bash
   uv sync
   ```

3. **Make the script executable** (optional):
   ```bash
   chmod +x create_repo.py
   ```

## Usage

### Method 1: Using uv run (Recommended)

```bash
uv run create_repo.py
```

### Method 2: Activate virtual environment

```bash
# Activate the uv environment
source .venv/bin/activate

# Run the script
python create_repo.py
```

### Method 3: Direct execution (if made executable)

```bash
./create_repo.py
```

## Workflow

The script will guide you through the following steps:

1. **Dependency Check**: Verifies uv and gh are installed
2. **Repository Name**: Enter name in `username/repository-name` format
3. **Repository Creation**: Creates the repository on GitHub
4. **Git Initialization**: Sets up local git repository
5. **Content Choice**: 
   - Add existing files from current directory, or
   - Create a basic README.md file
6. **Branch Setup**: 
   - Creates and pushes main branch
   - Optionally creates develop branch
7. **Branch Protection**: Applies security rules to branches

## Branch Protection Rules

The script applies these security best practices:

### Main Branch
- ✅ Require pull request reviews (1 approval)
- ✅ Dismiss stale reviews on new commits
- ✅ Enforce for administrators
- ✅ Prevent force pushes
- ✅ Prevent branch deletion
- ✅ Require status checks to be up to date

### Develop Branch (if created)
- ✅ Same rules as main branch
- ✅ Less strict enforcement for administrators

## Example Session

```bash
$ uv run create_repo.py

🚀 GitHub Repository Creator
========================================

🔍 Checking dependencies...
✅ uv is installed
✅ gh CLI is installed

Enter repository name (format: username/repository-name): myuser/awesome-project

🔄 Creating repository myuser/awesome-project...
✅ Repository created successfully!
📂 Initialized new git repository
🔗 Added origin remote: https://github.com/myuser/awesome-project.git

📁 What would you like to do next?
1. Add existing files from current directory
2. Create a README.md file

Enter your choice (1 or 2): 2
📝 Created README.md file
📝 Created initial commit
🌿 Set main as default branch
🚀 Pushed to main branch

🌱 Create develop branch? (y/n): y
🌱 Created and pushed develop branch

🛡️ Setting up branch protection rules...
✅ Main branch protection rules applied
   - Require pull request reviews (1 approval)
   - Dismiss stale reviews when new commits are pushed
   - Enforce for administrators
   - Prevent force pushes and deletions
✅ Develop branch protection rules applied

✅ Repository successfully created and configured!
🔗 Visit: https://github.com/myuser/awesome-project

📋 What was set up:
   - Repository created on GitHub
   - Local git repository initialized
   - Main branch created and pushed
   - Develop branch created and pushed
   - Branch protection rules applied
```

## Troubleshooting

### Permission Issues

If branch protection fails:
- Ensure you have admin permissions on the repository
- For organization repositories, check your role and permissions
- Branch protection can be set up manually in GitHub repository settings

### Authentication Issues

```bash
# Re-authenticate with GitHub CLI
gh auth logout
gh auth login

# Or set token manually
export GITHUB_TOKEN="your_token_here"
```

### Missing Dependencies

The script will show installation commands if dependencies are missing:

```bash
❌ Missing dependencies: uv, gh

📦 To install missing dependencies with Homebrew:
   brew install uv
   brew install gh

💡 After installation, run this script again.
```

## File Structure

```
github-create-repo/
├── README.md              # This file
├── pyproject.toml          # uv configuration and dependencies
├── create_repo.py          # Main script
└── .venv/                  # Virtual environment (created by uv)
```

## Dependencies

- **requests**: HTTP library for GitHub API calls
- **gitpython**: Git operations from Python
- **Python 3.8+**: Required Python version

## License

This project is open source and available under the MIT License.