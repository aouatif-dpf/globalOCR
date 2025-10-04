

# globalOCR

## 📝 Description

`globalOCR` est une application web permettant d’extraire le contenu de documents PDF ou images (JPG, PNG, PDF, etc.) en différents formats (JSON ou Markdown).
L’utilisateur peut choisir la méthode d’extraction adaptée à son document.

---

## Méthodes d’extraction

**PPStructure :**

* Idéal pour les documents complexes (images, PDF, tableaux financiers, blocs de texte).
* Très précis mais peut demander un peu de temps selon la taille du document et les performances du PC.

**MinerU :**

* Basé sur PPStructure, offrant des résultats similaires pour les documents complexes.
* Recommandé pour les PDF ou images comportant beaucoup de tableaux et de blocs de texte.

**Camelot :**

* Rapide et efficace pour l’extraction de tableaux numériques depuis les PDF.
* Ne supporte pas les images ou documents complexes avec texte non tabulaire.

**Docling :**

* Simple et pratique pour des documents contenant des tableaux simples.
* Convient mieux aux documents peu complexes et peu volumineux.

---

## 💡 Recommandations

* Pour des documents complexes : **PPStructure** ou **MinerU**.
* Pour des documents simples avec tableaux : **Docling**.
* Pour des PDF contenant principalement des tableaux numériques : **Camelot**.

---

## 💻 Installation

1. **Cloner le projet**

```bash
git clone <URL_DU_PROJET>
cd globalOCR
```

2. **Créer un environnement virtuel (optionnel mais recommandé)**

```bash
python3 -m venv env
source env/bin/activate  # Linux / Mac
env\Scripts\activate     # Windows
```

3. **Installer les dépendances principales**

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

> ⚠️ Le fichier `requirements.txt` contient toutes les librairies nécessaires pour faire fonctionner le projet sur Linux.
> Si vous êtes sur Windows ou rencontrez des problèmes, consultez la documentation officielle : [PaddleOCR Installation](https://www.paddleocr.ai/main/en/version3.x/installation.html)

4. **Installer MinerU**

* Via pip :

```bash
pip install uv
uv pip install -U "mineru[core]"
```

* Depuis le code source :

```bash
git clone https://github.com/opendatalab/MinerU.git
cd MinerU
uv pip install -e .[core]
```

5. **Installer Camelot**

```bash
pip install "camelot-py[base]"
```

6. **Installer Docling**

```bash
pip install docling
```

---

## 📌 Notes importantes

* PaddleOCR et MinerU donnent de bons résultats sur documents complexes (images et PDF avec tableaux et blocs de texte), mais peuvent demander un peu de temps selon la taille du document et les performances du PC.
* Camelot est rapide pour les tableaux numériques, mais ne supporte pas les images ni les documents complexes.
* Docling est pratique pour des documents simples contenant des tableaux peu complexes.
* Après installation, vérifier PaddleOCR :

```bash
python -c "import paddle; print(paddle.__version__)"
```

* Pour MinerU, Camelot et Docling, tester l’import Python pour confirmer que l’installation a réussi.

---

## 🖥️ Interface Utilisateur

### Page d'accueil (index.html)
![Index Page](images/interface-index.png)

### Résultat après extraction (result.html)
![Result Page](images/result-page.png)

---

