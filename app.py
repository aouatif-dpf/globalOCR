from flask import Flask, render_template, request, redirect, url_for
from pathlib import Path
from paddleocr import PPStructureV3
import camelot
import os
import shutil
import json
import subprocess
import glob

#  Import Docling
from docling.document_converter import DocumentConverter

app = Flask(__name__)
UPLOAD_FOLDER = Path("static/output")
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------------
# Page d'accueil
# --------------------------------------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files.get("file")
        method = request.form.get("method")
        output_format = request.form.get("format")

        if not file or not method or not output_format:
            return "Fichier, méthode ou format manquant", 400

        file_path = UPLOAD_FOLDER / file.filename
        file.save(file_path)

        if method == "ppstructure":
            return redirect(url_for("ppstructure_result", filename=file.filename, fmt=output_format))
        elif method == "camelot":
            return redirect(url_for("camelot_result", filename=file.filename, fmt=output_format))
        elif method == "mineru":
            return redirect(url_for("mineru_result", filename=file.filename, fmt=output_format))
        elif method == "docling":
            return redirect(url_for("docling_result", filename=file.filename, fmt=output_format))

    return render_template("index.html")


# --------------------------------------------------------
# 🔹 Route MinerU
# --------------------------------------------------------
@app.route("/mineru/<filename>/<fmt>")
def mineru_result(filename, fmt):
    file_path = UPLOAD_FOLDER / filename
    output_dir = "output_mineru"

    try:
        if not os.path.isfile(file_path):
            return f"Fichier introuvable : {file_path}", 404

        if os.path.exists(output_dir):
            shutil.rmtree(output_dir)

        cmd = ["mineru", "extract", "-p", str(file_path), "-o", output_dir]
        subprocess.run(cmd, check=True)

        subdirs = [d for d in glob.glob(os.path.join(output_dir, "*")) if os.path.isdir(d)]
        if not subdirs:
            return "Aucun sous-dossier trouvé dans la sortie MinerU", 500

        target_dir = subdirs[0]
        auto_dir = os.path.join(target_dir, "auto")
        if not os.path.exists(auto_dir):
            return f"Dossier 'auto' introuvable dans {target_dir}", 500

        json_matches = glob.glob(os.path.join(auto_dir, "*content_list.json"))
        md_matches = glob.glob(os.path.join(auto_dir, "*.md"))
        if not json_matches or not md_matches:
            return "Fichiers *_content_list.json ou *.md introuvables", 500

        json_path = json_matches[0]
        md_path = md_matches[0]

        if fmt in ["md", "markdown"]:
            with open(md_path, "r", encoding="utf-8") as f:
                md_text = f.read()

            md_file_path = UPLOAD_FOLDER / f"{Path(filename).stem}_mineru.md"
            with open(md_file_path, "w", encoding="utf-8") as f:
                f.write(md_text)
            md_file_rel = f"output/{md_file_path.name}"
            return render_template("result.html", md_file=md_file_rel)

        elif fmt in ["json", "dict"]:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            filtered = []
            for item in data:
                t = item.get("type")
                if t == "table":
                    content = item.get("table_body", "")
                elif t == "text":
                    content = item.get("text", "")
                else:
                    continue
                filtered.append({"type": t, "content": content})

            json_file_path = UPLOAD_FOLDER / f"{Path(filename).stem}_mineru.json"
            with open(json_file_path, "w", encoding="utf-8") as f:
                json.dump(filtered, f, indent=2, ensure_ascii=False)

            json_file_rel = f"output/{json_file_path.name}"
            return render_template("result.html", json_file=json_file_rel)

        else:
            return "Format non supporté", 400

    except subprocess.CalledProcessError as e:
        return f"Erreur d'extraction MinerU : {e}", 500
    except Exception as e:
        return f"Erreur : {e}", 500


