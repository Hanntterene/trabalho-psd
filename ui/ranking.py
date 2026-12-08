from pathlib import Path


RANKING_PATH = Path(__file__).resolve().parent.parent / "ranking.txt"
MODO_FACIL = "facil"
MODO_DIFICIL = "dificil"
MODOS = (MODO_FACIL, MODO_DIFICIL)


def _normalizar_nome(nome):
    return nome.strip().casefold()


def _carregar_todas_pontuacoes():
    if not RANKING_PATH.exists():
        return {modo: [] for modo in MODOS}

    melhores_por_modo = {modo: {} for modo in MODOS}
    for linha in RANKING_PATH.read_text(encoding="utf-8").splitlines():
        if linha:
            campos = linha.rsplit("|", 2)
            if len(campos) == 2:
                modo = MODO_FACIL
                nome, pontuacao = campos
            else:
                modo, nome, pontuacao = campos
            if modo not in MODOS:
                raise ValueError(f"Modo de ranking inválido: {modo}")
            pontuacao = int(pontuacao)
            chave = _normalizar_nome(nome)
            melhores_pontuacoes = melhores_por_modo[modo]
            atual = melhores_pontuacoes.get(chave)
            if atual is None or pontuacao > atual[1]:
                melhores_pontuacoes[chave] = (nome, pontuacao)

    return {
        modo: sorted(registros.values(), key=lambda registro: registro[1], reverse=True)
        for modo, registros in melhores_por_modo.items()
    }


def carregar_pontuacoes(modo=MODO_FACIL):
    if modo not in MODOS:
        raise ValueError(f"Modo de ranking inválido: {modo}")
    return _carregar_todas_pontuacoes()[modo]


def salvar_pontuacao(nome, pontuacao, modo=MODO_FACIL):
    if modo not in MODOS:
        raise ValueError(f"Modo de ranking inválido: {modo}")

    pontuacoes_por_modo = _carregar_todas_pontuacoes()
    pontuacoes = pontuacoes_por_modo[modo]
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

    pontuacoes_por_modo[modo] = pontuacoes
    conteudo = "".join(
        f"{modo_salvo}|{nome_salvo}|{pontuacao_salva}\n"
        for modo_salvo in MODOS
        for nome_salvo, pontuacao_salva in pontuacoes_por_modo[modo_salvo]
    )
    RANKING_PATH.write_text(conteudo, encoding="utf-8")
    return True
