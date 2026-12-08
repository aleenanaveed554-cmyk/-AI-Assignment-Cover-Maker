
import streamlit as st
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
import os

st.set_page_config(
    page_title="AI Assignment Cover Maker",
    page_icon="📘",
    layout="wide"
)

# ---------------- DESIGN SETTINGS ----------------

W, H = 1240, 1754

NAVY = "#123875"
BLUE = "#2865A8"
LIGHT_BLUE = "#EAF2FC"
WHITE = "#FFFFFF"
DARK = "#172B4D"
GREY = "#64748B"

def get_font(size, bold=False):
    fonts = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "C:/Windows/Fonts/arialbd.ttf"
        if bold else
        "C:/Windows/Fonts/arial.ttf"
    ]

    for path in fonts:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()

def draw_center(draw, text, y, font, fill, image_width=W):
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    x = (image_width - text_width) // 2
    draw.text((x, y), text, font=font, fill=fill)

def resize_image(uploaded, size):
    if uploaded is None:
        return None

    img = Image.open(uploaded).convert("RGBA")
    img.thumbnail(size)
    return img

# ---------------- COVER GENERATOR ----------------

def create_cover(data, logo, photo):

    img = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(img)

    # Outer border
    draw.rectangle(
        (35, 35, W - 35, H - 35),
        outline=NAVY,
        width=7
    )

    draw.rectangle(
        (53, 53, W - 53, H - 53),
        outline=BLUE,
        width=2
    )

    # Corner decorations
    draw.polygon(
        [(35, 35), (250, 35), (35, 250)],
        fill=NAVY
    )

    draw.polygon(
        [(W-35, H-35), (W-250, H-35), (W-35, H-250)],
        fill=NAVY
    )

    # Logo
    if logo:
        logo_img = resize_image(logo, (170, 170))
        img.paste(logo_img, (W//2-85, 90), logo_img)

    # Institution name
    draw_center(
        draw,
        data["institution"].upper(),
        300,
        get_font(42, True),
        NAVY
    )

    draw_center(
        draw,
        data["department"],
        365,
        get_font(27),
        GREY
    )

    # Divider
    draw.line((160, 425, W-160, 425), fill=BLUE, width=5)

    # Assignment heading
    draw_center(
        draw,
        "ASSIGNMENT",
        475,
        get_font(66, True),
        NAVY
    )

    # Assignment title card
    draw.rounded_rectangle(
        (105, 590, W-105, 790),
        radius=25,
        fill=LIGHT_BLUE,
        outline=BLUE,
        width=5
    )

    draw_center(
        draw,
        "ASSIGNMENT TITLE",
        625,
        get_font(25, True),
        BLUE
    )

    title = data["title"]
    title_font = get_font(37, True)

    # Wrap long title
    words = title.split()
    lines = []
    current = ""

    for word in words:
        test = (current + " " + word).strip()
        if draw.textbbox((0, 0), test, font=title_font)[2] < 950:
            current = test
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    start_y = 685 - (len(lines) - 1) * 23

    for line in lines:
        draw_center(draw, line, start_y, title_font, DARK)
        start_y += 55

    # Student information card
    top = 870
    bottom = 1330

    draw.rounded_rectangle(
        (115, top, W-115, bottom),
        radius=25,
        fill=WHITE,
        outline=BLUE,
        width=5
    )

    draw.rounded_rectangle(
        (115, top, W-115, top+65),
        radius=20,
        fill=NAVY
    )

    draw.text(
        (155, top+14),
        "STUDENT DETAILS",
        font=get_font(29, True),
        fill=WHITE
    )

    details = [
        ("Student Name", data["student"]),
        ("Roll Number", data["roll"]),
        ("Course / Subject", data["subject"]),
        ("Department", data["department"]),
        ("Semester", data["semester"]),
        ("Session", data["session"])
    ]

    y = top + 105

    for label, value in details:
        draw.text(
            (160, y),
            label,
            font=get_font(26, True),
            fill=NAVY
        )

        draw.text(
            (530, y),
            ":",
            font=get_font(27, True),
            fill=NAVY
        )

        draw.text(
            (570, y),
            value if value else "Not provided",
            font=get_font(26),
            fill=DARK
        )

        y += 55

    # Submitted to card
    s_top = 1370
    s_bottom = 1570

    draw.rounded_rectangle(
        (115, s_top, W-115, s_bottom),
        radius=25,
        fill=WHITE,
        outline=BLUE,
        width=5
    )

    draw.rounded_rectangle(
        (115, s_top, W-115, s_top+65),
        radius=20,
        fill=NAVY
    )

    draw.text(
        (155, s_top+14),
        "SUBMITTED TO",
        font=get_font(29, True),
        fill=WHITE
    )

    draw.text(
        (160, s_top+100),
        "Teacher Name:",
        font=get_font(26, True),
        fill=NAVY
    )

    draw.text(
        (440, s_top+100),
        data["teacher"],
        font=get_font(26),
        fill=DARK
    )

    # Optional student photo
    if photo:
        photo_img = resize_image(photo, (135, 135))
        img.paste(photo_img, (W-285, 160), photo_img)

    # Footer
    draw_center(
        draw,
        "ACADEMIC ASSIGNMENT",
        1620,
        get_font(20, True),
        GREY
    )

    return img


# ---------------- USER INTERFACE ----------------

st.markdown("""
<style>
.stApp {
    background-color: #091525;
}
h1, h2, h3, p, label {
    color: white;
}
.stTextInput input {
    font-size: 17px;
    padding: 12px;
}
.stButton button, .stDownloadButton button {
    background-color: #123875;
    color: white;
    border-radius: 10px;
    border: 1px solid #527CB8;
    font-weight: bold;
    padding: 12px;
}
.stButton button:hover, .stDownloadButton button:hover {
    background-color: #2865A8;
    color: white;
}
</style>
""", unsafe_allow_html=True)

st.title("📘 AI Assignment Cover Maker")

st.markdown(
    "### Create a professional academic assignment cover"
)

st.divider()

left, right = st.columns([1, 1.5], gap="large")

with left:

    st.subheader("🏫 Branding")

    institution = st.text_input(
        "University / School Name",
        "YOUR INSTITUTION NAME"
    )

    department = st.text_input(
        "Department",
        "Department of Computer Science"
    )

    logo = st.file_uploader(
        "Upload University / School Logo",
        type=["png", "jpg", "jpeg"]
    )

    photo = st.file_uploader(
        "Student Photo (Optional)",
        type=["png", "jpg", "jpeg"]
    )

    st.divider()

    st.subheader("📝 Assignment Information")

    title = st.text_input(
        "Assignment Title",
        "Artificial Intelligence"
    )

    subject = st.text_input(
        "Course / Subject",
        "Computer Science"
    )

    st.divider()

    st.subheader("👨‍🎓 Student Details")

    student = st.text_input(
        "Student Name",
        "Student Name"
    )

    roll = st.text_input(
        "Roll Number",
        "001"
    )

    semester = st.text_input(
        "Semester",
        "1st Semester"
    )

    session = st.text_input(
        "Session",
        "2026-2027"
    )

    st.divider()

    st.subheader("👨‍🏫 Submission Details")

    teacher = st.text_input(
        "Teacher Name",
        "Teacher Name"
    )

    generate = st.button(
        "✨ GENERATE ASSIGNMENT COVER",
        use_container_width=True
    )

with right:

    st.subheader("🎨 Live Assignment Cover")

    if "cover_image" not in st.session_state:
        st.session_state.cover_image = None

    if generate:

        data = {
            "institution": institution,
            "department": department,
            "title": title,
            "subject": subject,
            "student": student,
            "roll": roll,
            "semester": semester,
            "session": session,
            "teacher": teacher
        }

        with st.spinner("Creating your professional cover..."):

            st.session_state.cover_image = create_cover(
                data,
                logo,
                photo
            )

        st.success("Your assignment cover is ready!")

    if st.session_state.cover_image:

        cover = st.session_state.cover_image

        st.image(
            cover,
            caption="Professional A4 Assignment Cover",
            use_container_width=True
        )

        # PNG download
        png_buffer = BytesIO()
        cover.save(png_buffer, format="PNG")

        st.download_button(
            "⬇️ DOWNLOAD PNG",
            data=png_buffer.getvalue(),
            file_name="Professional_Assignment_Cover.png",
            mime="image/png",
            use_container_width=True
        )

        # PDF download
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.utils import ImageReader

        pdf_buffer = BytesIO()

        pdf = canvas.Canvas(
            pdf_buffer,
            pagesize=A4
        )

        page_width, page_height = A4

        pdf.drawImage(
            ImageReader(cover),
            0,
            0,
            width=page_width,
            height=page_height
        )

        pdf.save()

        st.download_button(
            "📄 DOWNLOAD PDF",
            data=pdf_buffer.getvalue(),
            file_name="Professional_Assignment_Cover.pdf",
            mime="application/pdf",
            use_container_width=True
        )

        st.info(
            "PDF is ready for printing and university submission."
        )

    else:
        st.info(
            "Fill in your assignment details and click Generate to see your cover."
        )

st.divider()

st.markdown(
    "<center>AI Assignment Cover Maker | Professional Academic Design</center>",
    unsafe_allow_html=True
)
