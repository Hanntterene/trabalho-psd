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

## Como jogar

Escolha **JOGO FÁCIL** para ver as notas tocadas ou **JOGO DIFÍCIL** para
memorizar a sequência apenas pelo som. Em ambos os modos, clique em
**TOCAR AGORA** para iniciar a gravação, toque as notas na ordem e clique em
**TERMINEI** para analisar a gravação. Faça pequenas pausas entre as notas para
que a segmentação consiga separá-las. Para ver as instruções dentro do jogo,
abra **TUTORIAL** no canto inferior direito do menu. Se a gravação não contiver
a quantidade esperada de notas ou alguma frequência não puder ser estimada,
será possível gravar novamente; três tentativas não reconhecíveis na mesma
rodada encerram o jogo. Uma sequência reconhecida, mas incorreta, também
encerra o jogo. Cada sequência correta acrescenta uma nota à próxima rodada e
atualiza a pontuação.
Gravações curtas, silenciosas ou sem notas reconhecíveis mostram uma mensagem
explicativa e podem ser tentadas novamente. A detecção de silêncio usa o RMS
absoluto do áudio antes da normalização, com limiar de `0.02` na escala PCM
normalizada; a segmentação relativa das notas permanece independente.
Enquanto aguarda uma ação, pressione **T** para iniciar a gravação ou
**Enter** para ouvir a sequência novamente. O ranking possui listas
independentes para cada modo.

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