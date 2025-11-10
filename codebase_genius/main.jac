"""
Codebase Genius - Ultra Simple Jac API Wrapper
Uses Python backend, Jac only for API exposure (following assignment requirements)
"""

import from dotenv { load_dotenv }
import sys;
import os;

# Load environment
with entry {
    load_dotenv();
    sys.path.append(os.getcwd());
}

# Import Python implementation after path setup
import from run_demo { CodeGeniusSupervisor }

# Main Walker: API endpoint for documentation generation
walker GenerateDocumentation {
    has github_url: str;
    
    obj __specs__ {
        static has auth: bool = False;
    }
    
    can generate with `root entry {
        print(f"🎯 Generating documentation for: {self.github_url}");
        
        # Use Python implementation
        supervisor = CodeGeniusSupervisor(
            github_url=self.github_url,
            output_dir="./outputs"
        );
        
        success = supervisor.run();
        
        if success {
            repo_name = self.github_url.split("/")[-1].replace(".git", "");
            doc_path = f"./outputs/{repo_name}/docs.md";
            
            report {
                "status": "success",
                "repository_name": repo_name,
                "documentation_path": doc_path,
                "files_analyzed": supervisor.total_files,
                "relationships_found": supervisor.total_relationships
            };
        } else {
            report {"status": "error", "message": "Documentation generation failed"};
        }
    }
}

# Walker to list all generated documentation  
walker ListDocumentation {
    obj __specs__ {
        static has auth: bool = False;
    }
    
    can list_docs with `root entry {
        if not os.path.exists("./outputs") {
            report {"status": "error", "message": "No documentation found"};
            disengage;
        }
        
        repos = [d for d in os.listdir("./outputs") if os.path.isdir(os.path.join("./outputs", d))];
        
        report {
            "status": "success",
            "repositories": repos,
            "count": len(repos)
        };
    }
}

# Walker to download documentation
walker DownloadDocumentation {
    has repository_name: str;
    
    obj __specs__ {
        static has auth: bool = False;
    }
    
    can download_docs with `root entry {
        doc_path = f"./outputs/{self.repository_name}/docs.md";
        
        if os.path.exists(doc_path) {
            with open(doc_path, 'r', encoding='utf-8') as f {
                content = f.read();
            }
            report {"status": "success", "documentation": content};
        } else {
            report {"status": "error", "message": "Documentation not found"};
        }
    }
}

# Health check walker
walker HealthCheck {
    obj __specs__ {
        static has auth: bool = False;
    }
    
    can check with `root entry {
        report {"status": "healthy", "service": "Codebase Genius Jac API", "version": "1.0"};
    }
}
