
# Import the libraries we need
import streamlit as st  # Creates the website interface
# import fitz             # Reads text from PDF files (PyMuPDF)
from PIL import Image   # Opens and displays image files

# Basic website settings
st.set_page_config(
    page_title="Newsify",  # Name shown in the browser tab
    page_icon="N",         # Icon shown in the browser tab
    layout="wide"          # Uses the full width of the screen
)

# CSS is used to customize the website's appearance
st.markdown("""
<style>
/* Background color of the main website */
.stApp {
    background: linear-gradient(135deg, #101b35, #243d78, #eaf3ff);
}

/* Background color of the sidebar */
section[data-testid="stSidebar"] {
    background: #101d38;
}

/* Space above the main content */
.block-container {
    padding-top: 2rem;
}

/* Design for glass-style cards */
.glass {
    background: rgba(255,255,255,0.13);
    border: 1px solid #ffffff40;
    border-radius: 20px;
    padding: 24px;
    margin-bottom: 18px;
}

/* Text colors */
h1, h2, h3, p, label {
    color: white;
}

/* Design of buttons */
.stButton button {
    background: linear-gradient(90deg, #38bdf8, #6955ff);
    color: white;
    border: none;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)
# unsafe_allow_html=True allows Streamlit to display our HTML and CSS.


# SIDEBAR: Navigation menu on the left
with st.sidebar:
    st.title("🔷 Newsify")
    st.caption("Verify Before You Trust")

    # The selected option decides which page the user sees
    page = st.radio(
        "NAVIGATION",
        ["Home", "Verify Image", "Verify Text", "Verify PDF"]
    )

    st.divider()
    st.caption("Trusted Information for a Safer Tomorrow")


# HEADER: Welcome section at the top
st.markdown("""
<div class="glass">
    <h1>Welcome to <span style="color:#65aaff">Newsify</span></h1>
    <p>Verify images, text and PDF documents to identify
    potentially fake or misleading information.</p>
    <p>AI Powered | Fast Analysis | Easy to Use</p>
</div>
""", unsafe_allow_html=True)


# HOME PAGE: Show the available features
if page == "Home":

    # Divide the screen into three columns
    col1, col2, col3 = st.columns(3)

    # Display one feature in each column
    with col1:
        st.markdown(
            '<div class="glass"><h3>Verify Image</h3>'
            '<p>Inspect image files</p></div>',
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            '<div class="glass"><h3>Verify Text</h3>'
            '<p>Analyze written claims</p></div>',
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            '<div class="glass"><h3>Verify PDF</h3>'
            '<p>Extract document text</p></div>',
            unsafe_allow_html=True
        )

    # Upload box on the Home page
    st.subheader("Upload Your Content")
    st.write("Choose an image, text file or PDF.")

    file = st.file_uploader(
        "Choose a file",
        type=["png", "jpg", "jpeg", "webp", "txt", "pdf"]
    )

# OTHER PAGES: Show a separate upload box for each feature
else:
    st.markdown(
        f'<div class="glass"><h1>{page}</h1>'
        '<p>Upload your content for analysis.</p></div>',
        unsafe_allow_html=True
    )

    # Allowed file extensions for each page
    file_types = {
        "Verify Image": ["png", "jpg", "jpeg", "webp"],
        "Verify Text": ["txt"],
        "Verify PDF": ["pdf"]
    }

    # Show only the file types allowed on the selected page
    file = st.file_uploader(
        "Choose a file",
        type=file_types[page]
    )


# FILE PROCESSING: Run this section only if a file is uploaded
if file:

    # FEATURE 1: Display an uploaded image
    if file.type.startswith("image/"):
        image = Image.open(file)  # Open the image
        st.image(image, use_container_width=True)  # Display it
        st.info("Image preview ready. Authenticity has not been verified.")

    # FEATURE 2: Read an uploaded text file
    elif file.type == "text/plain":

        # Convert file bytes into readable text
        text = file.getvalue().decode("utf-8", errors="replace")

        # Display the text inside a box
        st.text_area("File Content", text, height=200)

        # Run this section only when the button is clicked
        if st.button("Analyze Text"):
            st.write("Word count:", len(text.split()))
            st.warning(
                "Word count is not fact-checking. "
                "Check claims against reliable sources."
            )

    # FEATURE 3: Extract text from a PDF file
    elif file.type == "application/pdf":

        # Extract text only when the user clicks the button
        if st.button("Extract PDF Text"):

            # Open the PDF from the uploaded file's data
            with fitz.open(
                stream=file.getvalue(),
                filetype="pdf"
            ) as pdf:

                # Read each page and combine its text
                text = "\n".join(
                    page.get_text() for page in pdf
                )

            # Display the extracted text
            st.text_area("Extracted Text", text, height=300)

            # Check whether any text was extracted
            if not text.strip():
                st.warning(
                    "No selectable text found. "
                    "Scanned PDFs may require OCR."
                )
            else:
                st.info(
                    "Text extracted successfully. "
                    "Its factual accuracy has not been verified."
                )
