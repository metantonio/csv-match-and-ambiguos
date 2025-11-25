# CSV Person Matcher

Este proyecto contiene un script de Python (`match_people.py`) diseñado para cruzar información entre dos archivos CSV: un listado maestro de personas y un archivo de respuestas de una encuesta.

El objetivo es identificar "sin lugar a dudas" a las personas de la encuesta dentro del listado maestro basándose en sus nombres, y separar los casos donde la identificación es ambigua o no se encuentra.

## Requisitos de los Archivos CSV

Para que el script funcione correctamente, los archivos de entrada deben tener las siguientes columnas (los nombres de las columnas son sensibles a mayúsculas/minúsculas según el script):

### 1. Archivo del Listado Maestro (ej. `Listado de Cachurecos Atlanta csv.csv`)
Este archivo debe contener los detalles completos de las personas.
*   `PRIMER_NOMBRE`: Primer nombre de la persona.
*   `SEGUNDO_NOMBRE`: Segundo nombre (opcional, pero recomendado para mejor precisión).
*   `PRIMER_APELLIDO`: Primer apellido.
*   `SEGUNDO_APELLIDO`: Segundo apellido (opcional).
*   `NUMERO_IDENTIDAD`: Identificador único (usado para reportar posibles coincidencias).
*   `tel`: Número de teléfono (u otros datos de contacto que se quieran unir).
*   Otras columnas adicionales serán preservadas en el archivo de salida "matched".

### 2. Archivo de Encuesta (ej. `test-1-survey - Form Responses 1.csv`)
Este archivo contiene los datos a buscar.
*   `nombre`: El nombre de la persona. Puede ser un solo nombre, "Nombre Apellido", o el nombre completo.
*   `email`: Correo electrónico (opcional, se preserva en la salida).
*   Otras columnas de la encuesta también se preservan.

## ¿Cómo funciona el código?

El script `match_people.py` realiza los siguientes pasos:

1.  **Normalización**: Lee ambos archivos y normaliza los textos (elimina acentos, convierte a minúsculas) para evitar errores por diferencias de formato (ej. "Pérez" vs "Perez").
2.  **Tokenización**: Divide los nombres en "tokens" (palabras individuales).
3.  **Matching (Cruce)**:
    *   Para cada persona en la encuesta, busca candidatos en el listado maestro.
    *   **Criterio Estricto**:
        1.  El primer "token" del nombre en la encuesta debe coincidir con el `PRIMER_NOMBRE` del listado.
        2.  Todos los demás "tokens" (palabras) presentes en el nombre de la encuesta deben existir en alguna parte del nombre completo del listado (nombres o apellidos).
4.  **Clasificación**:
    *   **Coincidencia Exacta (Matched)**: Si se encuentra **exactamente una** persona en el listado que cumple los criterios, se considera un match. Se unen los datos de ambos archivos en un solo registro.
    *   **Ambigua (Ambiguous)**: Si se encuentran **varias** personas que cumplen los criterios (ej. buscar "Juan Perez" y encontrar 5 "Juan Perez" diferentes), se marca como ambiguo. No se unen los datos, pero se reportan los posibles candidatos.
    *   **No Encontrado (Unmatched)**: Si no se encuentra ninguna coincidencia que cumpla los criterios estrictos.

## Archivos de Salida

El script genera tres archivos en la misma carpeta:

1.  **`matched_people.csv`**: Contiene las personas identificadas exitosamente. Incluye todas las columnas de la encuesta más todas las columnas del listado maestro correspondientes a la persona encontrada.
2.  **`ambiguous_matches.csv`**: Contiene las filas de la encuesta que tuvieron múltiples coincidencias posibles. Incluye columnas adicionales:
    *   `possible_matches_count`: Cantidad de candidatos encontrados.
    *   `candidate_ids`: Los `NUMERO_IDENTIDAD` de los posibles candidatos.
    *   `candidate_names`: Los nombres completos de los posibles candidatos para revisión manual.
3.  **`unmatched_people.csv`**: (Si se habilita en el código) Contiene las filas de la encuesta que no tuvieron ninguna coincidencia.

## Ejecución

Para correr el script, asegúrate de tener Python instalado y ejecuta:

```bash
python match_people.py
```

Asegúrate de que las rutas a los archivos CSV dentro del script (`listado_path` y `survey_path`) apunten a la ubicación correcta de tus archivos.
