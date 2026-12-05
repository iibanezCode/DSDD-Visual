# Perfil de la base F2

En el fixture E19 aislado, diez ejecuciones consecutivas del commit `38823f6` tuvieron mediana 5,324 s, p95 y máximo 5,763 s, sin errores ni ejecuciones superiores a 10 s. Las pruebas de desarrollo de coherencia coincidieron temporalmente con parte de estas mediciones, por lo que la línea base tiene carga concurrente; las 30 mediciones finales se ejecutan sin otras pruebas.

Un perfil separado de F2 observó 502 llamadas a Git, 273 claves distintas y 4,991 s acumulados en Git: 278 `rev-parse`, 109 `ls-tree`, 81 `for-each-ref`, 20 `cat-file` y 14 llamadas de otros tipos. Se ha aplicado caché por intento y una captura concurrente limitada a ocho trabajadores de las tablas de refs; no se ha añadido precarga de planes ni findings, ya que el primer ensayo F3 fue de 1,4 s y el resultado final se mide por separado. Estas cifras no incluyen el arranque de `uv`.
