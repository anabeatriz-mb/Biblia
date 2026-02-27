from flask import Flask, render_template, redirect, request, flash
import requests
import random
import urllib.parse
from datetime import date

app = Flask(__name__)
app.secret_key = "123"

TEMAS = {
    "amor": [
        "1 Coríntios 13:13", 
        "João 15:12", 
        "1 João 4:8", 
        "Romanos 5:8", 
        "1 João 4:16", 
        "Colossenses 3:14"
    ],
    "fé": [
        "Hebreus 11:1",
        "Romanos 10:17",
        "Mateus 21:22",
        "Marcos 11:24"
    ],
    "esperança": [
        "Romanos 8:24",
        "Jeremias 29:11",
        "Salmos 42:11",
        "Isaías 40:31"
    ],
    "força": [
        "Isaías 41:10",
        "Filipenses 4:13",
        "Salmos 46:1",
        "Josué 1:9"
    ],
    "familia": [
        "Josué 24:15",
        "Provérbios 22:6",
        "Salmos 127:1",
        "Efésios 6:1"
    ],

    "salvacao": [
        "João 3:16",
        "Romanos 10:9",
        "Efésios 2:8",
        "Atos 4:12"
    ]
}

_cache_versiculo_dia = {
    "data": None,
    "versiculo": None
}

def get_versiculo_do_dia():
    hoje = date.today()

    # se já buscou hoje, reutiliza
    if _cache_versiculo_dia["data"] == hoje:
        return _cache_versiculo_dia["versiculo"]

    endpoint = "https://bible-api.com/data/almeida/random/MT,JHN,RO,PHP"
    resposta = requests.get(endpoint)

    if resposta.status_code == 200:
        dados = resposta.json()
        v = dados["random_verse"]

        versiculo = {
            "texto": v["text"],
            "ref": f'{v["book"]} {v["chapter"]}:{v["verse"]}'
        }

        _cache_versiculo_dia["data"] = hoje
        _cache_versiculo_dia["versiculo"] = versiculo

        return versiculo

    return None

#versiculo do dia
@app.route('/', methods=['GET'])
def index():
    versiculo_dia = get_versiculo_do_dia()
    return render_template("index.html", versiculo_dia=versiculo_dia)

#temas
@app.route('/tema', methods=['POST'])
def buscar_tema():
    tema = request.form.get("tema")

    if tema not in TEMAS:
        flash("Tema inválido.")
        return redirect('/')

    # escolhe versículo específico do tema
    referencia = random.choice(TEMAS[tema])

    try:
        ref_codificada = urllib.parse.quote(referencia)
        url = f"https://bible-api.com/{ref_codificada}?translation=almeida"

        resposta = requests.get(url)

        if resposta.status_code == 200:
            dados = resposta.json()

            resultado = {
                "texto": dados["text"],
                "ref": dados["reference"]
            }

            versiculo_dia = get_versiculo_do_dia()

            return render_template(
                "index.html",
                resultado_tema=resultado,
                tema=tema,
                versiculo_dia=versiculo_dia
            )

    except Exception:
        flash("Erro ao buscar versículo.")
        return redirect('/')

    return redirect('/')

@app.route('/buscar', methods=['POST'])
def buscar_referencia():
    referencia = request.form.get("referencia")

    if not referencia:
        flash("Digite uma referência bíblica.")
        return redirect('/')

    try:
        url = f"https://bible-api.com/{referencia}?translation=almeida"
        resposta = requests.get(url)

        if resposta.status_code == 200:
            dados = resposta.json()

            resultado = {
                "texto": dados["text"],
                "ref": dados["reference"]
            }

            versiculo_dia = get_versiculo_do_dia()

            return render_template(
                "index.html",
                resultado_busca=resultado,
                versiculo_dia=versiculo_dia
            )
        else:
            flash("Referência não encontrada.")
            return redirect('/')

    except Exception:
        flash("Erro ao buscar referência.")
        return redirect('/')

# ERRO 404- página não encontrada
@app.errorhandler(404)
def pagina_nao_encontrada(erro):
    return render_template('erro404.html'),404

# ERRO 500- erros internos do servidor
@app.errorhandler(500)
def erro_interno(erro):
    return render_template('erro500.html'),500 

if __name__ == '__main__':
    app.run(debug=True)