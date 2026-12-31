#!/usr/bin/env python3
"""Simulador de Probabilidade da Mega da Virada (método de Monte Carlo).

Projeto educativo: não prevê resultados nem aumenta chances de ganhar.
"""
from __future__ import annotations

import argparse
import math
import random
import time
from collections import Counter
from dataclasses import dataclass, field, replace
from typing import Callable

from rich import box
from rich.columns import Columns
from rich.console import Console
from rich.panel import Panel
from rich.progress import (BarColumn, MofNCompleteColumn, Progress,
                           TextColumn, TimeElapsedColumn, TimeRemainingColumn)
from rich.prompt import Prompt
from rich.table import Table


# =-=-=-=-= 1. Configuração =-=-=-=-=
MODO_INTERATIVO = True  # False = roda direto com DEZENAS_PADRAO
DEZENAS_PADRAO = (7, 13, 21, 34, 45, 58)
NOMES_FAIXAS = {4: "Quadra", 5: "Quina", 6: "Sena"}


@dataclass(frozen=True)
class ConfigSimulacao:
    """Parâmetros da simulação."""
    menor_dezena: int = 1
    maior_dezena: int = 60
    dezenas_sorteadas: int = 6
    min_aposta: int = 6
    max_aposta: int = 20
    valor_aposta_simples: float = 6.00  # conferido em 30/12/2026; pode mudar
    sorteios_por_semana: int = 3        # concursos regulares; ajuste se mudar
    limite_simulacoes: int = 2_000_000
    parar_com: int | None = 5           # 5 = Quina+, 6 = só Sena, None = limite
    tamanho_lote: int = 2_000
    pausa_por_lote: float = 0.03        # deixa a barra visível para o vídeo
    semente: int | None = None          # fixe para repetir a mesma simulação


@dataclass
class ResultadoSimulacao:
    """Métricas produzidas pelo motor."""
    aposta: tuple[int, ...]
    total: int = 0
    acertos: Counter = field(default_factory=Counter)
    frequencia: Counter = field(default_factory=Counter)
    melhor_sorteio: tuple[int, ...] = ()
    melhor_acertos: int = -1
    duracao_s: float = 0.0


# =-=-=-=-= 2. Validação e entrada =-=-=-=-=
def validar_dezenas(dezenas: list[int], cfg: ConfigSimulacao) -> tuple[int, ...]:
    """Valida e devolve as dezenas ordenadas."""
    if not cfg.min_aposta <= len(dezenas) <= cfg.max_aposta:
        raise ValueError(f"Escolha de {cfg.min_aposta} a {cfg.max_aposta} dezenas.")
    if len(set(dezenas)) != len(dezenas):
        raise ValueError("Não repita dezenas.")
    if not all(cfg.menor_dezena <= d <= cfg.maior_dezena for d in dezenas):
        raise ValueError(f"Use números de {cfg.menor_dezena} a {cfg.maior_dezena}.")
    return tuple(sorted(dezenas))


def interpretar_aposta(texto: str, cfg: ConfigSimulacao) -> tuple[int, ...]:
    """Converte '1, 2 3' em uma aposta válida."""
    try:
        dezenas = [int(parte) for parte in texto.replace(",", " ").split()]
    except ValueError:
        raise ValueError("Digite apenas números inteiros.") from None
    return validar_dezenas(dezenas, cfg)


def gerar_surpresinha(quantidade: int, cfg: ConfigSimulacao) -> tuple[int, ...]:
    """Gera uma aposta aleatória."""
    if not cfg.min_aposta <= quantidade <= cfg.max_aposta:
        raise ValueError(f"Escolha de {cfg.min_aposta} a {cfg.max_aposta} dezenas.")
    universo = range(cfg.menor_dezena, cfg.maior_dezena + 1)
    return tuple(sorted(random.sample(universo, quantidade)))


# =-=-=-=-= 3. Matemática teórica =-=-=-=-=
def total_combinacoes(cfg: ConfigSimulacao) -> int:
    """Total de resultados possíveis de um sorteio."""
    universo = cfg.maior_dezena - cfg.menor_dezena + 1
    return math.comb(universo, cfg.dezenas_sorteadas)


def probabilidade_exata(acertos: int, tamanho: int, cfg: ConfigSimulacao) -> float:
    """Distribuição hipergeométrica: chance de exatamente `acertos` por sorteio."""
    universo = cfg.maior_dezena - cfg.menor_dezena + 1
    favoraveis = (math.comb(tamanho, acertos)
                  * math.comb(universo - tamanho, cfg.dezenas_sorteadas - acertos))
    return favoraveis / total_combinacoes(cfg)


def custo_por_concurso(tamanho: int, cfg: ConfigSimulacao) -> float:
    """Uma aposta com N dezenas equivale a C(N, 6) apostas simples."""
    return math.comb(tamanho, cfg.dezenas_sorteadas) * cfg.valor_aposta_simples


