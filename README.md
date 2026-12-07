# MeowBeat

Jogo de memória musical com interface em Pygame e ferramentas de captura e
análise de áudio.

## Instalação

Na pasta `trabalho-psd`, instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

## Executar a interface

```powershell
python main.py
```

## Gravar e estimar a frequência fundamental

A ferramenta grava áudio mono por um segundo, aplica um filtro passa-faixa
Butterworth de 20 a 5000 Hz e normalização de pico, segmenta as notas por
energia RMS de curto prazo, estima a frequência fundamental de cada segmento e
informa a altura de cada nota em semitons relativos à primeira nota estimada.
O filtro atenua ruídos fora da faixa; não é uma redução adaptativa de ruído.
Também salva o WAV original em `audio/gravacoes/` e mostra a forma de onda:

```powershell
python -m audio.capture
```

O pipeline e suas etapas também podem ser usados separadamente, sem iniciar o
frontend:

```python
from audio import analyze_audio, preprocess_audio, segment_notes

processed = preprocess_audio(samples, sample_rate)
segments = segment_notes(processed, sample_rate)
notes = analyze_audio(samples, sample_rate)
```

`analyze_audio` retorna objetos `AnalyzedNote` com início/fim em segundos,
frequência estimada em hertz, `note_name` (classe de nota de C a B, com
sustenidos, sem indicar oitava) e `relative_semitones` arredondado ao semitom
mais próximo. A conversão usa temperamento igual com A4 = 440 Hz. O primeiro
segmento com frequência válida é a referência (`0`).
Frequências não estimáveis permanecem como `None`. Por padrão, o estimador
procura fundamentais entre 20 e 5000 Hz. A segmentação usa quadros de 20 ms com
salto de 10 ms e une pausas menores que 100 ms; os parâmetros podem ser
ajustados diretamente em `segment_notes`, que retorna pares de índices de
amostras `(início, fim)`. Essas etapas continuam independentes da interface.

## Testes

```powershell
python -m unittest discover -s tests
```