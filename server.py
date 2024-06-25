#!/usr/bin/env python
import hug
import os
from hug_middleware_cors import CORSMiddleware
from tempfile import NamedTemporaryFile
from wand.image import Image
import zipfile
import tempfile

class CORSMiddleware:
    def process_response(self, req, resp, resource, req_succeeded):
        resp.set_header('Access-Control-Allow-Origin', '*')
        resp.set_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        resp.set_header('Access-Control-Allow-Headers', 'Authorization, Content-Type')

api = hug.API(__name__)
api.http.add_middleware(CORSMiddleware())

@hug.get('/', output=hug.output_format.file)
def index():
    return open("index.htm", 'rb')  # Asegúrate de devolver los datos como bytes

@hug.get('/static/{fn}', output=hug.output_format.file)
def static(fn):
    file_path = os.path.join('static', fn)
    return open(file_path, 'rb')  # Asegúrate de devolver los datos como bytes

@hug.post('/ocr', output=hug.output_format.file)
def ocr(body, response, language: "The language(s) to use for OCR"="eng"):
    if not len(body) == 1:
        raise Exception("Need exactly one file!")

    fn, content = list(body.items()).pop()

    with NamedTemporaryFile(suffix='.pdf', mode="wb", delete=False) as f_in:
        f_in.write(content)
        f_in.flush()
        f_in_name = f_in.name

    # Crear carpeta temporal para almacenar las imágenes PNG
    with tempfile.TemporaryDirectory() as temp_dir:
        image_files = []

        with Image(filename=f_in_name, resolution=300) as pdf:
            # Iterar sobre cada página del PDF
            for i, page in enumerate(pdf.sequence):
                with Image(page) as img:
                    img.format = 'png'
                    img.alpha_channel = 'remove'  # Eliminar canal alfa si está presente

                    # Generar nombre de archivo para la imagen PNG
                    image_filename = os.path.join(temp_dir, f"page_{i + 1}.png")

                    # Guardar la imagen PNG en la carpeta temporal
                    img.save(filename=image_filename)
                    image_files.append(image_filename)

        # Crear archivo ZIP con las imágenes PNG
        zip_filename = os.path.join(tempfile.gettempdir(), 'pdf_images.zip')
        with zipfile.ZipFile(zip_filename, 'w') as zipf:
            for image_file in image_files:
                zipf.write(image_file, os.path.basename(image_file))

    # Establecer el tipo de contenido en la respuesta
    response.content_type = 'image/png'

    # Establecer el nombre del archivo en la respuesta
    response.set_header('Content-Disposition', 'attachment; filename="Imagen.png"')

    return zip_filename