def anos_para(concursos: float, cfg: ConfigSimulacao) -> float:
    """Converte quantidade de concursos em anos."""
    return concursos / (cfg.sorteios_por_semana * 365.25 / 7)


# =-=-=-=-= 4. Motor de simulação (Monte Carlo) =-=-=-=-=
def simular(aposta: tuple[int, ...], cfg: ConfigSimulacao,
            ao_progredir: Callable[[ResultadoSimulacao], None] | None = None
            ) -> ResultadoSimulacao:
    """Sorteia até atingir o critério de parada ou o limite."""
    rng = random.Random(cfg.semente)
    universo = range(cfg.menor_dezena, cfg.maior_dezena + 1)
    aposta_set = set(aposta)
    res = ResultadoSimulacao(aposta)
    inicio = time.perf_counter()

    while res.total < cfg.limite_simulacoes:
        sorteio = rng.sample(universo, cfg.dezenas_sorteadas)
        pontos = len(aposta_set & set(sorteio))
        res.total += 1
        res.acertos[pontos] += 1
        res.frequencia.update(sorteio)
        if pontos > res.melhor_acertos:
            res.melhor_acertos = pontos
            res.melhor_sorteio = tuple(sorted(sorteio))
        parou = cfg.parar_com is not None and pontos >= cfg.parar_com
        if ao_progredir and (parou or res.total % cfg.tamanho_lote == 0):
            ao_progredir(res)
            time.sleep(cfg.pausa_por_lote)
        if parou:
            break

    if ao_progredir:
        ao_progredir(res)
    res.duracao_s = time.perf_counter() - inicio
    return res


# =-=-=-=-= 5. Interface e visualização =-=-=-=-=
console = Console()


def inteiro(valor: float) -> str:
    """Formata no padrão brasileiro: 1.234.567."""
    return f"{valor:,.0f}".replace(",", ".")


def reais(valor: float) -> str:
    """Formata em R$ 1.234,56."""
    texto = f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")
    return f"R$ {texto}"


def bolas(dezenas: tuple[int, ...], destaque: set[int] | None = None) -> str:
    """Desenha as dezenas, destacando os acertos."""
    destaque = destaque or set()
    return " ".join(
        f"[bold black on {'bright_green' if d in destaque else 'white'}] {d:02d} [/]"
        for d in dezenas)


def mostrar_cabecalho() -> None:
    console.print(Panel(
        "[bold bright_green]🍀 SIMULADOR DA MEGA DA VIRADA[/]\n"
        "Método de Monte Carlo · Quanto custa perseguir a sorte?",
        box=box.DOUBLE, border_style="green", expand=False, padding=(1, 4)))


def escolher_aposta(cfg: ConfigSimulacao) -> tuple[int, ...]:
    """Menu inicial; repete até receber uma aposta válida."""
    console.print("\n[bold]1[/] Dezenas padrão   [bold]2[/] Aposta manual   "
                  "[bold]3[/] Surpresinha")
    opcao = Prompt.ask("Escolha", choices=["1", "2", "3"], default="1")
    if opcao == "1":
        return validar_dezenas(list(DEZENAS_PADRAO), cfg)
    while True:
        try:
            if opcao == "2":
                return interpretar_aposta(
                    Prompt.ask("Dezenas (separe por espaço ou vírgula)"), cfg)
            return gerar_surpresinha(
                int(Prompt.ask("Quantas dezenas? (6 a 20)", default="6")), cfg)
        except ValueError as erro:
            mensagem = str(erro)
            if mensagem.startswith("invalid literal"):
                mensagem = "Digite um número inteiro."
            console.print(f"[red]✗ {mensagem}[/]")


def executar_com_progresso(aposta: tuple[int, ...],
                           cfg: ConfigSimulacao) -> ResultadoSimulacao:
    """Liga o motor à barra de progresso (ETA refere-se ao limite máximo)."""
    colunas = (TextColumn("{task.description}"), BarColumn(bar_width=None),
               MofNCompleteColumn(), TimeElapsedColumn(),
               TextColumn("ETA máx."), TimeRemainingColumn())
    with Progress(*colunas, console=console) as barra:
        tarefa = barra.add_task("Sorteando…", total=cfg.limite_simulacoes)

        def atualizar(res: ResultadoSimulacao) -> None:
            barra.update(tarefa, completed=res.total,
                         description=f"Quadras [cyan]{res.acertos[4]}[/] · "
                                     f"Quinas [yellow]{res.acertos[5]}[/]")

        return simular(aposta, cfg, atualizar)


def mostrar_cartoes(res: ResultadoSimulacao, cfg: ConfigSimulacao) -> None:
    custo = res.total * custo_por_concurso(len(res.aposta), cfg)
    cartoes = [("Concursos simulados", inteiro(res.total), "cyan"),
               ("Dinheiro gasto", reais(custo), "red"),
               ("Tempo jogando", f"{inteiro(anos_para(res.total, cfg))} anos",
                "yellow")]
    console.print(Columns(
        [Panel(f"[bold {cor}]{valor}[/]", title=titulo, border_style=cor,
               padding=(1, 3)) for titulo, valor, cor in cartoes]))


