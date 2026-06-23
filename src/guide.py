"""
Guía de validación: secuencia lógica recomendada.

Define en qué orden conviene obtener cada característica de desempeño y qué se
necesita recolectar en cada paso. El orden no es arbitrario: cada paso habilita
o alimenta al siguiente (p. ej. la incertidumbre combina precisión y sesgo).
"""

# Cada paso: (n, clave, título, clausula, qué recolectar, criterio típico)
VALIDATION_STEPS = [
    {
        "n": 1,
        "key": "selectividad",
        "titulo": "Selectividad / interferencias",
        "clausula": "7.2.2",
        "recolectar": (
            "Mediciones del analito con y sin interferentes/matriz, o dos "
            "calibraciones (disolvente vs. matriz). Confirma que el método "
            "responde al analito y no a otra cosa."
        ),
        "criterio": "Efecto matriz dentro de tolerancia; sin interferencia significativa.",
        "porque_primero": (
            "Si el método no es selectivo, el resto de la validación no tiene "
            "sentido: estarías validando una medición ambigua."
        ),
    },
    {
        "n": 2,
        "key": "linealidad",
        "titulo": "Linealidad y rango de trabajo",
        "clausula": "7.2.2",
        "recolectar": (
            "Curva de calibración con 5-7 niveles de concentración, idealmente "
            "por duplicado, cubriendo el rango esperado de trabajo."
        ),
        "criterio": "R² ≥ 0.995; residuos sin patrón sistemático.",
        "porque_primero": (
            "Establece el modelo de calibración del que dependen LOD/LOQ, "
            "el rango y el cálculo de resultados."
        ),
    },
    {
        "n": 3,
        "key": "lod_loq",
        "titulo": "Límite de detección y cuantificación",
        "clausula": "7.2.2",
        "recolectar": (
            "Se calculan desde la misma curva de calibración (desviación "
            "estándar residual y pendiente). Opcional: blancos repetidos."
        ),
        "criterio": "LOQ por debajo del nivel de interés analítico.",
        "porque_primero": (
            "Definen el extremo inferior del rango de trabajo, necesario "
            "antes de evaluar exactitud cerca del límite."
        ),
    },
    {
        "n": 4,
        "key": "exactitud",
        "titulo": "Exactitud / veracidad y sesgo",
        "clausula": "7.2.2",
        "recolectar": (
            "Réplicas de un material de referencia certificado (CRM) o muestras "
            "fortificadas con valor conocido, en varios niveles del rango."
        ),
        "criterio": "Recuperación dentro de tolerancia; sesgo no significativo.",
        "porque_primero": (
            "Responde si el método da el valor correcto; alimenta el "
            "presupuesto de incertidumbre."
        ),
    },
    {
        "n": 5,
        "key": "precision",
        "titulo": "Precisión (repetibilidad e intermedia)",
        "clausula": "7.2.2",
        "recolectar": (
            "Réplicas en condiciones de repetibilidad (mismo día/analista) y "
            "en varios días/analistas para la precisión intermedia."
        ),
        "criterio": "RSD% dentro del criterio del método.",
        "porque_primero": (
            "Cuantifica la dispersión del método; es otra entrada clave del "
            "presupuesto de incertidumbre."
        ),
    },
    {
        "n": 6,
        "key": "robustez",
        "titulo": "Robustez",
        "clausula": "7.2.2",
        "recolectar": (
            "Diseño de dos niveles (-1/+1) variando deliberadamente factores "
            "del método (temperatura, pH, flujo, tiempo...) y midiendo la "
            "respuesta de cada corrida."
        ),
        "criterio": "Ningún factor con efecto significativo (método de Lenth).",
        "porque_primero": (
            "Verifica que pequeñas variaciones no alteren el resultado; "
            "informa qué controlar en el procedimiento."
        ),
    },
    {
        "n": 7,
        "key": "incertidumbre",
        "titulo": "Incertidumbre de medición",
        "clausula": "7.6",
        "recolectar": (
            "Las fuentes principales: precisión, sesgo, calibración, pureza de "
            "estándares, material volumétrico, etc., con su magnitud y "
            "distribución."
        ),
        "criterio": "U expandida (k=2) reportada y adecuada al uso previsto.",
        "porque_primero": (
            "Es la síntesis final: combina las contribuciones de los pasos "
            "anteriores en un único número con su factor de cobertura."
        ),
    },
    {
        "n": 8,
        "key": "control",
        "titulo": "Aseguramiento de validez (cartas de control)",
        "clausula": "7.7",
        "recolectar": (
            "Mediciones periódicas de una muestra de control una vez el método "
            "está en uso de rutina."
        ),
        "criterio": "Proceso bajo control (reglas de Westgard sin alarmas).",
        "porque_primero": (
            "Tras validar, monitorea en el tiempo que el método siga siendo "
            "válido (es continuo, no parte de la validación inicial)."
        ),
    },
]


