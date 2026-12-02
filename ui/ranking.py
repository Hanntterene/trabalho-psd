from pathlib import Path


RANKING_PATH = Path(__file__).resolve().parent.parent / "ranking.txt"


def _normalizar_nome(nome):
    return nome.strip().casefold()


def carregar_pontuacoes():
    if not RANKING_PATH.exists():
        return []

    melhores_pontuacoes = {}
    for linha in RANKING_PATH.read_text(encoding="utf-8").splitlines():
        if linha:
            nome, pontuacao = linha.rsplit("|", 1)
            pontuacao = int(pontuacao)
            chave = _normalizar_nome(nome)
            atual = melhores_pontuacoes.get(chave)
            if atual is None or pontuacao > atual[1]:
                melhores_pontuacoes[chave] = (nome, pontuacao)

    return sorted(
        melhores_pontuacoes.values(),
        key=lambda registro: registro[1],
        reverse=True,
    )


def salvar_pontuacao(nome, pontuacao):
    pontuacoes = carregar_pontuacoes()
    chave_nome = _normalizar_nome(nome)
    pontuacao_existente = next(
        (
            pontuacao_salva
            for nome_salvo, pontuacao_salva in pontuacoes
            if _normalizar_nome(nome_salvo) == chave_nome
        ),
        None,
    )

    if pontuacao_existente is not None:
        if pontuacao <= pontuacao_existente:
            return False
        pontuacoes = [
            registro
            for registro in pontuacoes
            if _normalizar_nome(registro[0]) != chave_nome
        ]

    pontuacoes.append((nome, pontuacao))
    pontuacoes.sort(key=lambda registro: registro[1], reverse=True)

    conteudo = "".join(
        f"{nome_salvo}|{pontuacao_salva}\n"
        for nome_salvo, pontuacao_salva in pontuacoes
    )
    RANKING_PATH.write_text(conteudo, encoding="utf-8")
    return True
