import streamlit as st
import requests
import json
import os
from typing import List, Dict

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8001")

st.set_page_config(
    page_title="Autonomous QA Agent",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    /* Global Styles */
    .stApp {
        background-color: #f8fafc;
    }
    .main-header {
        font-size: 3.5rem;
        font-weight: 800;
        background: linear-gradient(135deg, #6366f1 0%, #a855f7 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #64748b;
        text-align: center;
        margin-bottom: 3rem;
    }
    
    /* Card Styles */
    .phase-card {
        background: white;
        padding: 2rem;
        border-radius: 16px;
        border: 1px solid #e2e8f0;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        transition: all 0.3s ease;
        height: 100%;
    }
    .phase-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        border-color: #8b5cf6;
    }
    
    /* Button Styles */
    .stButton button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s;
    }
    .stButton button:hover {
        transform: scale(1.02);
    }
    
    /* Success/Info Messages */
    .stSuccess, .stInfo, .stWarning, .stError {
        border-radius: 12px;
        border: none;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    
    /* Custom Classes */
    .step-indicator {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        background: #e0e7ff;
        color: #4338ca;
        border-radius: 9999px;
        font-size: 0.875rem;
        font-weight: 600;
        margin-bottom: 0.5rem;
    }
    
    /* Sidebar Styles */
    [data-testid="stSidebar"] {
        background-color: #f1f5f9;
        border-right: 1px solid #e2e8f0;
    }
</style>
""", unsafe_allow_html=True)

def call_api(endpoint: str, method: str = "GET", data: dict = None, files: list = None):
    """Make API call to FastAPI backend"""
    try:
        url = f"{API_BASE_URL}{endpoint}"
        
        # Check backend health first
        try:
            health = requests.get(f"{API_BASE_URL}/health", timeout=5)
            if health.status_code != 200:
                st.error(f"Backend health check failed. Status: {health.status_code}")
                return None
        except requests.exceptions.ConnectionError:
            st.error(f"❌ Cannot connect to backend at {API_BASE_URL}. Please start the backend first.")
            st.info("💡 Run: `cd backend && python main.py`")
            return None
        
        if method == "GET":
            response = requests.get(url, timeout=30)
        elif method == "POST":
            if files:
                response = requests.post(url, files=files, timeout=60)
            else:
                response = requests.post(url, json=data, timeout=60)
        
        response.raise_for_status()
        return response.json()
    except requests.exceptions.Timeout:
        st.error("Request timed out. Please try again.")
        return None
    except requests.exceptions.ConnectionError:
        st.error(f"❌ Could not connect to API at {API_BASE_URL}. Make sure the backend is running.")
        st.info("💡 Start backend: `cd backend && python main.py`")
        return None
    except requests.exceptions.HTTPError as e:
        error_msg = f"API Error: HTTP {e.response.status_code}"
        try:
            error_detail = e.response.json()
            detail = error_detail.get('detail', error_detail)
            
            # Handle ChromaDB errors specifically
            if isinstance(detail, dict):
                if 'ChromaDB' in detail.get('error', ''):
                    st.error(f"❌ **{detail.get('error')}**")
                    st.warning(f"**Message:** {detail.get('message', 'ChromaDB error')}")
                    if detail.get('mode') == 'embedded':
                        st.info(f"💡 **Solution:** {detail.get('instructions', 'Check disk space and file permissions')}")
                    else:
                        st.info(f"💡 **Solution:** {detail.get('instructions', 'Check ChromaDB configuration')}")
                    return None
                else:
                    error_msg += f" - {detail.get('message', detail)}"
            else:
                # Check if error message contains ChromaDB
                if "ChromaDB" in str(detail) or "chromadb" in str(detail).lower():
                    st.error("❌ **ChromaDB Connection Error**")
                    st.warning(f"**Error:** {detail}")
                    st.info("💡 **Solution:** Start ChromaDB with:")
                    st.code("docker run -p 8000:8000 chromadb/chroma", language="bash")
                    return None
                error_msg += f" - {detail}"
        except:
            error_text = e.response.text[:200]
            if "ChromaDB" in error_text or "chromadb" in error_text.lower():
                st.error("❌ **ChromaDB Connection Error**")
                st.warning(f"**Error:** {error_text}")
                st.info("💡 **Solution:** Start ChromaDB with:")
                st.code("docker run -p 8000:8000 chromadb/chroma", language="bash")
                return None
            error_msg += f" - {error_text}"
        st.error(error_msg)
        return None
    except requests.exceptions.RequestException as e:
        st.error(f"API Error: {str(e)}")
        return None

def main():
    # Initialize session state for page navigation
    if "page" not in st.session_state:
        st.session_state.page = "Home"

    # Sidebar navigation
    with st.sidebar:
        st.markdown("### 🧭 Navigation")
        
        # Use session state to control the radio button
        page = st.radio(
            "Go to:",
            ["Home", "Phase 1: Knowledge Base", "Phase 2: Test Cases", "Phase 3: Selenium Scripts"],
            key="nav_radio",
            index=["Home", "Phase 1: Knowledge Base", "Phase 2: Test Cases", "Phase 3: Selenium Scripts"].index(st.session_state.page),
            format_func=lambda x: {
                "Home": "🏠 Home",
                "Phase 1: Knowledge Base": "📚 Phase 1: Knowledge Base",
                "Phase 2: Test Cases": "📝 Phase 2: Test Cases",
                "Phase 3: Selenium Scripts": "⚡ Phase 3: Selenium Scripts"
            }.get(x, x)
        )
        
    
    # Update session state if sidebar is used
    if page != st.session_state.page:
        st.session_state.page = page
        st.rerun()

    # Main content area
    if st.session_state.page == "Home":
        show_home_page()
    elif st.session_state.page == "Phase 1: Knowledge Base":
        show_upload_page()
    elif st.session_state.page == "Phase 2: Test Cases":
        show_testcases_page()
    elif st.session_state.page == "Phase 3: Selenium Scripts":
        show_selenium_page()

def show_home_page():
    st.markdown('<h1 class="main-header">🤖 Autonomous QA Agent</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">AI-powered QA test case and Selenium script generator using FastAPI, Streamlit, and RAG pipeline.</p>', unsafe_allow_html=True)
    
    st.markdown("### Start Your Journey")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="phase-card">
            <span class="step-indicator">Step 1</span>
            <h3>📚 Knowledge Base</h3>
            <p>Upload support documents and build a knowledge base using vector embeddings.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Start Phase 1", use_container_width=True, key="btn_p1"):
            st.session_state.page = "Phase 1: Knowledge Base"
            st.rerun()
    
    with col2:
        st.markdown("""
        <div class="phase-card">
            <span class="step-indicator">Step 2</span>
            <h3>📝 Test Cases</h3>
            <p>Generate RAG-grounded test cases using AI agents based on your documents.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Start Phase 2", use_container_width=True, key="btn_p2"):
            st.session_state.page = "Phase 2: Test Cases"
            st.rerun()
    
    with col3:
        st.markdown("""
        <div class="phase-card">
            <span class="step-indicator">Step 3</span>
            <h3>⚡ Selenium Scripts</h3>
            <p>Generate Python Selenium scripts using actual HTML selectors.</p>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Start Phase 3", use_container_width=True, key="btn_p3"):
            st.session_state.page = "Phase 3: Selenium Scripts"
            st.rerun()

def show_upload_page():
    st.header("Phase 1: Knowledge Base Builder")
    st.markdown("Upload your documentation to train the AI agent.")
    
    # Check ChromaDB health
    try:
        chromadb_health = requests.get(f"{API_BASE_URL}/api/chromadb-health", timeout=5)
        if chromadb_health.status_code == 200:
            health_data = chromadb_health.json()
            if health_data.get("status") == "healthy":
                pass  # ChromaDB is ready
            else:
                st.warning("⚠️ **ChromaDB Status:** " + health_data.get("message", "Not accessible"))
    except:
        pass
    
    # File upload
    uploaded_files = st.file_uploader(
        "Upload Support Documents",
        type=["md", "txt", "json", "pdf", "html", "htm"],
        accept_multiple_files=True
    )
    
    if uploaded_files:
        st.success(f"📁 {len(uploaded_files)} file(s) selected")
        
        with st.expander("View Selected Files"):
            for file in uploaded_files:
                st.write(f"- {file.name} ({file.size:,} bytes)")
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("📤 Upload Files", use_container_width=True, type="primary", key="btn_upload_files"):
                # Check if backend is running
                try:
                    health_check = requests.get(f"{API_BASE_URL}/health", timeout=5)
                    if health_check.status_code != 200:
                        st.error(f"Backend is not healthy. Status: {health_check.status_code}")
                        return
                except requests.exceptions.ConnectionError:
                    st.error(f"❌ Cannot connect to backend at {API_BASE_URL}. Please make sure the backend is running.")
                    return
                except Exception as e:
                    st.error(f"Backend connection error: {str(e)}")
                    return
                
                with st.spinner("Uploading files..."):
                    files_data = []
                    for f in uploaded_files:
                        f.seek(0)
                        file_content = f.read()
                        content_type = f.type or "application/octet-stream"
                        files_data.append(("files", (f.name, file_content, content_type)))
                    
                    try:
                        url = f"{API_BASE_URL}/api/upload"
                        response = requests.post(url, files=files_data, timeout=120)
                        response.raise_for_status()
                        result = response.json()
                        
                        if result and result.get("success"):
                            st.session_state.uploaded_files = result["files"]
                            st.success(f"✅ Successfully uploaded {len(result['files'])} file(s)")
                        else:
                            st.error(f"Upload failed: {result}")
                    except Exception as e:
                        st.error(f"Upload failed: {str(e)}")
        
        # Build KB section
        if "uploaded_files" in st.session_state and st.session_state.uploaded_files:
            st.markdown("---")
            st.subheader("Build Knowledge Base")
            
            if st.button("🔨 Build Knowledge Base", use_container_width=True, type="primary", key="btn_build_kb"):
                with st.spinner("Building knowledge base... This may take a few moments."):
                    file_paths = [f["path"] for f in st.session_state.uploaded_files]
                    result = call_api("/api/build-kb", "POST", data={"file_paths": file_paths})
                    
                    if result and result.get("success"):
                        summary = result["summary"]
                        st.success(f"""
                        ✅ **Knowledge Base Built Successfully!**
                        
                        - **Files Processed**: {summary['totalFiles']}
                        - **Successful**: {summary['successfulFiles']}
                        - **Total Chunks**: {summary['totalChunks']}
                        """)
                        st.session_state.kb_built = True
                    else:
                        st.error("Failed to build knowledge base.")

    # Continuation Button
    if st.session_state.get("kb_built"):
        st.markdown("---")
        st.success("### 🎉 Phase 1 Complete!")
        st.info("Your knowledge base is ready. You can now generate test cases.")
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("➡️ Continue to Phase 2: Generate Test Cases", type="primary", use_container_width=True, key="continue_p1_to_p2"):
                st.session_state.page = "Phase 2: Test Cases"
                st.rerun()

def show_testcases_page():
    st.header("Phase 2: Test Case Generation")
    st.markdown("Generate comprehensive test cases based on your knowledge base.")
    
    if "kb_built" not in st.session_state:
        st.warning("⚠️ Please build the knowledge base first in Phase 1.")
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("⬅️ Go to Phase 1: Build Knowledge Base", type="primary", use_container_width=True, key="btn_back_to_p1"):
                st.session_state.page = "Phase 1: Knowledge Base"
                st.rerun()
        return
    
    # Initialize query in session state if not present
    if "query_input" not in st.session_state:
        st.session_state.query_input = "Generate positive & negative test cases for the discount code"

    # Query input
    query = st.text_area(
        "Enter your query for test case generation",
        value=st.session_state.query_input,
        height=100,
        key="query_area",
        help="Describe what you want to test. Be specific about features and scenarios."
    )
    
    # Update session state when text area changes
    st.session_state.query_input = query
    
    # Example queries
    st.markdown("**Example Queries:**")
    example_cols = st.columns(4)
    examples = [
        "Generate positive & negative test cases for the discount code",
        "Create test cases for form validation",
        "Generate test cases for shipping options",
        "Test cases for payment processing"
    ]
    
    for idx, col in enumerate(example_cols):
        with col:
            if st.button(examples[idx][:30] + "...", use_container_width=True, key=f"ex_{idx}"):
                st.session_state.query_input = examples[idx]
                st.rerun()
    
    col1, col2 = st.columns([3, 1])
    with col1:
        if st.button("🚀 Generate Test Cases", use_container_width=True, type="primary", key="btn_generate_testcases"):
            with st.spinner("Generating test cases using AI..."):
                result = call_api("/api/generate-testcases", "POST", data={"query": st.session_state.query_input})
                
                if result and result.get("success"):
                    st.session_state.test_cases = result["testCases"]
                    st.success(f"✅ Generated {result['count']} test cases!")
                    
                    # Show continue button
                    st.markdown("---")
                    col1, col2, col3 = st.columns([1, 2, 1])
                    with col2:
                        if st.button("➡️ Continue to Phase 3: Generate Selenium Scripts", use_container_width=True, type="primary", key="continue_p2_to_p3_after_gen"):
                            st.session_state.page = "Phase 3: Selenium Scripts"
                            st.rerun()
                else:
                    st.error("Failed to generate test cases")
    
    # Display test cases
    if "test_cases" in st.session_state and st.session_state.test_cases:
        st.markdown("---")
        st.subheader(f"📋 Generated Test Cases ({len(st.session_state.test_cases)})")
        
        for idx, tc in enumerate(st.session_state.test_cases):
            with st.expander(f"**{tc['Test_ID']}** - {tc['Feature']}", expanded=idx < 2):
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("**Scenario:**")
                    st.info(tc['Test_Scenario'])
                with col2:
                    st.markdown("**Expected Result:**")
                    st.success(tc['Expected_Result'])
                st.caption(f"📄 Grounded in: {tc['Grounded_In']}")
        
        # Continuation Button
        st.markdown("---")
        st.success("### 🎉 Phase 2 Complete!")
        st.info(f"You've generated {len(st.session_state.test_cases)} test cases. Ready to create Selenium scripts!")
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("➡️ Continue to Phase 3: Generate Selenium Scripts", type="primary", use_container_width=True, key="continue_p2_to_p3_bottom"):
                st.session_state.page = "Phase 3: Selenium Scripts"
                st.rerun()

def show_selenium_page():
    st.header("Phase 3: Selenium Script Generation")
    st.markdown("Turn your test cases into executable Selenium scripts.")
    
    if "test_cases" not in st.session_state or not st.session_state.test_cases:
        st.warning("⚠️ Please generate test cases first in Phase 2.")
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("⬅️ Go to Phase 2: Generate Test Cases", type="primary", use_container_width=True, key="btn_back_to_p2"):
                st.session_state.page = "Phase 2: Test Cases"
                st.rerun()
        return
    
    # Test case selection
    test_cases = st.session_state.test_cases
    test_case_options = {f"{tc['Test_ID']}: {tc['Feature']}": idx for idx, tc in enumerate(test_cases)}
    
    selected_option = st.selectbox(
        "Select a test case to generate Selenium script for",
        options=list(test_case_options.keys())
    )
    
    selected_idx = test_case_options[selected_option]
    selected_test_case = test_cases[selected_idx]
    
    # Display selected test case details
    with st.expander("View Test Case Details"):
        st.json(selected_test_case)
    
    if st.button("⚡ Generate Selenium Script", use_container_width=True, type="primary", key="btn_generate_selenium"):
        with st.spinner("Generating Selenium script... This may take 30-90 seconds."):
            try:
                url = f"{API_BASE_URL}/api/generate-selenium"
                response = requests.post(url, json={"test_case": selected_test_case}, timeout=120)
                response.raise_for_status()
                result = response.json()
                
                if result and result.get("success"):
                    st.session_state.generated_script = result["script"]
                    st.session_state.script_path = result["scriptPath"]
                    st.success("✅ Script generated successfully!")
                else:
                    st.error("Failed to generate script")
            except requests.exceptions.Timeout:
                st.error("⏱️ Request timed out. The script generation is taking longer than expected.")
                st.info("💡 **Possible solutions:**\n- Try again (API may be busy)\n- Check your internet connection\n- Verify your Google Gemini API key has sufficient quota")
            except requests.exceptions.HTTPError as e:
                try:
                    error_detail = e.response.json()
                    detail = error_detail.get('detail', error_detail)
                    if isinstance(detail, dict):
                        st.error(f"❌ **{detail.get('error', 'Error')}**")
                        st.warning(f"**Message:** {detail.get('message', str(detail))}")
                        if detail.get('suggestions'):
                            st.info("💡 **Suggestions:**")
                            for suggestion in detail.get('suggestions', []):
                                st.write(f"- {suggestion}")
                    else:
                        st.error(f"Error: {detail}")
                except:
                    st.error(f"Error generating script: {e.response.text[:200]}")
            except Exception as e:
                st.error(f"Error generating script: {str(e)}")
    
    # Display generated script
    if "generated_script" in st.session_state:
        st.markdown("---")
        st.subheader("📜 Generated Selenium Script")
        
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("📋 Copy Script", use_container_width=True, key="btn_copy_script"):
                st.code(st.session_state.generated_script, language="python")
                st.success("Script copied to clipboard!")
        
        with col2:
            if st.button("💾 Download Script", use_container_width=True, key="btn_download_script"):
                st.download_button(
                    label="Download Python File",
                    data=st.session_state.generated_script,
                    file_name=f"test_{selected_test_case['Test_ID']}.py",
                    mime="text/python"
                )
        
        st.code(st.session_state.generated_script, language="python")
        
        st.success(f"💾 File saved locally at: `{st.session_state.script_path}`")
        
        # Action buttons
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 1, 1])
        with col1:
            if st.button("🔄 Generate Another Script", use_container_width=True, key="btn_generate_another"):
                if "generated_script" in st.session_state:
                    del st.session_state.generated_script
                st.rerun()
        with col2:
            if st.button("⬅️ Back to Test Cases", use_container_width=True, key="btn_back_to_testcases"):
                st.session_state.page = "Phase 2: Test Cases"
                st.rerun()
        with col3:
            if st.button("🏠 Back to Home", use_container_width=True, key="btn_back_to_home"):
                st.session_state.page = "Home"
                st.rerun()
        
        # Completion message
        st.markdown("---")
        st.success("### 🎉 Pipeline Complete!")
        st.info("You've successfully generated a Selenium test script. You can generate more scripts or start a new pipeline.")

if __name__ == "__main__":
    main()

