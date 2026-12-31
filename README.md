# 🍀 Simulador da Mega da Virada

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web-000000?logo=flask&logoColor=white)
![Rich](https://img.shields.io/badge/Rich-Terminal-green)
![Status](https://img.shields.io/badge/Prop%C3%B3sito-Educativo-yellow)

Quanto tempo e dinheiro seriam necessários para acertar a Mega-Sena? Este projeto utiliza o **método de Monte Carlo** para simular concursos e comparar os resultados obtidos com a probabilidade teórica exata.

Conta com **interface web** (Flask) e **versão para terminal** (Rich), reaproveitando exatamente a mesma lógica matemática e de simulação.

> ⚠️ **Aviso educativo:** projeto sem vínculo com a Caixa Econômica Federal. Não prevê resultados nem aumenta suas chances de ganhar. Cada sorteio é independente e a loteria tem expectativa matemática negativa.

![Capa do projeto Simulador da Mega da Virada](simulador_web/exempro/4.jpeg)

## ✨ Funcionalidades

- Volante clicável com **60 dezenas** (apostas de 6 a 20 números)
- Opção de **Surpresinha** (6 dezenas aleatórias) na versão web
- Critérios de parada: **Quina**, **Sena** ou limite de **2.000.000 de concursos**
- Cálculo de **custo acumulado** e **tempo estimado em anos**
- Comparativo **esperado × obtido** para Quadras, Quinas e Senas
- Ranking com as **Top 5 dezenas mais sorteadas** na simulação
- Botão para limpar e reiniciar os resultados

## 📸 Exemplos

| Interface web inicial | Simulação em andamento | Simulação da Interface |
| :---: | :---: | :---: |
| ![Interface web inicial](simulador_web/exempro/1.png) | ![Resultado da simulação](simulador_web/exempro/2.png) | ![Terminal com Rich](simulador_web/exempro/3.png) |

## 🛠️ Tecnologias

- **Python 3.10+** (lógica matemática com `math.comb` e comparação rápida via `set`)
- **Flask** e **Jinja2** (servidor e renderização web)
- **HTML** e **CSS** (interface e volante interativo)
- **Rich** (tabelas, cores e painel no terminal)

## 🚀 Como rodar

Clone o repositório e instale as dependências:

```bash
git clone https://github.com/christopherbmagalhaes-coder/Simulador-da-Mega-da-Virada.git
cd Simulador-da-Mega-da-Virada
pip install -r requirements.txt

> **Dica (Windows):** se `pip` ou `python` não forem reconhecidos, use `py -m pip` e `py`.

### 🌐 Versão web

```bash
python app.py

```

Depois, abra no navegador o endereço exibido no terminal (normalmente `http://127.0.0.1:5000`).

### 💻 Versão terminal

```bash
python simulador_mega.py
python simulador_mega.py --demo --seed 2027

```

| Opção | Descrição |
| --- | --- |
| `--demo` | Executa uma demonstração rápida |
| `--seed <número>` | Define a semente aleatória para reproduzir o mesmo resultado |
| `--sena` | Para a simulação apenas ao acertar a Sena |
| `--completo` | Roda até atingir o limite máximo de concursos |

## 📁 Estrutura do projeto

```text
├── app.py               # Rotas e integração com Flask
├── simulador_mega.py    # Regras, matemática, simulação e interface terminal (Rich)
├── requirements.txt     # Dependências do projeto
├── exemplo/             # Capturas de tela e capa do README
├── templates/
│   └── index.html       # Página principal (volante e resultados)
└── static/
    └── style.css        # Estilização da interface web

```

## 📐 A matemática por trás

O total de resultados possíveis na Mega-Sena é dado pela combinação simples:

$$C(60, 6) = 50.063.860$$

A probabilidade exata de obter exatamente $k$ acertos apostando $n$ dezenas é:

$$P(k) = \frac{C(n, k) \times C(60 - n, 6 - k)}{C(60, 6)}$$

O custo de uma aposta com $n$ dezenas equivale ao custo de $C(n, 6)$ apostas simples.

## ⚙️ Premissas da simulação

* **Aposta simples:** R$ 6,00
* **Frequência:** 3 sorteios por semana
* Todos os parâmetros podem ser ajustados diretamente em `ConfigSimulacao` no arquivo `simulador_mega.py`.
* A mesma aposta é repetida em todos os concursos, sem correção pela inflação.
* Interromper a simulação no primeiro prêmio alto distorce a frequência observada em relação à média teórica.

📄 Consulte também o [Aviso de Uso e Responsabilidade](DISCLAIMER.md).
```
https://github.com/christopherbmagalhaes-coder/Simulador-da-Mega-da-Virada/blob/main/DISCLAIMER.md
```
Criador: Christopher Magalhães
