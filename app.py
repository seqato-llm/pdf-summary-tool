# app.py

import gradio as gr
import tempfile
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from utils import extract_text_from_pdf, summarize_text

def create_pdf_from_summary(summary_text):
    """Create a PDF from the summary text and return the file path"""
    if not summary_text or not summary_text.strip():
        return None
    
    # Create a temporary file
    temp_file = tempfile.NamedTemporaryFile(mode='wb', suffix='.pdf', delete=False)
    temp_path = temp_file.name
    temp_file.close()
    
    # Create PDF
    p = canvas.Canvas(temp_path, pagesize=letter)
    width, height = letter
    
    # Title
    p.setFont("Helvetica-Bold", 16)
    p.drawString(50, height - 50, "PDF Summary")
    
    # Add summary text
    p.setFont("Helvetica", 12)
    y = height - 100
    
    # Word wrap the summary text
    words = summary_text.split(' ')
    current_line = ''
    for word in words:
        if len(current_line + word) < 90:  # Adjust based on PDF width
            current_line += word + ' '
        else:
            if current_line:
                p.drawString(50, y, current_line)
                y -= 20
            current_line = word + ' '
        
        if y < 50:  # Start a new page
            p.showPage()
            p.setFont("Helvetica", 12)
            y = height - 50
    
    # Write the last line
    if current_line:
        p.drawString(50, y, current_line)
    
    p.save()
    
    return temp_path

def summarize_pdf(pdf_file):
    text = extract_text_from_pdf(pdf_file)
    if not text.strip():
        return "No extractable text found in the PDF."
    
    summary = summarize_text(text)
    return summary

def generate_pdf(summary_text):
    """Generate PDF file from summary text"""
    if not summary_text or not summary_text.strip():
        return None
    
    pdf_path = create_pdf_from_summary(summary_text)
    return pdf_path if pdf_path else None

# Create the Gradio interface with custom CSS
custom_css = """
.gradio-container {
    max-width: 1200px !important;
    margin: auto !important;
}
.header-text {
    text-align: center;
    margin-bottom: 2rem;
}
.upload-section {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    padding: 2rem;
    border-radius: 12px;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}
.summary-section {
    background: #f8f9fa;
    padding: 2rem;
    border-radius: 12px;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}
.info-box {
    background: #e3f2fd;
    padding: 1rem;
    border-radius: 8px;
    border-left: 4px solid #2196f3;
    margin-bottom: 1rem;
}
"""

with gr.Blocks(title="🧠 PDF Summarizer", css=custom_css, theme=gr.themes.Soft()) as interface:
    gr.Markdown(
        """
        <div class="header-text">
        
        # 🧠 PDF Summarizer
        ### Transform lengthy documents into concise summaries with AI
        
        </div>
        """,
        elem_classes="header-text"
    )
    
    gr.Markdown(
        """
        <div class="info-box">
        
        📄 **How it works:** Upload any PDF document and our AI will generate a comprehensive summary using state-of-the-art NLP models.
        
        </div>
        """
    )
    
    pdf_state = gr.State()
    
    def process_pdf(pdf_file):
        """Process PDF and return summary with PDF path"""
        if not pdf_file:
            return "⚠️ Please upload a PDF file first.", None
            
        text = extract_text_from_pdf(pdf_file)
        if not text.strip():
            return "❌ No extractable text found in the PDF. Please ensure the PDF contains readable text.", None
        
        summary = summarize_text(text)
        pdf_path = create_pdf_from_summary(summary)
        return summary, pdf_path if pdf_path else None
    
    with gr.Row():
        with gr.Column(scale=1):
            gr.Markdown("### 📤 Upload Document")
            pdf_input = gr.File(
                label="Choose PDF File",
                type="filepath",
                file_types=[".pdf"],
                file_count="single"
            )
            
            gr.Markdown(
                """
                <small style="color: #666;">
                
                **Supported format:** PDF files only  
                **Max size:** No strict limit (processing time varies)
                
                </small>
                """
            )
            
            submit_btn = gr.Button(
                "✨ Generate Summary",
                variant="primary",
                size="lg",
                scale=1
            )
            
            gr.Markdown(
                """
                ---
                <small style="color: #888;">
                
                💡 **Tip:** For best results, use PDFs with clear, readable text. Scanned images may not work well.
                
                </small>
                """
            )
                
        with gr.Column(scale=2):
            gr.Markdown("### 📝 Summary Output")
            summary_output = gr.Textbox(
                label="AI-Generated Summary",
                placeholder="Your summary will appear here after processing...",
                show_copy_button=True,
                lines=15,
                max_lines=20
            )
            
            download_file = gr.File(
                label="📥 Download Summary as PDF",
                visible=False,
                type="filepath"
            )
    
    gr.Markdown(
        """
        ---
        <div style="text-align: center; color: #888; font-size: 0.9rem;">
        
        Powered by Hugging Face Transformers (BART-Large-CNN) | Built with Gradio
        
        </div>
        """
    )
    
    submit_btn.click(
        fn=process_pdf,
        inputs=pdf_input,
        outputs=[summary_output, pdf_state]
    ).then(
        fn=lambda pdf_path: gr.update(value=pdf_path, visible=pdf_path is not None),
        inputs=[pdf_state],
        outputs=[download_file]
    )

if __name__ == "__main__":
    interface.launch()
