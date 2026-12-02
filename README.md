# trabalho-psd

## Sons das notas

Os arquivos WAV usados pelo jogo ficam em `backend/sounds`. Eles são sintetizados
em PCM mono de 16 bits a 44,1 kHz com Karplus–Strong: uma linha de atraso com
realimentação e filtragem que aproxima o timbre de uma corda dedilhada.

Para gerar novamente as sete notas:

```powershell
python backend/generate_notes.py
```