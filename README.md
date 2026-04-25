# Multiple utiles PDF

A simple web service that adds a simple REST API and lightweight web frontend. Simply drag a PDF file into the browser window and get a file download



## Running

### Using Docker
Expose on port 8000:

```bash
docker build -t ocrmypdfweb . 

docker run -p 8080:8000 ocrmypdfweb
```

## License
`Multiple utiles PDF`, al igual que el proyecto [`OCRmyPDF-web`](https://github.com/sseemayer/OCRmyPDF-web) y el proyecto principal [`OCRmyPDF`](https://github.com/ocrmypdf/OCRmyPDF), está licenciado bajo la Mozilla Public License 2.0 (MPL-2.0).