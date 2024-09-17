# Dockerfile

# Usa una imagen base de Python 3.10 slim     FROM python:3.10-slim
FROM jbarlow83/ocrmypdf

# Actualizar los paquetes existentes e instalar dependencias
RUN apt-get update && apt-get install -y \
    bash readline-common libncurses5 libncurses5-dev \
    nano \
    curl \
    ghostscript \
    python3-pip \
    imagemagick \
    python3-venv \
    --no-install-recommends && \
    apt-get clean && \
    rm -rf /var/lib/apt/lists/*

RUN echo '"\e[A": history-search-backward' >> /root/.inputrc && \
    echo '"\e[B": history-search-forward' >> /root/.inputrc

# Establece el directorio de trabajo dentro del contenedor
WORKDIR /app

# Agrega el archivo de requisitos y luego instala las dependencias de Python
COPY requirements.txt requirements.txt
# Crear un entorno virtual e instalar las dependencias de Python
RUN python3 -m venv venv && \
    . venv/bin/activate && \
    pip install --no-cache-dir -r requirements.txt

# Copiar el código fuente y otros archivos necesarios
COPY app.py entrypoint.sh  /app/
COPY templates /app/templates/
COPY static /app/static/

RUN sed -i 's/\r$//' entrypoint.sh
RUN sed -i 's/<policy domain="coder" rights="none" pattern="PDF" \/>/<policy domain="coder" rights="read|write" pattern="PDF" \/>/' /etc/ImageMagick-6/policy.xml

# Establece el script de entrada como el punto de entrada del contenedor
ENTRYPOINT ["bash", "entrypoint.sh"]
# ENTRYPOINT ["hug", "-f", "server.py"]
