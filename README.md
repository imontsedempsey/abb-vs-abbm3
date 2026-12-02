# 🌳 ABB vs. ABB con Mediana de Tres (ABBm3)

Proyecto de **Estructuras de Datos y Algoritmos** que implementa y compara un **Árbol Binario de Búsqueda (ABB)** tradicional con una variante, el **ABBm3**, junto con una **interfaz gráfica** para ver cómo evolucionan ambos árboles operación a operación.

## El problema
Un ABB pierde eficiencia cuando se insertan datos en orden: se degenera en una lista enlazada y las operaciones pasan de O(log n) a O(n). Por ejemplo, insertando 1…200 en orden, el ABB queda con altura 200.

## La idea del ABBm3
- Las **hojas almacenan hasta 3 llaves** ordenadas.
- Cuando una hoja llena recibe otra llave, se **divide**: la **mediana** pasa a ser nodo interno y las otras dos llaves forman hojas hijas.
- En la **eliminación**, si una hoja queda vacía se **fusiona** con su hermana.
- En la **búsqueda** de números primos se aplica búsqueda binaria dentro de la hoja.

## Funcionalidades
- Insertar, buscar y eliminar (un valor o varios a la vez) en ambos árboles simultáneamente.
- Visualización de cada árbol con Tkinter y animación paso a paso de los recorridos.
- Estadísticas en vivo: altura, número de nodos, comparaciones y factor de balance.
- Pruebas automáticas comparativas con gráficos (Matplotlib).

## Estructura
```
├── src/
│   ├── ABB_ABBm3.py      # clases ABB y ABBm3 (nodos, inserción, búsqueda, eliminación)
│   ├── Estadisticas.py   # ventana de estadísticas
│   └── menu.py           # interfaz gráfica (punto de entrada)
└── requirements.txt
```

## Cómo ejecutarlo
Requiere Python 3.9+ y Tkinter (incluido en la instalación estándar de Python en Windows y macOS; en Linux: `sudo apt install python3-tk`).
```bash
git clone https://github.com/imontsedempsey/abb-vs-abbm3.git
cd abb-vs-abbm3
pip install -r requirements.txt
python src/menu.py
```

## Supuestos
Datos enteros, sin duplicados. En el ABBm3 los valores negativos se convierten a positivos antes de insertarse. Casos borde contemplados: inserción en árbol vacío, búsqueda de valores inexistentes, eliminación de la raíz y fusión de hojas vacías.

## Tecnologías
Python · Tkinter · Matplotlib
