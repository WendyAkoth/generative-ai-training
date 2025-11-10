"""
Streamlit Frontend for Codebase Genius
Simple UI for interacting with the documentation generation system
"""

import streamlit as st
import subprocess
import os
import sys
import json
from datetime import datetime

# Import Python implementation
try:
    from run_demo import CodeGeniusSupervisor
    PYTHON_BACKEND_AVAILABLE = True
except:
    PYTHON_BACKEND_AVAILABLE = False

# Import Jac client
try:
    from jac_client import JacClient
    jac_client = JacClient()
    JAC_CLIENT_AVAILABLE = True
except:
    JAC_CLIENT_AVAILABLE = False
    jac_client = None

st.set_page_config(
    page_title="Codebase Genius",
    page_icon="🎯",
    layout="wide"
)

# Title
st.title("🎯 Codebase Genius")
st.markdown("### AI-Powered Code Documentation System")
st.markdown("---")

# Sidebar
with st.sidebar:
    st.header("⚙️ Configuration")
    
    # Check backend status
    if PYTHON_BACKEND_AVAILABLE:
        st.success("✅ Python Backend: Ready")
    else:
        st.error("❌ Python Backend: Error")
    
    # Backend status - Using Python Multi-Agent System
    if PYTHON_BACKEND_AVAILABLE:
        st.success("✅ Python Multi-Agent System: Ready")
    else:
        st.error("❌ Python Backend: Error")
    
    # Check Jac API status
    if JAC_CLIENT_AVAILABLE and jac_client:
        if jac_client.health_check():
            st.success("✅ Jac API Server: Online")
            backend_mode = "jac"
        else:
            st.warning("⚠️ Jac API Server: Offline (using Python)")
            backend_mode = "python"
    else:
        st.info("ℹ️ Jac API: Not configured (using Python)")
        backend_mode = "python"
    
    st.markdown("### 📋 Status")
    if os.path.exists("./outputs"):
        output_dirs = [d for d in os.listdir("./outputs") if os.path.isdir(os.path.join("./outputs", d))]
        st.success(f"✅ {len(output_dirs)} repositories documented")
    else:
        st.warning("No documentation generated yet")

# Main content
tab1, tab2, tab3 = st.tabs(["📝 Generate Docs", "📚 View Documentation", "ℹ️ About"])

with tab1:
    st.header("Generate Documentation")
    
    # Input form
    with st.form("doc_form"):
        github_url = st.text_input(
            "GitHub Repository URL",
            placeholder="https://github.com/username/repository.git",
            help="Enter a public GitHub repository URL"
        )
        
        col1, col2 = st.columns([1, 4])
        with col1:
            submit = st.form_submit_button("🚀 Generate", use_container_width=True)
        with col2:
            st.markdown("")
    
    if submit and github_url:
        if not github_url.startswith("https://github.com"):
            st.error("❌ Please enter a valid GitHub URL")
        else:
            # Try Jac API first, fallback to Python
            if JAC_CLIENT_AVAILABLE and jac_client and jac_client.health_check():
                # Use Jac API
                st.info("🎯 Using Jac API Server...")
                with st.spinner("🔄 Generating documentation via Jac API... This may take a few minutes."):
                    try:
                        result = jac_client.generate_documentation(github_url)
                        
                        if result.get("status") == "success":
                            st.success("✅ Documentation generated successfully via Jac!")
                            st.info(f"📄 Repository: {result.get('repository_name')}")
                            st.info(f"📄 Path: {result.get('documentation_path')}")
                            
                            # Show stats
                            col1, col2 = st.columns(2)
                            with col1:
                                st.metric("Files Analyzed", result.get('files_analyzed', 0))
                            with col2:
                                st.metric("Relationships", result.get('relationships_found', 0))
                            
                            # Download documentation
                            repo_name = result.get('repository_name')
                            if repo_name:
                                doc_result = jac_client.download_documentation(repo_name)
                                if doc_result.get("status") == "success":
                                    doc_content = doc_result.get("documentation", "")
                                    
                                    with st.expander("📖 Preview Documentation", expanded=True):
                                        st.markdown(doc_content)
                                    
                                    st.download_button(
                                        label="📥 Download Documentation",
                                        data=doc_content,
                                        file_name=f"{repo_name}_docs.md",
                                        mime="text/markdown"
                                    )
                        else:
                            st.error(f"❌ Error: {result.get('message', 'Unknown error')}")
                            with st.expander("Error Details"):
                                st.json(result)
                            
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
                        import traceback
                        with st.expander("Error Details"):
                            st.code(traceback.format_exc())
            
            elif PYTHON_BACKEND_AVAILABLE:
                # Use Python Multi-Agent Backend
                st.info("🤖 Running Multi-Agent Documentation System...")
                with st.spinner("🔄 Agents working (Supervisor → RepoMapper → CodeAnalyzer → DocGenie)... This may take a few minutes."):
                    try:
                        supervisor = CodeGeniusSupervisor(
                            github_url=github_url,
                            output_dir="./outputs"
                        )
                        
                        success = supervisor.run()
                        
                        if success:
                            st.success("✅ Documentation generated successfully by Multi-Agent System!")
                            
                            # Get repo name from URL
                            repo_name = github_url.split("/")[-1].replace(".git", "")
                            output_path = os.path.join("./outputs", repo_name)
                            doc_file = os.path.join(output_path, "docs.md")
                            
                            if os.path.exists(doc_file):
                                st.info(f"📄 Repository: {repo_name}")
                                st.info(f"📄 Path: {doc_file}")
                                
                                # Read and display documentation
                                with open(doc_file, 'r', encoding='utf-8') as f:
                                    doc_content = f.read()
                                
                                # Show stats
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.metric("Files Analyzed", supervisor.total_files)
                                with col2:
                                    st.metric("Relationships", supervisor.total_relationships)
                                with col3:
                                    st.metric("Doc Size", f"{len(doc_content):,} bytes")
                                
                                with st.expander("📖 Preview Documentation", expanded=True):
                                    st.markdown(doc_content)
                                
                                # Download button
                                st.download_button(
                                    label="📥 Download Documentation",
                                    data=doc_content,
                                    file_name=f"{repo_name}_docs.md",
                                    mime="text/markdown"
                                )
                            else:
                                st.warning("Documentation file not found")
                        else:
                            st.error("❌ Documentation generation failed")
                            
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
                        import traceback
                        st.code(traceback.format_exc())
            
            else:
                st.error("❌ No backend available! Please check your installation.")

