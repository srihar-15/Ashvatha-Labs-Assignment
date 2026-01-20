import streamlit as st
import google.generativeai as genai
from PIL import Image
import io
import json

st.set_page_config(page_title="Local AI Math Digitizer", layout="wide")

if 'extracted_data' not in st.session_state:
    st.session_state.extracted_data = [] 
if 'current_index' not in st.session_state:
    st.session_state.current_index = 0
if 'page_id' not in st.session_state:
    st.session_state.page_id = "unknown"

# --- Configuration ---
# Configure Gemini API
API_KEY = "AIzaSyCw63fZ-4yhpoEu7IXlVK5E602MFmA5hic"
genai.configure(api_key=API_KEY)
model_name = "gemini-2.0-flash-exp" # Using Flash for speed/efficiency, verified capable

# --- Main Interface ---
st.markdown("# 🐮 Local AI Math Digitizer")
st.caption(f"Connected to: {model_name} (Gemini API)")

# Sidebar for aggregate viewing
with st.sidebar:
    st.header("Session Data")
    st.metric("Total Questions", len(st.session_state.extracted_data))
    
    if st.checkbox("View All JSON", value=False):
        st.subheader("Master JSON")
        full_json = {
            "page_id": st.session_state.get('page_id', 'multi_page_session'),
            "questions": st.session_state.extracted_data
        }
        st.json(full_json)
        
        # Download button for convenience
        st.download_button(
            label="Download Master JSON",
            data=json.dumps(full_json, indent=2),
            file_name="extracted_questions.json",
            mime="application/json",
            width="stretch"
        )

col_left, col_right = st.columns([1, 1], gap="medium")

# Left Column
with col_left:
    st.header("1. Input Question")
    
    uploaded_file = st.file_uploader("Drop Screenshot Here", type=["jpg", "jpeg", "png"])
    
    if uploaded_file is not None:
        image = Image.open(uploaded_file)
        st.image(image, caption="Preview", width="stretch")
        
        # Extraction Actions
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Auto-Extract (Image)", type="primary", width="stretch"):
                with st.spinner("Extracting with Gemini..."):
                    try:
                        # Logic to call Gemini
                        model = genai.GenerativeModel(model_name)
                        
                        prompt = """
                        Extract math exam questions from the provided image and return ONLY valid JSON.
                        
                        CRITICAL Rules for Segmentation & Noise Removal:
                        1. **Noise Removal**: Strictly ignore headers, footers, page numbers, and sidebar warnings like "Do not write in this area".
                        2. **Fine-Grained Segmentation**: 
                           - Split ALL sub-questions (e.g., 1a, 1b, i, ii) into separate, individual JSON objects.
                           - If a question has parts (a, b) and sub-parts (i, ii), combine them (e.g., 1a.i, 1b.ii).
                        3. **Context Inheritance**: If a sub-question depends on a parent instruction (e.g., "Let f(x) = ..."), prepend that parent instruction to the `text_content` of every related sub-question so they are self-contained.
                        4. **Text vs. LaTeX**: 
                           - `text_content`: Full, readable question text. Wrap math in `$` for inline or `$$` for block LaTeX.
                           - `latex_snippet`: Extract ONLY the primary mathematical equation/expression defining the problem.
                        5. **Fields**:
                           - `marks`: Extract numerical values (e.g., 2). Set to `null` if not found.
                           - `answer`: Set to `null` unless a solution is explicitly visible.
                        
                        Use this exact JSON schema:
                        {
                          "page_id": "string",
                          "questions": [
                            {
                              "question_number": "string",
                              "marks": number | null,
                              "text_content": "string",
                              "latex_snippet": "string | null",
                              "answer": "string | null"
                            }
                          ]
                        }
                        
                        Return ONLY the JSON object. No markdown fencing.
                        """
                        
                        response = model.generate_content([prompt, image], generation_config={"response_mime_type": "application/json"})
                        
                        content = response.text
                        data = json.loads(content)
                        
                        if isinstance(data, dict) and "questions" in data:
                            new_questions = data["questions"]
                            page_id = data.get("page_id", "unknown_page")
                            for q in new_questions:
                                q['page_id'] = page_id
                            st.session_state.extracted_data.extend(new_questions)
                        
                        st.session_state.current_index = len(st.session_state.extracted_data) - 1
                        st.success(f"Added {len(new_questions) if 'new_questions' in locals() else 1} questions. Total: {len(st.session_state.extracted_data)}")
                        
                    except Exception as e:
                        st.error(f"Extraction failed: {str(e)}")
        
        with c2:
            if st.button("Clear All Data", type="secondary", width="stretch"):
                st.session_state.extracted_data = []
                st.session_state.current_index = 0
                st.toast("Session cleared!")
                st.rerun()

# Right Column
with col_right:
    st.header("2. Verify & Save")
    
    if st.session_state.extracted_data:
        num_items = len(st.session_state.extracted_data)
        if num_items > 1:
            c1, c2, c3 = st.columns([1, 2, 1])
            with c1:
                if st.button("Previous") and st.session_state.current_index > 0:
                    st.session_state.current_index -= 1
            with c3:
                if st.button("Next") and st.session_state.current_index < num_items - 1:
                    st.session_state.current_index += 1
            st.caption(f"Editing Item {st.session_state.current_index + 1} of {num_items}")

        # Get current item reference
        idx = st.session_state.current_index
        current_item = st.session_state.extracted_data[idx]
        
        # Edit Form
        with st.form(key=f"edit_form_{idx}"):
            q_num = st.text_input("Question Number", value=current_item.get('question_number', ''))
            t_content = st.text_area("Question Text", value=current_item.get('text_content', ''), height=150)
            l_snippet = st.text_area("LaTeX Snippet", value=current_item.get('latex_snippet', ''), height=100)
            
            c_marks, c_answer = st.columns([1, 2])
            with c_marks:
                m_val = st.number_input("Marks", min_value=0, value=int(current_item.get('marks') or 0))
            with c_answer:
                a_val = st.text_area("Answer (Optional)", value=current_item.get('answer') or '', height=100)
            
            if st.form_submit_button("Save to Session", type="primary"):
                # Directly update the session state list
                st.session_state.extracted_data[idx].update({
                    'question_number': q_num,
                    'text_content': t_content,
                    'latex_snippet': l_snippet,
                    'marks': m_val if m_val > 0 else None,
                    'answer': a_val if a_val else None
                })
                st.toast("Updated Master JSON!")
                st.rerun()

        

    else:
        st.info("Upload an image and click 'Auto-Extract' to see results here.")
        # Placeholder visual
        st.text_area("Question Text (LaTeX)", disabled=True)
        st.number_input("Marks", disabled=True)
        st.text_input("Tags", disabled=True)
        st.button("Save to Database", disabled=True)
