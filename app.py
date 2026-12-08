
import streamlit as st
from PIL import Image, ImageDraw, ImageFont
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
import os

# ================= PAGE CONFIG =================

st.set_page_config(
    page_title="AI Assignment Cover Maker",
    page_icon="📘",
    layout="wide"
)

# ================= COLORS =================

NAVY = "#123875"
BLUE = "#2865A8"
LIGHT = "#EAF2FC"
WHITE = "#FFFFFF"
DARK = "#172B4D"
GREY = "#53657D"

# High resolution A4 canvas
W = 2480
H = 3508

# ================= FONT SYSTEM =================

def get_font(size, bold=False):

    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",

        "C:/Windows/Fonts/arialbd.ttf"
        if bold else
        "C:/Windows/Fonts/arial.ttf"
    ]

    for path in paths:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)

    return ImageFont.load_default()


def text_width(draw, text, font):
    box = draw.textbbox((0, 0), text, font=font)
    return box[2] - box[0]


def center_text(draw, text, y, font, fill):

    width = text_width(draw, text, font)
    x = (W - width) // 2

    draw.text(
        (x, y),
        text,
        font=font,
        fill=fill
    )


def fit_font(draw, text, max_width, size, bold=True):

    while size > 35:
        font = get_font(size, bold)

        if text_width(draw, text, font) <= max_width:
            return font

        size -= 3

    return get_font(size, bold)


def wrap_text(draw, text, font, max_width):

    words = str(text).split()
    lines = []
    current = ""

    for word in words:

        test = (current + " " + word).strip()

        if text_width(draw, test, font) <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines or [""]


def add_uploaded_image(image_file, max_size):

    if image_file is None:
        return None

    image = Image.open(image_file).convert("RGBA")
    image.thumbnail(max_size, Image.Resampling.LANCZOS)

    return image


# ================= COVER GENERATOR =================