with tab2:
    st.header("View Generated Documentation")
    
    if os.path.exists("./outputs"):
        output_dirs = [d for d in os.listdir("./outputs") if os.path.isdir(os.path.join("./outputs", d))]
        
        if output_dirs:
            selected_repo = st.selectbox("Select Repository", output_dirs)
            
            if selected_repo:
                doc_path = os.path.join("./outputs", selected_repo, "docs.md")
                
                if os.path.exists(doc_path):
                    with open(doc_path, 'r', encoding='utf-8') as f:
                        doc_content = f.read()
                    
                    # Display documentation
                    st.markdown(doc_content)
                    
                    # Download button
                    st.download_button(
                        label="📥 Download Documentation",
                        data=doc_content,
                        file_name=f"{selected_repo}_docs.md",
                        mime="text/markdown"
                    )
                else:
                    st.warning("Documentation file not found")
        else:
            st.info("No documentation generated yet. Go to the 'Generate Docs' tab to create some!")
    else:
        st.info("No documentation generated yet. Go to the 'Generate Docs' tab to create some!")

with tab3:
    st.header("About Codebase Genius")
    
    st.markdown("""
    ### 🎯 What is Codebase Genius?
    
    Codebase Genius is an AI-powered, multi-agent system that automatically generates 
    high-quality documentation for any software repository.
    
    ### 🤖 Multi-Agent Architecture
    
    The system uses four specialized agents working in harmony:
    
    1. **Code Genius (Supervisor)** - Orchestrates the entire workflow and coordinates other agents
    2. **Repo Mapper** - Clones repositories and maps their complete structure
    3. **Code Analyzer** - Deep-dives into code to extract functions, classes, and relationships
    4. **DocGenie** - Synthesizes all data into comprehensive, readable documentation
    
    Each agent is specialized for its task, making the system modular, efficient, and intelligent!
    
    ### 📋 Features
    
    - ✅ Automatic repository cloning from GitHub
    - ✅ Intelligent file tree generation  
    - ✅ README and documentation summarization
    - ✅ Comprehensive code structure analysis
    - ✅ Function, class, and method detection
    - ✅ Inter-file relationship mapping
    - ✅ Mermaid diagram generation
    - ✅ Professional markdown documentation output
    
    ### 🛠️ Technology Stack
    
    - **Multi-Agent Framework**: Python with specialized agent classes
    - **AI Models**: Google Gemini (Gemini-1.5-Flash)
    - **Frontend**: Streamlit
    - **Version Control**: GitPython
    - **Language Support**: Python, JavaScript, Java, and more
    
    ### 📝 How to Use
    
    1. Enter a public GitHub repository URL
    2. Click "🚀 Generate" and wait for the agents to work
    3. Watch as each agent completes its specialized task
    4. View the beautifully generated documentation
    5. Download the markdown file for your use
    
    ### � Agent Workflow
    
    ```
    📥 User Input (GitHub URL)
         ↓
    🧠 Supervisor Agent (Orchestrates)
         ↓
    🗺️ RepoMapper Agent (Clones & Maps)
         ↓
    🔍 CodeAnalyzer Agent (Deep Analysis)
         ↓
    ✨ DocGenie Agent (Generate Docs)
         ↓
    📄 Final Documentation Output
    ```
    
    ### �👨‍💻 Development
    
    Built with ❤️ using a modular multi-agent architecture that makes the system:
    - **Scalable**: Easy to add new agents
    - **Maintainable**: Each agent is independent  
    - **Intelligent**: AI-powered analysis at every step
    - **Efficient**: Parallel processing where possible
    """)
    
    st.markdown("---")
    st.markdown("*Made with ❤️ by Codebase Genius Team*")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center'>
        <p>🎯 Codebase Genius - Transform Code into Documentation</p>
    </div>
    """,
    unsafe_allow_html=True
)
