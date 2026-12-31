🍀 Simulador da Mega da Virada

Quanto tempo e dinheiro seriam necessários para acertar a Mega-Sena? Este projeto usa o método de Monte Carlo para simular concursos e comparar o resultado com a probabilidade teórica. Tem interface web (Flask) e versão para terminal (Rich).

Funcionalidades
Volante clicável com 60 dezenas (apostas de 6 a 20)
Surpresinha de 6 dezenas na versão web
Parada na Quina, na Sena ou em 2.000.000 de concursos
Custo acumulado e tempo estimado em anos
Quadras, Quinas e Senas: esperado × obtido
Top 5 dezenas mais sorteadas
Botão para limpar os resultados
Tecnologias

Python 3.10+, Flask, Jinja2, HTML, CSS e Rich.

Como rodar
bash
pip install -r requirements.txt

No Windows, se pip ou python não forem reconhecidos, use py -m pip e py.

Versão web

bash
python app.py

Abra no navegador o endereço mostrado no terminal.

Versão terminal

bash
python simulador_mega.py
python simulador_mega.py --demo --seed 2027

Outras opções: --sena (só para na Sena) e --completo (roda até o limite).

Estrutura
├── app.py               # rotas Flask
├── simulador_mega.py    # regras, matemática, simulação e terminal
├── requirements.txt
├── templates/index.html
└── static/style.css

A versão web reaproveita a mesma lógica da versão de terminal.

A matemática

Há C(60, 6) = 50.063.860 resultados possíveis. A chance de exatamente k acertos apostando n dezenas é:

P(k) = C(n, k) × C(60 − n, 6 − k) / C(60, 6)

Uma aposta com n dezenas custa o equivalente a C(n, 6) apostas simples.

Premissas

Aposta simples a R$ 6,00 e 3 sorteios por semana, ajustáveis em ConfigSimulacao. A mesma aposta é repetida em todos os concursos, sem correção pela inflação. Parar no primeiro prêmio alto distorce a frequência observada.

⚠️ Aviso educativo

Projeto educativo, sem vínculo com a Caixa. Não prevê resultados nem aumenta suas chances. Cada sorteio é independente e a loteria tem expectativa matemática negativa.
