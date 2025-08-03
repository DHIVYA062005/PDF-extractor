
import streamlit as st
import requests

st.title("PDF Extractor App")
uploaded_file = st.file_uploader("Upload a PDF file", type="pdf")

if uploaded_file:
    st.write("Choose what to extract:")

    if st.button("Extract Text"):
        with st.spinner("Extracting text..."):
            response = requests.post(
                "http://localhost:8000/extract/",
                files={"file": uploaded_file.getvalue()}
            )
            if response.status_code == 200:
                result = response.json()
                st.subheader("Extracted Text")
                st.text_area("Text", result.get("text", ""), height=300)
            else:
                st.error("Error: " + response.text)

    if st.button("Extract Table"):
        with st.spinner("Extracting tables..."):
            response = requests.post(
                "http://localhost:8000/extract/",
                files={"file": uploaded_file.getvalue()}
            )
            if response.status_code == 200:
                result = response.json()
                st.subheader("Extracted Tables")
                st.json(result.get("tables", []))
            else:
                st.error("Error: " + response.text)

    if st.button("Extract Image Text"):
        with st.spinner("Extracting text from images..."):
            response = requests.post(
                "http://localhost:8000/extract/",
                files={"file": uploaded_file.getvalue()}
            )
            if response.status_code == 200:
                result = response.json()
                st.subheader("Extracted Image Text")
                st.text_area("Image Text", result.get("images", ""), height=300)
            else:
                st.error("Error: " + response.text)
