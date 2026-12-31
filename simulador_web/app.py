"""Interface web do Simulador da Mega da Virada (Flask)."""
from dataclasses import replace

from flask import Flask, render_template, request

import simulador_mega as mega

app = Flask(__name__)
app.add_template_filter(mega.inteiro)
app.add_template_filter(mega.reais)

CRITERIOS = {"5": 5, "6": 6, "limite": None}


def ler_aposta(cfg):
    """Surpresinha ou dezenas marcadas no volante."""
    if request.form.get("acao") == "surpresinha":
        return mega.gerar_surpresinha(6, cfg)
    marcadas = [int(d) for d in request.form.getlist("dezena")]
    return mega.validar_dezenas(marcadas, cfg)


def montar_resumo(res, cfg):
    """Prepara os números que a página exibe."""
    tamanho = len(res.aposta)
    custo = mega.custo_por_concurso(tamanho, cfg)
    media_sena = 1 / mega.probabilidade_exata(6, tamanho, cfg)
    faixas = []
    for acertos, nome in mega.NOMES_FAIXAS.items():
        chance = mega.probabilidade_exata(acertos, tamanho, cfg)
        faixas.append((nome, 1 / chance, chance * res.total, res.acertos[acertos]))
    return {
        "res": res,
        "custo": res.total * custo,
        "anos": mega.anos_para(res.total, cfg),
        "faixas": faixas,
        "top5": res.frequencia.most_common(5),
        "sena_anos": mega.anos_para(media_sena, cfg),
        "sena_custo": media_sena * custo,
    }


@app.route("/", methods=["GET", "POST"])
def index():
    cfg = mega.ConfigSimulacao(pausa_por_lote=0)
    criterio = request.form.get("criterio", "5")
    marcadas, resumo, erro = set(), None, None
    if request.method == "POST":
        cfg = replace(cfg, parar_com=CRITERIOS.get(criterio, 5))
        marcadas = {int(d) for d in request.form.getlist("dezena") if d.isdigit()}
        try:
            aposta = ler_aposta(cfg)
            marcadas = set(aposta)
            resumo = montar_resumo(mega.simular(aposta, cfg), cfg)
        except ValueError as falha:
            erro = str(falha)
    return render_template("index.html", marcadas=marcadas, criterio=criterio,
                           r=resumo, erro=erro, cfg=cfg)


if __name__ == "__main__":
    app.run(debug=False)
