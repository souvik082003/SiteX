import httpx
import re
import zipfile
import tempfile
import os
import shutil
from typing import Any, Dict, List
from pathlib import Path

# Size limit: 50MB
MAX_ZIP_SIZE_BYTES = 50 * 1024 * 1024 

FILENAME_REGEXES = [
    (r"\.env.*", "Exposed Environment File", "Critical: Contains API keys and database credentials"),
    (r".*\.pem$", "Exposed Private Key", "Critical: Private SSL or SSH key leaked"),
    (r"id_rsa$|id_dsa$|id_ed25519$|id_ecdsa$", "Exposed SSH Key", "Critical: Private SSH key allows server access"),
    (r"\.aws/credentials", "AWS Credentials", "Critical: AWS access keys leaked"),
    (r"\.htpasswd", "Exposed htpasswd", "High: Server basic authentication credentials"),
    (r".*\.sqlite3$|.*\.db$", "Exposed Database", "High: SQLite database file committed to repository"),
    (r"wp-config\.php(\.bak)?", "WordPress Config", "High: Database credentials and salt keys for WordPress"),
]

CONTENT_REGEXES = [
    (r"AKIA[0-9A-Z]{16}", "AWS Access Key", "Severe Critical: Hardcoded AWS Access Key inside source code"),
    (r"AIza[0-9A-Za-z\-_]{35}", "Google API Key", "Severe Critical: Hardcoded Google API Key inside source code"),
    (r"(?i)(?:password|db_pass|db_password)\s*[:=]\s*['\"]([a-zA-Z0-9_\-\.\!@#\$%\^&\*]{6,})['\"]", "Hardcoded Password", "Severe Critical: Hardcoded password inside source code"),
    (r"(?i)(?:api_key|secret_key|client_secret|auth_token)\s*[:=]\s*['\"]([a-zA-Z0-9_\-\.\!@#\$%\^&\*]{8,})['\"]", "Hardcoded Secret/Token", "Severe Critical: Hardcoded API Key or Secret Token"),
    (r"xox[baprs]-[0-9]{12}-[0-9]{12}-[a-zA-Z0-9]{24}", "Slack Token", "Severe Critical: Hardcoded Slack Token"),
    (r"ghp_[a-zA-Z0-9]{36}", "GitHub PAT", "Severe Critical: Hardcoded GitHub Personal Access Token"),
    (r"eyJ[a-zA-Z0-9_-]*\.[a-zA-Z0-9_-]*\.[a-zA-Z0-9_-]*", "Hardcoded JWT", "High: Possible hardcoded JSON Web Token"),
]

IGNORE_DIRS = {".git", "node_modules", "venv", "env", ".venv", "__pycache__", "dist", "build", ".next", "coverage", "vendor"}
IGNORE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".mp4", ".mp3", ".zip", ".tar", ".gz", ".woff", ".woff2", ".ttf", ".eot", ".svg", ".ico", ".pyc", ".class"}

