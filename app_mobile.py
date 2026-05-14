import streamlit as st
import pandas as pd
from streamlit_gps_location import gps_location_button
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
import io
from datetime import date
from PIL import Image
 
# Page configuration
st.set_page_config(
    page_title="Field Report App",
    layout="centered"
)
 
st.title("Field Report App")
 
# --- 1. User Information ---
st.subheader("1. Researcher Information")
researcher_name = st.text_input("Researcher name")
discovery_title = st.text_input("Title of the discovery")
description = st.text_area("Description / notes")
 
# --- 2. GPS Location ---
st.subheader("2. GPS Location")
location_data = gps_location_button(buttonText="Get my location")
 
lat, lon = None, None
if location_data is not None:
    lat = location_data.get("latitude")
    lon = location_data.get("longitude")
    if lat is not None and lon is not None:
        st.write(f"Coordinates: Lat {lat:.5f}, Lon {lon:.5f}")
        map_data = pd.DataFrame({"lat": [lat], "lon": [lon]})
        st.map(map_data)
else:
    st.info("Press 'Get my location' to capture your GPS coordinates.")
 
# --- 3. Visual Evidence ---
st.subheader("3. Visual Evidence")
photo = st.camera_input("Take a photo")
 
# --- 4. Generate PDF Report ---
st.subheader("4. Generate Report")
 
if st.button("Generate PDF Report", use_container_width=True):
    # Validate required fields
    if not researcher_name:
        st.error("Please enter the researcher name.")
    elif not discovery_title:
        st.error("Please enter the title of the discovery.")
    elif lat is None or lon is None:
        st.error("Please capture your GPS location first.")
    else:
        # Build PDF in memory
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
 
        # Green header
        c.setFillColor(colors.HexColor("#2d6a2d"))
        c.rect(50, height - 80, width - 100, 50, fill=True, stroke=False)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 18)
        c.drawCentredString(width / 2, height - 55, "FIELD REPORT")
 
        # Info line
        c.setFillColor(colors.black)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(50, height - 110, f"Researcher: {researcher_name}")
        c.drawRightString(width - 50, height - 110, f"Date: {date.today().strftime('%d/%m/%Y')}")
 
        c.setFont("Helvetica", 10)
        c.drawString(50, height - 128, f"Coordinates: Lat {lat:.5f}, Lon {lon:.5f}")
 
        # Divider
        c.setStrokeColor(colors.grey)
        c.line(50, height - 140, width - 50, height - 140)
 
        # Discovery details
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, height - 165, f"Finding: {discovery_title}")
 
        c.setFont("Helvetica", 10)
        c.drawString(50, height - 185, "Observations:")
        text_obj = c.beginText(50, height - 200)
        text_obj.setFont("Helvetica", 10)
        for line in description.split("\n"):
            text_obj.textLine(line)
        c.drawText(text_obj)
 
        # Photo
        if photo is not None:
            try:
                img = Image.open(photo)
                img_buffer = io.BytesIO()
                img.save(img_buffer, format="JPEG")
                img_buffer.seek(0)
                from reportlab.lib.utils import ImageReader
                img_reader = ImageReader(img_buffer)
                c.drawImage(img_reader, 50, height - 450, width=200, height=200, preserveAspectRatio=True)
            except Exception as e:
                c.drawString(50, height - 260, f"[Photo could not be added: {e}]")
 
        c.save()
        buffer.seek(0)
 
        st.success("Report generated successfully!")
        st.download_button(
            label="Download PDF Report",
            data=buffer,
            file_name=f"field_report_{researcher_name.replace(' ', '_')}.pdf",
            mime="application/pdf",
            use_container_width=True
        )
 