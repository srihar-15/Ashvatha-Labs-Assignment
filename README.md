# Local AI Math Digitizer: Development Journey

The development of this system was divided into five critical tracks. Here is how I addressed the challenges within each:

### 1. Image Ingestion
**The Challenge:** How to handle diverse exam layouts, low-resolution screenshots, and varied image formats without losing data?
**How did I overcome it?** I implemented a streamlined ingestion pipeline using **Streamlit's file uploader** and **PIL (Pillow)**. This ensures that even high-resolution images are handled efficiently, providing a real-time preview to the user before processing begins.

### 2. Schema Constraint
**The Challenge:** How to ensure the LLM consistently returns machine-readable JSON without conversational noise or formatting errors?
**How did I overcome it?** I enforced strict **Schema Constraints** by leveraging Gemini’s native `response_mime_type: application/json` configuration. This was paired with a "Zero-Commentary" system prompt that forces the model to adhere to our exact JSON schema, eliminating the need for complex post-extraction regex cleaning.

### 3. AI Extraction
**The Challenge:** How to maintain context for sub-questions (like 1a, 1b) and accurately separate descriptive text from LaTeX math?
**How did I overcome it?** I developed a **Context Inheritance** prompt strategy. This forces the AI to "look back" at parent instructions and prepend them to sub-questions, ensuring every extracted node is standalone and contains its full mathematical context.

### 4. Validation
**The Challenge:** How to allow users to catch and fix AI hallucinations or misreads before final output?
**How did I overcome it?** I built a **"Human-in-the-loop" Validation** system. Every extraction is piped into a dynamic "Verify & Save" form that maps directly to the session state. This allows the user to manually edit any field (tags, marks, or LaTeX) and save it back to the canonical list instantly.

### 5. Canonical Output
**The Challenge:** How to gather multiple page extractions into a single, unified file instead of fragmented results?
**How did I overcome it?** I implemented a **Cumulative "Master JSON" Binder**. Instead of overwriting data, the system appends every new extraction to a persistent session state. This allows for the generation of a single, canonical JSON file representing an entire exam booklet, ready for download at any time.