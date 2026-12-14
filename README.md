
# SmartParking BI

## Sistema de Gestión de Estacionamiento con Inteligencia de Negocios y KNN

### Integrantes del equipo

- Jonathan Said Pérez Méndez
- Lizeth Aco Texca

## Descripción

SmartParking BI es un sistema de gestión empresarial
orientado a la administración de estacionamientos.

Permite registrar entradas y salidas de vehículos,
calcular cobros, consultar registros históricos y
analizar información mediante un Dashboard interactivo.

Integra el algoritmo KNN (K-Nearest Neighbors) para
clasificar los niveles de ocupación utilizando datos
históricos.

## Funcionalidades

- Registro de entrada de vehículos.
- Registro de salida de vehículos.
- Cálculo automático de cobros.
- Consulta del historial.
- Control de espacios disponibles.
- Almacenamiento permanente en SQLite.
- Importación de datos históricos reales.
- Dashboard con tres gráficas dinámicas.
- Predicción mediante KNN.
- Selección de 3, 5 y 7 vecinos.
- Configuración de capacidad y tarifa.

## Tecnologías utilizadas

- Python
- CustomTkinter
- SQLite
- Matplotlib
- NumPy
- Scikit-learn
- Visual Studio Code

## Instalación

Se requiere tener Python instalado.

Abrir la carpeta del proyecto en Visual Studio Code.

Crear un entorno virtual:

    python3 -m venv .venv

Activar el entorno virtual en macOS:

    source .venv/bin/activate

Activar el entorno virtual en Windows (PowerShell):

    .venv\Scripts\Activate.ps1

Instalar las dependencias:

    python -m pip install -r requirements.txt

## Ejecución

Ejecutar el siguiente comando:

    python app.py

## Dashboard

El sistema incluye tres gráficas:

1. Gráfica de barras:
   representa las entradas por día o el promedio
   histórico de ocupación.

2. Gráfica circular:
   representa la distribución de espacios o los
   niveles históricos de ocupación.

3. Gráfica de dispersión:
   representa las mediciones históricas, los niveles
   de ocupación y los vecinos seleccionados por KNN.

## Algoritmo KNN

El algoritmo utiliza la hora y el día de la semana
para identificar registros históricos similares.

Los niveles de ocupación se clasifican en:

- Baja: menor al 40%.
- Media: desde 40% hasta menos de 80%.
- Alta: desde 80% hasta 100%.

## Datos históricos

Se utiliza el conjunto de datos Parking Birmingham,
obtenido del repositorio UCI Machine Learning.

Estacionamiento seleccionado: BHMBCCMKT01.

Mediciones válidas: 1,307.

Fuente:
https://archive.ics.uci.edu/dataset/482/parking+birmingham

Para importar los datos, seleccionar la opción
Importar Birmingham y abrir el archivo dataset.csv.

## Resultados de KNN

| Vecinos | Exactitud histórica |
|---------|---------------------|
| K = 3   | 88.93%              |
| K = 5   | 89.31%              |
| K = 7   | 89.31%              |

Los resultados corresponden a los datos históricos
de Birmingham y no representan una validación
predictiva del estacionamiento local.

## Estructura del proyecto

- app.py: interfaz gráfica y Dashboard.
- model.py: algoritmo KNN.
- store.py: administración de la base de datos.
- dataset.csv: datos históricos.
- parking.db: base de datos SQLite.
- requirements.txt: dependencias.
- test_store.py: pruebas automatizadas.
- README.md: documentación del proyecto.

## Inteligencia de Negocios

El sistema transforma los registros almacenados
en indicadores empresariales que permiten analizar
la ocupación, identificar horarios de mayor demanda
y apoyar la toma de decisiones.

## Finalidad

Proyecto académico de gestión empresarial,
Inteligencia de Negocios y aprendizaje automático.

Desarrollado en diciembre de 2026.
