from flask import Flask, render_template, request, send_file
import os
import subprocess
import tempfile
from tempfile import NamedTemporaryFile
from wand.image import Image
import pikepdf
import zipfile
import io

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/pdf_to_ocrpdf.html')
def ppdf_to_ocrpdf():
    return render_template('pdf_to_ocrpdf.html')

@app.route('/pdf_to_png.html')
def pdf_to_png():
    return render_template('pdf_to_png.html')

@app.route('/pdf_n_page_to_png.html')
def pdf_first_page_to_png():
    return render_template('pdf_n_page_to_png.html')

@app.route('/pngs_to_pdf.html')
def pngs_to_pdf():
    return render_template('pngs_to_pdf.html')

@app.route('/ocr', methods=['POST'])
def ocr():
    file = request.files.get('file')
    with NamedTemporaryFile(suffix='.pdf', mode='wb', delete=False) as f_in:
        file.save(f_in)
        f_in.flush()
        input_filename = f_in.name
    with NamedTemporaryFile(suffix='.pdf', delete=False) as f_out:
        output_filename = f_out.name
    try:
        proc = subprocess.Popen(['ocrmypdf', '--force-ocr', '-l', 'eng', input_filename, output_filename])
        code = proc.wait()
        response = send_file(output_filename, as_attachment=True, download_name='ocr_output.pdf')
        response.headers['X-OCR-Exit-Code'] = str(code)
        return response
    finally:
        os.remove(input_filename)
        if os.path.exists(output_filename):
            os.remove(output_filename)

@app.route('/ocr1', methods=['POST'])
def ocr1():
    file = request.files.get('file')
    if file and file.filename.endswith('.pdf'):
        temp_dir = tempfile.mkdtemp()
        image_files = []
        pdf_path = os.path.join(temp_dir, file.filename)
        file.save(pdf_path)  # Guarda el archivo PDF subido en el sistema de archivos temporal

        try:
            with Image(filename=pdf_path, resolution=300) as pdf:
                for i, page in enumerate(pdf.sequence):
                    with Image(page) as img:
                        img.format = 'png'
                        img.alpha_channel = 'remove'
                        image_filename = os.path.join(temp_dir, f"page_{i + 1}.png")
                        img.save(filename=image_filename)
                        image_files.append(image_filename)

            zip_filename = os.path.join(tempfile.gettempdir(), 'pdf_images.zip')
            with zipfile.ZipFile(zip_filename, 'w') as zipf:
                for image_file in image_files:
                    zipf.write(image_file, os.path.basename(image_file))

            return send_file(zip_filename, as_attachment=True, download_name='pdf_images.zip')
        finally:
            # Limpieza de archivos temporales
            os.remove(pdf_path)
            for image_file in image_files:
                os.remove(image_file)
    else:
        return "Invalid file format. Please upload a PDF file.", 400

@app.route('/ocr2', methods=['POST'])
def ocr2():
    file = request.files.get('file')
    page = request.form.get('page')  # Obtener el número de página del formulario

    if file and file.filename.endswith('.pdf'):
        try:
            page_number = int(page)
            with Image(file=file, resolution=300) as pdf:
                if page_number >= 1 and page_number <= len(pdf.sequence):
                    selected_page = pdf.sequence[page_number - 1]
                    selected_page = Image(image=selected_page)
                    selected_page.format = 'png'
                    selected_page.alpha_channel = 'remove'
                    png_image = io.BytesIO()
                    selected_page.save(file=png_image)
                    png_image.seek(0)
                    return send_file(png_image, mimetype='image/png', as_attachment=True, download_name=f'page_{page_number}.png')
                else:
                    return f"Page number {page_number} is out of range.", 400
        except ValueError:
            return "Invalid page number.", 400
    else:
        return "Invalid file format. Please upload a PDF file.", 400
    
@app.route('/convert_images_to_pdf', methods=['POST'])
def convert_images_to_pdf():
    files = request.files.getlist('files')
    if files:
        with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_pdf:
            try:
                with Image() as pdf:
                    for file in files:
                        with Image(file=file) as img:
                            img.alpha_channel = 'remove'
                            pdf.sequence.append(img)

                    pdf.save(filename=temp_pdf.name)
                return send_file(temp_pdf.name, as_attachment=True, download_name='converted_images.pdf')
            finally:
                os.remove(temp_pdf.name)
    else:
        return "Invalid file format. Please upload image files.", 400


if __name__ == '__main__':
    app.run(debug=True)
