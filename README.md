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

A ferramenta grava uma nota em mono por um segundo, estima sua frequência
fundamental em hertz, salva um WAV em `audio/gravacoes/` e mostra a forma de
onda:

```powershell
python -m audio.capture
```

O módulo `audio.pitch` também pode ser usado diretamente com um vetor mono de
amostras e sua taxa de amostragem:

```python
from audio.pitch import estimate_fundamental_frequency

frequency_hz = estimate_fundamental_frequency(samples, sample_rate)
```

A função retorna `None` para silêncio ou quando não encontra um pico periódico
confiável no intervalo de 50 a 1500 Hz. O processamento de áudio está separado
da interface para permitir a inclusão futura de segmentação e redução de ruído.

## Testes

```powershell
python -m unittest discover -s tests
```