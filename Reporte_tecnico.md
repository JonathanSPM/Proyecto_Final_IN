# Reporte técnico: SmartParking BI
## Introducción y objetivo
Gestionar entradas, salidas, cobros e históricos de un estacionamiento y apoyar decisiones de capacidad con un dashboard y KNN.
## Requisitos funcionales
RF01 registrar entradas sin duplicar placas activas; RF02 registrar salidas y calcular cobro; RF03 persistir y consultar historial; RF04 importar CSV; RF05 configurar capacidad y tarifa; RF06 mostrar exactamente tres gráficas; RF07 actualizar después de operaciones; RF08 clasificar ocupación futura con KNN y mostrar vecinos y exactitud histórica.
## Requisitos no funcionales
RNF01 interfaz de escritorio en español; RNF02 operación local sin internet tras instalar dependencias; RNF03 persistencia SQLite; RNF04 validación de entradas; RNF05 protección de identificadores mediante acceso local y anonimización de históricos; RNF06 reproducibilidad con README. No se incluye autenticación multiusuario.
## Arquitectura y clases
```mermaid
classDiagram
class App {
+refresh()
+enter()
+exit()
+history()
+import_data()
+settings()
}
class Store {
+enter(plate)
+exit(plate)
+rows()
+samples()
+import_csv(path)
+configure(capacity,rate)
}
class KNeighborsClassifier {
+fit(X,y)
+predict(X)
+kneighbors(X)
}
App --> Store
App --> KNeighborsClassifier : via model.predict
```
SQLite: visits(id PK, plate, entered, exited, amount); settings(key PK, value). Restricción de placa activa única.
## Inteligencia de negocios
Barras: entradas por día en los últimos siete días, para planificar personal. Circular: plazas ocupadas frente a disponibles, para gestionar capacidad inmediata. Dispersión: ocupación por hora, coloreada por nivel; contorno de los vecinos del modelo. Cada gráfica se deriva de registros persistidos, no de números aleatorios.
## KNN
Las muestras reconstruyen ocupación en cortes horarios con intervalos de entrada y salida. La etiqueta es baja (<40%), media (40% a menos de 80%) o alta (>=80%). Variables: hora y día de semana codificados con seno y coseno; escalado ajustado al entrenamiento. Se usa distancia euclidiana y voto mayoritario. Evaluación cronológica 80/20, luego ajuste con el historial completo. Se necesita un historial continuo, suficientemente representativo y capacidad constante; no se garantiza precisión futura. No se presentan resultados empíricos hasta obtener datos reales.
## Pruebas y evidencias
Pruebas automatizadas de almacenamiento y modelo en test_store.py. Para aceptación manual: registrar vehículo, verificar barras y circular; registrar salida, verificar cobro y disponibilidad; importar historial autorizado con distintos niveles, calcular KNN, comprobar vecinos en dispersión; reiniciar y verificar persistencia. Adjuntar capturas de la ejecución real y resultados de exactitud. La GUI requiere validación en un equipo con pantalla.
## Conclusión
La solución permite convertir registros operativos en información empresarial útil. La validez de las predicciones depende de la calidad y cobertura de los registros históricos.