def create_cover(data, logo, photo):

    img = Image.new("RGB", (W, H), WHITE)
    draw = ImageDraw.Draw(img)

    # Outer border
    draw.rectangle(
        (65, 65, W-65, H-65),
        outline=NAVY,
        width=15
    )

    draw.rectangle(
        (95, 95, W-95, H-95),
        outline=BLUE,
        width=5
    )

    # Decorative corners
    draw.polygon(
        [(65, 65), (430, 65), (65, 430)],
        fill=NAVY
    )

    draw.polygon(
        [(W-65, H-65), (W-430, H-65), (W-65, H-430)],
        fill=NAVY
    )

    # Logo
    if logo:

        logo_img = add_uploaded_image(
            logo,
            (250, 250)
        )

        if logo_img:
            img.paste(
                logo_img,
                (W//2-125, 160),
                logo_img
            )

    # Student photo
    if photo:

        photo_img = add_uploaded_image(
            photo,
            (220, 220)
        )

        if photo_img:
            img.paste(
                photo_img,
                (W-420, 160),
                photo_img
            )

    # University name
    institution = data["institution"].upper()

    font = fit_font(
        draw,
        institution,
        1850,
        100
    )

    center_text(
        draw,
        institution,
        480,
        font,
        NAVY
    )

    # Department
    department = data["department"]

    font = fit_font(
        draw,
        department,
        1800,
        65,
        False
    )

    center_text(
        draw,
        department,
        620,
        font,
        GREY
    )

    # Divider
    draw.line(
        (280, 760, W-280, 760),
        fill=BLUE,
        width=10
    )

    # Assignment heading
    center_text(
        draw,
        "ASSIGNMENT",
        860,
        get_font(135, True),
        NAVY
    )

    # Assignment title card
    draw.rounded_rectangle(
        (180, 1120, W-180, 1570),
        radius=55,
        fill=LIGHT,
        outline=BLUE,
        width=10
    )

    center_text(
        draw,
        "ASSIGNMENT TITLE",
        1180,
        get_font(48, True),
        BLUE
    )

    title = data["title"]

    title_font = get_font(82, True)

    title_lines = wrap_text(
        draw,
        title,
        title_font,
        1950
    )

    while len(title_lines) > 3 and title_font.size > 55:

        title_font = get_font(
            title_font.size - 5,
            True
        )

        title_lines = wrap_text(
            draw,
            title,
            title_font,
            1950
        )

    line_height = title_font.size + 25
    total_height = len(title_lines) * line_height

    y = 1340 - total_height // 2

    for line in title_lines:

        center_text(
            draw,
            line,
            y,
            title_font,
            DARK
        )

        y += line_height

    # ================= STUDENT DETAILS =================

    top = 1700
    bottom = 2700

    draw.rounded_rectangle(
        (180, top, W-180, bottom),
        radius=50,
        fill=WHITE,
        outline=BLUE,
        width=10
    )

    draw.rounded_rectangle(
        (180, top, W-180, top+125),
        radius=45,
        fill=NAVY
    )

    draw.text(
        (270, top+25),
        "STUDENT DETAILS",
        font=get_font(62, True),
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

    y = top + 195

    for label, value in details:

        draw.text(
            (280, y),
            label,
            font=get_font(59, True),
            fill=NAVY
        )

        draw.text(
            (1080, y),
            ":",
            font=get_font(62, True),
            fill=NAVY
        )

        value = value if value else "Not provided"

        value_font = fit_font(
            draw,
            value,
            1000,
            59,
            False
        )

        value_lines = wrap_text(
            draw,
            value,
            value_font,
            1000
        )

        for index, line in enumerate(value_lines[:2]):

            draw.text(
                (1160, y + index*75),
                line,
                font=value_font,
                fill=DARK
            )

        y += 145

    # ================= SUBMITTED TO =================

    s_top = 2820
    s_bottom = 3260

    draw.rounded_rectangle(
        (180, s_top, W-180, s_bottom),
        radius=50,
        fill=WHITE,
        outline=BLUE,
        width=10
    )

    draw.rounded_rectangle(
        (180, s_top, W-180, s_top+125),
        radius=45,
        fill=NAVY
    )

    draw.text(
        (270, s_top+25),
        "SUBMITTED TO",
        font=get_font(62, True),
        fill=WHITE
    )

    draw.text(
        (280, s_top+205),
        "Teacher Name",
        font=get_font(59, True),
        fill=NAVY
    )

    draw.text(
        (1080, s_top+205),
        ":",
        font=get_font(62, True),
        fill=NAVY
    )

    teacher_font = fit_font(
        draw,
        data["teacher"],
        1000,
        59,
        False
    )

    draw.text(
        (1160, s_top+205),
        data["teacher"],
        font=teacher_font,
        fill=DARK
    )

    # Footer
    center_text(
        draw,
        "ACADEMIC ASSIGNMENT",
        3330,
        get_font(42, True),
        GREY
    )

    return img


# ================= STREAMLIT DESIGN =================

st.markdown("""
<style>

.stApp {
    background: #091525;
}

h1, h2, h3, p, label {
    color: white !important;
}

h1 {
    font-size: 38px !important;
    font-weight: 800 !important;
}

.stTextInput input {
    font-size: 18px !important;
    padding: 12px !important;
}

.stButton button,
.stDownloadButton button {
    background: #123875;
    color: white;
    border: 1px solid #527CB8;
    border-radius: 12px;
    font-size: 17px;
    font-weight: bold;
    min-height: 52px;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background: #2865A8;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# ================= APPLICATION =================

st.title("📘 AI Assignment Cover Maker")

st.markdown(
    "Create a premium, professional academic assignment cover."
)

st.divider()

left, right = st.columns(
    [0.9, 1.3],
    gap="large"
)

# ================= INPUTS =================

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
        "University / School Logo",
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
        "✨ GENERATE PROFESSIONAL COVER",
        use_container_width=True
    )


# ================= PREVIEW & DOWNLOAD =================

with right:

    st.subheader("🎨 Assignment Cover Preview")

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

        with st.spinner("Generating your high-resolution cover..."):

            try:

                st.session_state.cover_image = create_cover(
                    data,
                    logo,
                    photo
                )

                st.success(
                    "Professional assignment cover generated successfully!"
                )

            except Exception as error:

                st.error(f"Generation error: {error}")

    if st.session_state.cover_image:

        cover = st.session_state.cover_image

        st.image(
            cover,
            caption="High Resolution A4 Assignment Cover",
            use_container_width=True
        )

        # PNG
        png_buffer = BytesIO()

        cover.save(
            png_buffer,
            format="PNG",
            dpi=(300, 300)
        )

        st.download_button(
            "⬇️ DOWNLOAD HIGH QUALITY PNG",
            data=png_buffer.getvalue(),
            file_name="Professional_Assignment_Cover.png",
            mime="image/png",
            use_container_width=True
        )

        # PDF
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
            height=page_height,
            preserveAspectRatio=False
        )

        pdf.save()

        st.download_button(
            "📄 DOWNLOAD PRINT READY PDF",
            data=pdf_buffer.getvalue(),
            file_name="Professional_Assignment_Cover.pdf",
            mime="application/pdf",
            use_container_width=True
        )

        st.info(
            "Your high-resolution A4 cover is ready for printing."
        )

    else:

        st.info(
            "Enter your information and click Generate Professional Cover."
        )

st.divider()

st.markdown(
    "<center>AI Assignment Cover Maker | Premium Academic Design</center>",
    unsafe_allow_html=True
)