async def scan_github_repo(repo_url: str) -> Dict[str, Any]:
    """
    Scans a GitHub repository for leaked secrets by downloading and extracting the code.
    """
    results = {
        "status": "success",
        "repo": "",
        "default_branch": "",
        "leaked_files": [],
        "error": None
    }
    
    match = re.search(r"github\.com/([^/]+)/([^/]+)", repo_url)
    if not match:
        results["status"] = "error"
        results["error"] = "Invalid GitHub URL format."
        return results
        
    owner, repo = match.groups()
    repo = repo.replace(".git", "")
    results["repo"] = f"{owner}/{repo}"
    
    headers = {
        "Accept": "application/vnd.github.v3+json",
        "User-Agent": "SiteX-Scanner"
    }

    temp_dir = tempfile.mkdtemp()
    zip_path = os.path.join(temp_dir, "repo.zip")
    extract_dir = os.path.join(temp_dir, "extracted")
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            # 1. Get default branch
            repo_api_url = f"https://api.github.com/repos/{owner}/{repo}"
            repo_resp = await client.get(repo_api_url, headers=headers)
            
            if repo_resp.status_code == 404:
                raise Exception("Repository not found or is private.")
            repo_resp.raise_for_status()
            default_branch = repo_resp.json().get("default_branch", "main")
            results["default_branch"] = default_branch
            
            # 2. Download ZIP
            zip_url = f"https://github.com/{owner}/{repo}/archive/refs/heads/{default_branch}.zip"
            
            async with client.stream("GET", zip_url, follow_redirects=True) as stream_resp:
                stream_resp.raise_for_status()
                downloaded_size = 0
                
                with open(zip_path, "wb") as f:
                    async for chunk in stream_resp.aiter_bytes(chunk_size=8192):
                        downloaded_size += len(chunk)
                        if downloaded_size > MAX_ZIP_SIZE_BYTES:
                            raise Exception("Repository is too large to scan (>50MB).")
                        f.write(chunk)
                        
            # 3. Extract ZIP
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(extract_dir)
                
            # 4. Deep Code Scan
            _deep_scan_directory(extract_dir, results["leaked_files"])
            
    except Exception as e:
        results["status"] = "error"
        results["error"] = str(e)
    finally:
        # 5. Cleanup temp directory
        shutil.rmtree(temp_dir, ignore_errors=True)
        
    return results

def _deep_scan_directory(base_dir: str, leaked_files: List[Dict]):
    """Recursively scans files in directory for filename and content regexes."""
    base_path = Path(base_dir)
    
    for root, dirs, files in os.walk(base_dir):
        # Filter out ignored directories
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        
        for file in files:
            file_path = Path(root) / file
            
            # Get relative path starting after the root zip folder (e.g. repo-main/src/app.js -> src/app.js)
            try:
                rel_path_parts = file_path.relative_to(base_path).parts
                if len(rel_path_parts) > 1:
                    display_path = "/".join(rel_path_parts[1:])
                else:
                    display_path = file
            except ValueError:
                display_path = file
                
            # 1. Check Filename
            filename_matched = False
            for pattern, name, description in FILENAME_REGEXES:
                if re.match(pattern, file, re.IGNORECASE):
                    if file in [".env.example", ".env.sample", "wp-config-sample.php"]:
                        continue
                        
                    severity = description.split(":")[0].strip().lower()
                    leaked_files.append({
                        "path": display_path,
                        "type": name,
                        "description": description,
                        "severity": severity,
                        "line": None,
                        "snippet": None
                    })
                    filename_matched = True
                    break # Only match one filename pattern
            
            # Skip content scan for binary files or if filename already matched a dangerous full file
            if filename_matched or file_path.suffix.lower() in IGNORE_EXTS:
                continue
                
            # 2. Check File Content
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    lines = f.readlines()
                    
                for i, line in enumerate(lines):
                    # Skip extremely long lines (e.g. minified JS) to save CPU
                    if len(line) > 1000:
                        continue
                        
                    for pattern, name, description in CONTENT_REGEXES:
                        match = re.search(pattern, line)
                        if match:
                            severity = "critical" if "Severe Critical" in description else description.split(":")[0].strip().lower()
                            
                            # Grab snippet (current line + context if needed, but let's just do current line, stripped)
                            snippet = line.strip()
                            if len(snippet) > 100:
                                snippet = snippet[:97] + "..."
                                
                            # Only add if it's a real match (basic false positive filtering)
                            if "example" in snippet.lower() or "dummy" in snippet.lower() or "your_" in snippet.lower() or "..." in snippet:
                                continue
                                
                            leaked_files.append({
                                "path": display_path,
                                "type": name,
                                "description": description,
                                "severity": severity,
                                "line": i + 1,
                                "snippet": snippet
                            })
                            # One match per line is enough
                            break
            except Exception:
                # Unreadable file (binary or weird encoding)
                pass