# --------------------------------------------------------
# 🔹 Route Docling 
# --------------------------------------------------------
@app.route("/docling/<filename>/<fmt>")
def docling_result(filename, fmt):
    file_path = UPLOAD_FOLDER / filename

    try:
        if not os.path.isfile(file_path):
            return f"Fichier introuvable : {file_path}", 404

        converter = DocumentConverter()
        result = converter.convert(str(file_path))
        doc = result.document

        # --- Formats pris en charge --- MD ,json
        if fmt in ["markdown", "md"]:
            md_content = doc.export_to_markdown()
            md_file_path = UPLOAD_FOLDER / f"{Path(filename).stem}_docling.md"
            with open(md_file_path, "w", encoding="utf-8") as f:
                f.write(md_content)
            md_file_rel = f"output/{md_file_path.name}"
            return render_template("result.html", md_file=md_file_rel)

        elif fmt == "html":
            html_content = doc.export_to_html()
            html_file_path = UPLOAD_FOLDER / f"{Path(filename).stem}_docling.html"
            with open(html_file_path, "w", encoding="utf-8") as f:
                f.write(html_content)
            html_file_rel = f"output/{html_file_path.name}"
            return render_template("result.html", html_file=html_file_rel)

        elif fmt in ["text", "txt"]:
            text_content = doc.export_to_text()
            text_file_path = UPLOAD_FOLDER / f"{Path(filename).stem}_docling.txt"
            with open(text_file_path, "w", encoding="utf-8") as f:
                f.write(text_content)
            text_file_rel = f"output/{text_file_path.name}"
            return render_template("result.html", text_file=text_file_rel)

        elif fmt in ["json", "dict"]:
            dict_content = doc.export_to_dict()
            json_file_path = UPLOAD_FOLDER / f"{Path(filename).stem}_docling.json"
            with open(json_file_path, "w", encoding="utf-8") as f:
                json.dump(dict_content, f, indent=2, ensure_ascii=False)
            json_file_rel = f"output/{json_file_path.name}"
            return render_template("result.html", json_file=json_file_rel)

        else:
            return "Format non supporté", 400

    except Exception as e:
        return f"Erreur Docling : {e}", 500


# --------------------------------------------------------
# 🔹 Route PPStructure  
# --------------------------------------------------------
@app.route("/ppstructure/<filename>/<fmt>")
def ppstructure_result(filename, fmt):
    input_file = UPLOAD_FOLDER / filename
    output_path = UPLOAD_FOLDER

    pipeline = PPStructureV3()
    output = pipeline.predict(input=str(input_file))

    if fmt in ["md", "markdown"]:
        markdown_list = []
        markdown_images = []

        for res in output:
            md_info = res.markdown
            markdown_list.append(md_info)
            markdown_images.append(md_info.get("markdown_images", {}))

        markdown_texts = pipeline.concatenate_markdown_pages(markdown_list)
        mkd_file_path = output_path / f"{Path(filename).stem}.md"
        with open(mkd_file_path, "w", encoding="utf-8") as f:
            f.write(markdown_texts)

        for item in markdown_images:
            if item:
                for path, image in item.items():
                    file_path = output_path / path
                    file_path.parent.mkdir(parents=True, exist_ok=True)
                    image.save(file_path)

        md_file_rel = f"output/{mkd_file_path.name}"
        return render_template("result.html", md_file=md_file_rel)

    elif fmt == "json":
        all_results = []
        temp_json_paths = []
        for i, res in enumerate(output):
            temp_path = output_path / f"{Path(filename).stem}_page_{i+1}.json"
            res.save_to_json(save_path=str(temp_path))
            temp_json_paths.append(temp_path)

        for json_path in temp_json_paths:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                parsing_list = data.get("parsing_res_list", [])
                for item in parsing_list:
                    all_results.append({
                        "block_label": item.get("block_label", ""),
                        "block_content": item.get("block_content", "")
                    })

        json_file_path = output_path / f"{Path(filename).stem}_filtered.json"
        with open(json_file_path, "w", encoding="utf-8") as f:
            json.dump(all_results, f, indent=2, ensure_ascii=False)

        json_file_rel = f"output/{json_file_path.name}"
        return render_template("result.html", json_file=json_file_rel)

    else:
        return "Format non supporté", 400
# --------------------------------------------------------
# 🔹 Route Camelot (juste les docs numériques avec tables )
# --------------------------------------------------------

@app.route("/camelot/<filename>/<fmt>")
def camelot_result(filename, fmt):
    file_path = UPLOAD_FOLDER / filename
    tables = camelot.read_pdf(str(file_path), pages="all")

    if fmt in ["md", "markdown"]:
        all_md = "\n\n".join([t.df.to_markdown(index=False) for t in tables])
        md_file_path = UPLOAD_FOLDER / f"{Path(filename).stem}_tables.md"
        with open(md_file_path, "w", encoding="utf-8") as f:
            f.write(all_md)
        md_file_rel = f"output/{md_file_path.name}"
        return render_template("result.html", md_file=md_file_rel)

    elif fmt == "json":
        json_file_path = UPLOAD_FOLDER / f"{Path(filename).stem}_tables.json"
        all_json = [t.df.to_json(orient="records", force_ascii=False, indent=2) for t in tables]
        with open(json_file_path, "w", encoding="utf-8") as f:
            f.write("[\n" + ",\n".join(all_json) + "\n]")
        json_file_rel = f"output/{json_file_path.name}"
        return render_template("result.html", json_file=json_file_rel)

    else:
        return "Format non supporté", 400


# --------------------------------------------------------
# Lancement de l'app
# --------------------------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