def mostrar_tabela(res: ResultadoSimulacao, cfg: ConfigSimulacao) -> None:
    tabela = Table(title="Resultado da simulação", box=box.ROUNDED,
                   show_header=False, show_lines=True)
    tabela.add_column(style="bold")
    tabela.add_column()
    combinacoes = total_combinacoes(cfg)
    top5 = "  ".join(f"{d:02d} ({inteiro(q)}x)"
                     for d, q in res.frequencia.most_common(5))
    tabela.add_row("Sua aposta", bolas(res.aposta, set(res.melhor_sorteio)))
    tabela.add_row(f"Melhor sorteio ({res.melhor_acertos} acertos)",
                   bolas(res.melhor_sorteio, set(res.aposta)))
    tabela.add_row("Concursos simulados", inteiro(res.total))
    tabela.add_row("Combinações possíveis",
                   f"{inteiro(combinacoes)}\nsimulados = "
                   + f"{res.total / combinacoes:.2%} desse número".replace(".", ","))
    tabela.add_row("Custo total",
                   reais(res.total * custo_por_concurso(len(res.aposta), cfg)))
    tabela.add_row("Tempo estimado",
                   f"{inteiro(anos_para(res.total, cfg))} anos "
                   f"({cfg.sorteios_por_semana} sorteios/semana)")
    tabela.add_row("Quadras · Quinas · Senas",
                   " · ".join(str(res.acertos[k]) for k in NOMES_FAIXAS))
    tabela.add_row("Top 5 dezenas sorteadas", top5)
    console.print(tabela)


def mostrar_probabilidades(res: ResultadoSimulacao, cfg: ConfigSimulacao) -> None:
    tabela = Table(title="Teoria × simulação (por concurso)", box=box.ROUNDED)
    for coluna in ("Faixa", "Chance teórica", "Esperado", "Observado",
                   "Freq. observada"):
        tabela.add_column(coluna, justify="right")
    for acertos, nome in NOMES_FAIXAS.items():
        chance = probabilidade_exata(acertos, len(res.aposta), cfg)
        obtidos = res.acertos[acertos]
        tabela.add_row(
            nome, f"1 em {inteiro(1 / chance)}",
            f"{chance * res.total:.2f}".replace(".", ","), str(obtidos),
            f"1 em {inteiro(res.total / obtidos)}" if obtidos else "—")
    console.print(tabela)


def mostrar_realidade(res: ResultadoSimulacao, cfg: ConfigSimulacao) -> None:
    media = 1 / probabilidade_exata(6, len(res.aposta), cfg)
    gasto = media * custo_por_concurso(len(res.aposta), cfg)
    console.print(Panel(
        f"Para a [bold]Sena[/], a espera média com esta aposta é de "
        f"[bold]{inteiro(media)}[/] concursos:\n"
        f"cerca de [bold yellow]{inteiro(anos_para(media, cfg))} anos[/] e "
        f"[bold red]{reais(gasto)}[/].\n"
        "É uma média estatística, não um prazo. A loteria tem expectativa "
        "matemática negativa.",
        title="🎯 Choque de realidade", border_style="magenta", expand=False))
    if cfg.parar_com is not None:
        console.print("[dim]Nota: parar no primeiro prêmio alto distorce a "
                      "frequência observada. Para comparar, use --completo.[/]")
    console.print(f"[dim]Aposta simples: {reais(cfg.valor_aposta_simples)} "
                  "(valor pode mudar). Simulação educativa.[/]")


# =-=-=-=-= 6. Orquestração =-=-=-=-=
def ler_argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Simulador da Mega da Virada")
    parser.add_argument("--demo", action="store_true", help="sem perguntas")
    parser.add_argument("--seed", type=int, help="resultado reproduzível")
    parser.add_argument("--sena", action="store_true", help="só para na Sena")
    parser.add_argument("--completo", action="store_true",
                        help="roda até o limite")
    return parser.parse_args()


def montar_config(args: argparse.Namespace) -> ConfigSimulacao:
    cfg = ConfigSimulacao(semente=args.seed)
    if args.completo:
        return replace(cfg, parar_com=None)
    return replace(cfg, parar_com=6) if args.sena else cfg


def main() -> None:
    args = ler_argumentos()
    cfg = montar_config(args)
    mostrar_cabecalho()
    if args.demo or not MODO_INTERATIVO:
        aposta = validar_dezenas(list(DEZENAS_PADRAO), cfg)
    else:
        aposta = escolher_aposta(cfg)
    console.print(f"\nAposta: {bolas(aposta)}\n")
    resultado = executar_com_progresso(aposta, cfg)
    mostrar_cartoes(resultado, cfg)
    mostrar_tabela(resultado, cfg)
    mostrar_probabilidades(resultado, cfg)
    mostrar_realidade(resultado, cfg)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        console.print("\n[yellow]Simulação cancelada.[/]")
