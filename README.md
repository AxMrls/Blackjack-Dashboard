# Blackjack Dashboard

Laboratorio visual de probabilidad inspirado en 21. No utiliza dinero ni apuestas.
Implementa el motor probabilístico Python aportado (original.py), adaptado en engine.py,
y una interfaz web local. No necesita instalar paquetes.

## Ejecutar
En Windows: `py -3 app.py`. En Linux/macOS: `python3 app.py`.
Abrir http://127.0.0.1:8501 en el navegador. Ctrl+C cierra el servidor.

Selecciona entre 1 y 7 jugadores, tus dos cartas, una carta por rival y la carta visible
del crupier. No se admiten duplicados de una misma carta. Selecciona una muestra y
pulsa Simular. Las cartas desconocidas se muestrean sin reemplazo.
Se comparan dos políticas fijas: plantarse o pedir y continuar hasta 17.
Los rivales también piden hasta 17 y el crupier pide con 17 suave (H17).
No se incluyen apuestas, dividir pares, doblar ni rendición.
La probabilidad de exceder 21 con una carta se calcula exactamente sobre la baraja restante;
los resultados finales se estiman por Monte Carlo con semilla fija 21.
La carta oculta del crupier se comprueba antes de simular los turnos.
No se garantiza el resultado de ninguna partida real.

## Pruebas
`python -m unittest discover -v`

## Archivos
- app.py: servidor HTTP local.
- engine.py: motor de simulación y validaciones.
- index.html: dashboard interactivo, sin dependencias externas.
- original.py: código de consola recibido, conservado para referencia.
- test_engine.py: pruebas del motor.
