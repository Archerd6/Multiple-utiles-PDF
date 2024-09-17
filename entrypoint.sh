#!/bin/bash
# nano /etc/ImageMagick-6/policy.xml
echo $(pwd)
cd venv
cd bin
source "activate"
cd ..
cd ..
echo "Starting the application..."
exec flask run --host=0.0.0.0
# while true; do sleep 3600; done