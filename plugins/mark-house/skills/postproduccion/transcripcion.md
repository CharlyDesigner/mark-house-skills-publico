# Transcribir y traducir video o audio

- **Descarga**: los sitios de video suelen bloquear servidores en la nube. Pide al usuario que baje el audio en su computadora (`yt-dlp -x --audio-format mp3 <url>`), solo de contenido que tenga derecho a usar, y que te pase los archivos.
- **Convierte primero**: `ffmpeg -nostdin -i in.mp3 -ar 16000 -ac 1 a.wav`. Evita errores del decodificador de faster-whisper (`metadata_errors`); si persisten, pásale el audio como arreglo numpy leído con `wave`.
- **En CPU**: modelo `small`, `compute_type="int8"`, `cpu_threads` = núcleos, e idioma explícito. Corre archivos largos en segundo plano y guarda cada segmento conforme sale.
- **El filtro de voz (VAD) se come frases bajitas**: si un tramo sale vacío, recórtalo y repite con `vad_filter=False`.
- **Nombres y términos**: pásalos en `initial_prompt`; después unifica con un glosario.
- **Tutoriales (manualidades, recetas, software)**: convierte la transcripción en pasos por pieza, con materiales y tabla de abreviaturas traducidas. El audio no basta: lista las dudas con su **minuto exacto** para verificarlas en el video, en vez de inventar el dato.
- Entrega la traducción y el original con tiempos.