# Guía detallada por módulo: cómo producir el dato, cómo interpretarlo, qué
# criterio aplicar, y una nota por columna (se usa en el Excel y en la app).
DATA_GUIDE = {
    "calibracion": {
        "titulo": "Linealidad y rango de trabajo",
        "como_producir": (
            "Prepara 5 a 7 niveles de concentración que cubran el rango "
            "esperado, idealmente por duplicado, y mide la señal del "
            "instrumento para cada nivel en una misma sesión."),
        "como_interpretar": (
            "La pendiente refleja la sensibilidad; el R² indica qué tan cerca "
            "están los puntos de la recta; los residuos deben repartirse al "
            "azar, sin forma de curva."),
        "criterio": "R² ≥ 0.995 y residuos sin patrón. El rango válido va del LOQ al nivel más alto que cumpla.",
        "columnas": {
            "concentracion": "Concentración conocida del estándar (mismas unidades en toda la columna).",
            "senal": "Respuesta del instrumento: área, absorbancia, cuentas, etc.",
        },
    },
    "lod_loq": {
        "titulo": "Límite de detección y cuantificación",
        "como_producir": (
            "Se calculan desde la misma curva de calibración (hoja "
            "'calibracion'); opcionalmente, mide blancos repetidos."),
        "como_interpretar": "LOD = mínimo detectable; LOQ = mínimo que se puede cuantificar con confianza.",
        "criterio": "El LOQ debe quedar por debajo del nivel de interés analítico.",
        "columnas": {},
    },
    "exactitud": {
        "titulo": "Exactitud / veracidad y sesgo",
        "como_producir": (
            "Mide al menos 5 réplicas de un material de referencia certificado "
            "(CRM) o de una muestra fortificada con valor conocido, usando el "
            "método de rutina."),
        "como_interpretar": (
            "Recuperación cercana a 100 % indica veracidad; el sesgo es la "
            "diferencia con la referencia; el valor-p dice si ese sesgo es "
            "real o producto del azar."),
        "criterio": "Recuperación dentro de la tolerancia del método (p. ej. 90–110 %) y valor-p ≥ α.",
        "columnas": {
            "valor": "Cada medición del material de referencia, una por fila.",
        },
    },
    "precision": {
        "titulo": "Precisión",
        "como_producir": (
            "Mide la misma muestra varias veces: en una sola sesión para "
            "repetibilidad, y repartida en varios días/analistas/equipos para "
            "la precisión intermedia (la columna 'grupo' identifica el día o serie)."),
        "como_interpretar": (
            "El RSD % resume la dispersión. Si la variación entre días supera "
            "la de un mismo día, hay una fuente de variabilidad que conviene controlar."),
        "criterio": "RSD % por debajo del límite definido por el método.",
        "columnas": {
            "grupo": "Identifica el día, analista o serie (ej. 'Día 1').",
            "valor": "Resultado medido de esa réplica.",
        },
    },
    "selectividad": {
        "titulo": "Selectividad — efecto matriz",
        "como_producir": (
            "Prepara dos calibraciones equivalentes: una en disolvente puro y "
            "otra en la matriz real, y mide la señal de ambas a cada nivel."),
        "como_interpretar": "Si las pendientes difieren, la matriz altera la respuesta (efecto matriz).",
        "criterio": "Efecto matriz dentro de tolerancia (p. ej. ±5 %); si no, usar calibración matrizada.",
        "columnas": {
            "concentracion": "Concentración del estándar en cada nivel.",
            "senal_solvente": "Señal medida en disolvente puro.",
            "senal_matriz": "Señal medida en la matriz real.",
        },
    },
    "interferencia": {
        "titulo": "Selectividad — interferencia",
        "como_producir": "Mide la muestra con y sin el interferente sospechoso, en pares.",
        "como_interpretar": "Un cambio sistemático entre ambas indica interferencia.",
        "criterio": "valor-p ≥ α (sin interferencia significativa).",
        "columnas": {
            "sin_interferente": "Medición sin el interferente.",
            "con_interferente": "Medición del mismo par, con el interferente.",
        },
    },
    "robustez": {
        "titulo": "Robustez",
        "como_producir": (
            "Elige factores del método (temperatura, pH, flujo, tiempo...) y "
            "mídelos a dos niveles: bajo (−1) y alto (+1), según un diseño. "
            "Registra la respuesta de cada corrida."),
        "como_interpretar": (
            "El efecto de cada factor es cuánto cambia la respuesta entre +1 y "
            "−1. El método de Lenth marca cuáles son significativos sin réplicas."),
        "criterio": "Ningún factor con efecto significativo; los que lo sean, contrólalos en el procedimiento.",
        "columnas": {
            "A": "Nivel del factor A en cada corrida: −1 (bajo) o +1 (alto).",
            "respuesta": "Resultado medido de la corrida.",
        },
    },
    "incertidumbre": {
        "titulo": "Incertidumbre de medición",
        "como_producir": (
            "Lista las fuentes de incertidumbre (repetibilidad, calibración, "
            "material volumétrico, pureza del estándar...) y, para cada una, su "
            "magnitud y la forma de su distribución."),
        "como_interpretar": (
            "Cada fuente se convierte a incertidumbre estándar y se combinan; "
            "la U expandida (k=2) da el intervalo final. La contribución % "
            "muestra qué fuente pesa más."),
        "criterio": "U adecuada al uso previsto; enfoca mejoras en la fuente dominante.",
        "columnas": {
            "fuente": "Nombre de la fuente de incertidumbre.",
            "valor": "Magnitud: semi-rango o incertidumbre, según la distribución.",
            "distribucion": "normal, normal_k2, rectangular o triangular.",
            "sensibilidad": "Coeficiente de sensibilidad c (deja 1 si no aplica).",
        },
    },
    "qc": {
        "titulo": "Aseguramiento de validez (cartas de control)",
        "como_producir": (
            "Con el método ya en rutina, mide periódicamente una muestra de "
            "control estable y registra la fecha y el valor."),
        "como_interpretar": (
            "La carta muestra si el proceso se mantiene dentro de ±3 SD; las "
            "reglas de Westgard avisan de errores o derivas."),
        "criterio": "Sin alarmas de Westgard (proceso bajo control).",
        "columnas": {
            "fecha": "Fecha u orden de la medición de control.",
            "valor": "Valor medido de la muestra de control.",
        },
    },
}
