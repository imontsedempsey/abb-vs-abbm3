import threading    # Para lanzar las pruebas automáticas en un hilo aparte
import tkinter as tk
from tkinter import ttk, messagebox  # Widgets y diálogos de Tkinter "moderno"
import importlib.util                # Carga dinámica de módulos
import pathlib
import Estadisticas


# Calculamos la ruta al archivo "ABB_ABBm3.py" que debe estar en la MISMA
# carpeta que este script.
RutaModulo = pathlib.Path(__file__).with_name("ABB_ABBm3.py")

# Creamos un objeto ModuleSpec que describe cómo cargar el módulo
Especificacion = importlib.util.spec_from_file_location("ModuloArboles", RutaModulo)

# Creamos el objeto "módulo" vacío...
ModuloArboles = importlib.util.module_from_spec(Especificacion)

# ...y ejecutamos su código para rellenarlo.  A partir de aquí ya podemos
# acceder a sus clases y funciones.
Especificacion.loader.exec_module(ModuloArboles)

# Alias a las clases (árbol simple y árbol m‑3) que exporta el módulo
ArbolBinario   = ModuloArboles.ABB
ArbolBinarioM3 = ModuloArboles.ABBm3

# === CONSTANTES DE VISUALIZACIÓN ==========================================
RadioNodo        = 18   # Radio (en píxeles) de los nodos dibujados como círculos
MargenHorizontal = 20   # Separación horizontal mínima entre columnas de nodos
MargenVertical   = 70   # Separación vertical entre niveles (profundidades)
TiempoAnimacion  = 450  # Milisegundos entre pasos al "animar" un recorrido

# === FUNCIONES DE LOGGING =================================================
def imprimir_separador():
    """Imprime una línea separadora en la terminal."""
    print("=" * 80)

def obtener_contenido_arbol(arbol):
    """Obtiene una lista ordenada de los valores en el árbol."""
    def recolectar_valores(nodo, valores):
        if nodo is None:
            return
        
        # Para ABBm3, verificar si es hoja
        if hasattr(nodo, 'es_hoja') and nodo.es_hoja:
            valores.extend(nodo.valores)
        else:
            # Nodo interno normal
            if hasattr(nodo, 'valor'):
                valores.append(nodo.valor)
            elif hasattr(nodo, 'llave'):
                valores.append(nodo.llave)
        
        # Recorrer subárboles
        recolectar_valores(getattr(nodo, 'izquierdo', None), valores)
        recolectar_valores(getattr(nodo, 'derecho', None), valores)
    
    valores = []
    recolectar_valores(arbol.raiz, valores)
    return sorted(valores)

def imprimir_estado_arboles(arbol_abb, arbol_abbm3):
    """Imprime el estado actual de ambos árboles."""
    contenido_abb = obtener_contenido_arbol(arbol_abb)
    contenido_abbm3 = obtener_contenido_arbol(arbol_abbm3)
    
    print(f"ESTADO ACTUAL DE LOS ÁRBOLES:")
    print(f"  ABB:   {contenido_abb if contenido_abb else '[vacío]'}")
    print(f"  ABBm3: {contenido_abbm3 if contenido_abbm3 else '[vacío]'}")
    print()

def log_operacion(operacion, valores, arbol_abb, arbol_abbm3, resultado_info=None):
    """Registra una operación en la terminal con el estado actual de los árboles."""
    imprimir_separador()
    if isinstance(valores, list):
        valores_str = ", ".join(map(str, valores))
        print(f"OPERACIÓN: {operacion.upper()} - Valores: [{valores_str}]")
    else:
        print(f" OPERACIÓN: {operacion.upper()} - Valor: {valores}")
    
    if resultado_info:
        print(f"  Resultado: {resultado_info}")
    
    imprimir_estado_arboles(arbol_abb, arbol_abbm3)

# ===========================================================================
# Clase: VisualizadorDeArbol 
# Encapsula todo el trabajo de dibujar un árbol en un Canvas, mostrar
# estadísticas (altura, nº nodos, comparaciones...) y reproducir recorridos.
# ===========================================================================
class VisualizadorDeArbol:
    def __init__(self, Contenedor, Titulo, Arbol):
        """Constructor.

        Contenedor : widget padre donde se incrusta (normalmente la ventana
        principal).
        Titulo     : texto para la cabecera del LabelFrame.
        Arbol      : instancia del ABB o ABBm3 que se va a visualizar.
        """
        self.Contenedor = Contenedor
        self.Titulo     = Titulo
        self.Arbol      = Arbol

        # Variables internas usadas para animar recorridos ------------------
        self.ListaVisita  = []  # Almacena el último recorrido animado
        self.IndiceVisita = -1  # Posición actual dentro de ListaVisita

        # ---- Construcción de la GUI propia --------------------------------
        # Marco con borde y título
        self.Marco = ttk.LabelFrame(Contenedor, text=Titulo, padding=5)
        self.Marco.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)

        # Canvas donde se dibuja el árbol
        self.Lienzo = tk.Canvas(self.Marco, width=700, height=550, bg="white")
        self.Lienzo.pack(side=tk.TOP, expand=True, fill=tk.BOTH)

        # StringVar para las estadísticas que se actualiza en caliente.
        self.TextoEstadisticas = tk.StringVar(
            value="Altura: 0 | Nodos: 0 | Comp.: 0 | Balance: 0")
        ttk.Label(self.Marco, textvariable=self.TextoEstadisticas,
                  padding=(0, 4)).pack(side=tk.TOP)

        # Dibujo inicial -----------------------------------------------------
        self.DibujarArbol()

    # --------------------------------------------------------------------
    # Métodos de UTILIDAD para actualizar la zona de estadísticas
    # --------------------------------------------------------------------
    def ActualizarEstadisticas(self, Comparaciones):
        """Actualiza la línea de estadísticas con los datos actuales."""
        # Compatibilidad: ABB tiene .altura() y ABBm3 mostró .obtener_altura()
        Altura  = self.Arbol.altura() if hasattr(self.Arbol, "altura") else self.Arbol.obtener_altura()
        Balance = self.Arbol.balance() if hasattr(self.Arbol, "balance") else 0
        CantidadNodos = self.Arbol.contar_nodos()

        self.TextoEstadisticas.set(
            f"Altura: {Altura} | Nodos: {CantidadNodos} | Comp.: {Comparaciones} | Balance: {Balance}")

    # --------------------------------------------------------------------
    # Navegación manual por un recorrido animado
    # --------------------------------------------------------------------
    def PasoSiguiente(self):
        """Avanza un paso en la animación del recorrido almacenado."""
        if self.IndiceVisita + 1 < len(self.ListaVisita):
            self.IndiceVisita += 1
            self.DibujarArbol(self.ListaVisita[:self.IndiceVisita + 1])

    def PasoAnterior(self):
        """Retrocede un paso en la animación del recorrido almacenado."""
        if self.IndiceVisita > 0:
            self.IndiceVisita -= 1
            self.DibujarArbol(self.ListaVisita[:self.IndiceVisita + 1])

    # --------------------------------------------------------------------
    # Dibujo completo del árbol en el Canvas (con o sin resaltado de nodos)
    # --------------------------------------------------------------------
    def DibujarArbol(self, Recorrido=None):
        """Redibuja TODO el árbol.

        Recorrido : lista con los valores visitados; si se pasa, se resaltan
                    los nodos correspondientes y se numera su orden.
        """
        # 1) Limpia el canvas (borra todos los items dibujados)
        self.Lienzo.delete("all")

        # 2) Caso especial: árbol vacío → mensaje centrado y salir
        if not self.Arbol.raiz:
            self.Lienzo.create_text(260, 200, text="Árbol vacío", font=("Arial", 12, "italic"))
            return

        # -----------------------------------------------------------------
        # 3) Fase 1: calcular coordenadas (x,y) de cada nodo
        # -----------------------------------------------------------------
        Posiciones = {}  # id(Nodo) → (x, y)
        X = 0            # Contador global para posicionar en el eje X

        def CalcularPosiciones(Nodo, Profundidad):
            """Recorrido in‑order para asignar coordenadas."""
            nonlocal X
            if Nodo is None:
                return
            CalcularPosiciones(getattr(Nodo, 'izquierdo', None), Profundidad + 1)
            Posiciones[id(Nodo)] = (X * MargenHorizontal + RadioNodo * 2,
                                    Profundidad * MargenVertical + RadioNodo * 2)
            X += 1
            CalcularPosiciones(getattr(Nodo, 'derecho', None), Profundidad + 1)

        CalcularPosiciones(self.Arbol.raiz, 0)

        # -----------------------------------------------------------------
        # 4) Fase 2: dibujar ramas (líneas entre padre e hijo)
        # -----------------------------------------------------------------
        def DibujarRamas(Nodo):
            if Nodo is None:
                return
            for Hijo in [getattr(Nodo, 'izquierdo', None), getattr(Nodo, 'derecho', None)]:
                if Hijo:
                    # Línea desde el centro del padre al centro del hijo
                    self.Lienzo.create_line(*Posiciones[id(Nodo)], *Posiciones[id(Hijo)])
                    DibujarRamas(Hijo)

        DibujarRamas(self.Arbol.raiz)

        # -----------------------------------------------------------------
        # 5) Fase 3: dibujar nodos (óvalos/rectángulos + textos)
        # -----------------------------------------------------------------
        # Creamos un mapa «valor → posición en la lista Recorrido» para marcar
        # el orden de visita.
        MapaVisitas = {str(Valor): i for i, Valor in enumerate(Recorrido or [])}

        def DibujarNodos(Nodo):
            if Nodo is None:
                return

            # --- Etiqueta que aparece en cada nodo -----------------------
            Etiqueta = str(getattr(Nodo, 'valor', getattr(Nodo, 'llave', '?')))
            if hasattr(Nodo, 'es_hoja') and Nodo.es_hoja:
                # En ABBm3 las hojas almacenan varios valores → se muestran separados por coma
                Etiqueta = ",".join(map(str, Nodo.valores))

            XPos, YPos = Posiciones[id(Nodo)]

            # Decide la forma según sea hoja o nodo interno
            Forma = self.Lienzo.create_rectangle if hasattr(Nodo, 'es_hoja') else self.Lienzo.create_oval

            # Dibuja el contorno + relleno claro
            Forma(XPos - RadioNodo, YPos - RadioNodo,
                  XPos + RadioNodo, YPos + RadioNodo,
                  fill="#e3f6fd" if hasattr(Nodo, 'es_hoja') else "#fff7e6",
                  outline="black")

            # Texto con el valor
            self.Lienzo.create_text(XPos, YPos, text=Etiqueta)

            # Si el nodo forma parte de "Recorrido", añadimos número rojo con su orden
            if Etiqueta in MapaVisitas:
                self.Lienzo.create_text(XPos, YPos - RadioNodo - 12,
                                         text=f"{MapaVisitas[Etiqueta] + 1}", fill="red")

            # Recurre a subárboles izquierdo y derecho
            DibujarNodos(getattr(Nodo, 'izquierdo', None))
            DibujarNodos(getattr(Nodo, 'derecho', None))

        DibujarNodos(self.Arbol.raiz)

    # --------------------------------------------------------------------
    # Animación automática de un recorrido
    # --------------------------------------------------------------------
    def AnimarVisita(self, Recorrido):
        """Reproduce visualmente el recorrido, resaltando nodos uno a uno."""
        if not Recorrido:
            return

        def Paso(I):
            # Caso base: hemos visitado todos los elementos
            if I >= len(Recorrido):
                return
            # Redibuja árbol con los primeros I+1 nodos resaltados
            self.DibujarArbol(Recorrido[:I + 1])
            # Programa el siguiente paso pasado "TiempoAnimacion" ms
            self.Lienzo.after(TiempoAnimacion, lambda: Paso(I + 1))

        # Lanza la animación empezando por el primer nodo
        self.Lienzo.after(0, lambda: Paso(0))

# ===========================================================================
# Clase: Aplicacion (ventana principal) -------------------------------------
# Hereda de tk.Tk y crea los dos visualizadores, controles de usuario y lógica
# para operar sobre ambos árboles a la vez.
# ===========================================================================

class Aplicacion(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Proyecto de Estructura de Datos y algoritmo: Árboles ABB y ABBm3")
        self.geometry("1100x740")
        self.configure(bg="#f0f0f0")
        #Tiempos de ejecución para cada operación
        self.TiemposABB = {"insertar": [], "buscar": [], "eliminar": []}
        self.TiemposABBm3 = {"insertar": [], "buscar": [], "eliminar": []}

        # Árboles
        self.ArbolAbb = ArbolBinario()
        self.ArbolAbbM3 = ArbolBinarioM3()

        # Historial para avance/retroceso de construcción paso a paso
        # Historial inicial vacío
        self.HistorialValores = []
        historial_previo = []
        self.IndiceHistorial = -1

        # Contenedor visual
        ContenedorArboles = ttk.Frame(self)
        ContenedorArboles.pack(side=tk.TOP, expand=True, fill=tk.BOTH)

        self.VisualAbb = VisualizadorDeArbol(ContenedorArboles, "Árbol ABB", self.ArbolAbb)
        self.VisualAbbM3 = VisualizadorDeArbol(ContenedorArboles, "Árbol ABBm3", self.ArbolAbbM3)

        # Entrada de texto
        self.ValorEntrada = tk.StringVar()

        # Botones y controles
        self.CrearControles()

        # Log inicial
        print("=" * 80)
        print("APLICACIÓN DE ÁRBOLES INICIADA")
        imprimir_estado_arboles(self.ArbolAbb, self.ArbolAbbM3)

    def CrearControles(self):
        Marco = ttk.Frame(self, padding=6)
        Marco.pack(side=tk.TOP, fill=tk.X)

        ttk.Label(Marco, text="Valor(es):").pack(side=tk.LEFT)
        ttk.Entry(Marco, textvariable=self.ValorEntrada, width=30).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Label(Marco, text="(separar múltiples valores con comas)", font=("Arial", 8), foreground="gray").pack(side=tk.LEFT)

        Acciones = ttk.Frame(self, padding=6)
        Acciones.pack(side=tk.BOTTOM, fill=tk.X)

        ttk.Button(Acciones, text="Insertar", command=lambda: self.PrepararHistorial(append=True)).pack(side=tk.LEFT)
        ttk.Button(Acciones, text="Eliminar", command=lambda: self.AccionArboles("eliminar")).pack(side=tk.LEFT, padx=2)
        ttk.Button(Acciones, text="Buscar", command=lambda: self.AccionArboles("buscar")).pack(side=tk.LEFT, padx=2)

        # Nuevos botones paso a paso
        ttk.Button(Acciones, text="Paso anterior", command=self.PasoAnterior).pack(side=tk.LEFT, padx=(20, 2))
        ttk.Button(Acciones, text="Paso siguiente", command=self.PasoSiguiente).pack(side=tk.LEFT)

        Inferior = ttk.Frame(self, padding=6)
        Inferior.pack(side=tk.BOTTOM, fill=tk.X)
        ttk.Button(Inferior, text="Pruebas Automáticas", command=self.PruebasAutomaticas).pack(side=tk.LEFT)
        ttk.Button(Inferior, text="Reiniciar", command=lambda: self.Reiniciar()).pack(side=tk.LEFT, padx=(6, 0))
        
        ttk.Button(Acciones, text="📊 Estadísticas", command=lambda: Estadisticas.mostrar_estadisticas(self.ArbolAbb, self.ArbolAbbM3)).pack(side=tk.RIGHT)
        ttk.Button(Inferior, text="📊 Comparar rendimiento", command=self.generar_graficos_comparativos).pack(side=tk.LEFT, padx=6)

    def generar_graficos_comparativos(self):
        from ABB_ABBm3 import ABB, ABBm3
        import matplotlib.pyplot as plt
        from statistics import mean
        import time
        import random

        escenarios = {
            "Ascendente": list(range(1, 101)),
            "Descendente": list(range(100, 0, -1)),
            "Aleatorio": random.sample(range(1, 1000), 100),
            "Múltiplos de 5": [i * 5 for i in range(1, 101)],
        }

        def medir(arbol_clase, datos):
            abb = arbol_clase()
            tinsert, tbuscar, teliminar = [], [], []

            for x in datos:
                try:
                    ini = time.perf_counter()
                    res = abb.insertar(x)
                    if isinstance(res, tuple) and len(res) == 3 and res[2] != "Valor duplicado, no insertado":
                        tinsert.append(time.perf_counter() - ini)
                except Exception as e:
                    print(f"[ERROR] Insertar {x}: {e}")

            for x in datos:
                try:
                    ini = time.perf_counter(); abb.buscar(x); tbuscar.append(time.perf_counter()-ini)
                except: pass

            for x in datos:
                try:
                    ini = time.perf_counter(); abb.eliminar(x); teliminar.append(time.perf_counter()-ini)
                except: pass

                try:
                    altura = abb.altura() if hasattr(abb, "altura") else abb.obtener_altura()
                except:
                    altura = 0

                try:
                    nodos = abb.contar_nodos()
                except:
                    nodos = 0

                try:
                    balance = abb.balance() if hasattr(abb, "balance") else 0
                except:
                    balance = 0

                print(f"[DEBUG] altura={altura}, nodos={nodos}, balance={balance}")
                return {
                    "insertar": mean(tinsert) if tinsert else 0,
                    "buscar": mean(tbuscar) if tbuscar else 0,
                    "eliminar": mean(teliminar) if teliminar else 0,
                    "altura": altura,
                    "nodos": nodos,
                    "balance": balance
                        }


        resultados = {}
        for nombre, datos in escenarios.items():
            resultados[nombre] = {
                "ABB": medir(ABB, datos),
                "ABBm3": medir(ABBm3, datos)
            }

        labels = list(escenarios.keys())
        x = range(len(labels))

        fig, axes = plt.subplots(1, 3, figsize=(18, 5))
        for i, oper in enumerate(["insertar", "buscar", "eliminar"]):
            abb = [resultados[k]["ABB"][oper] for k in labels]
            abbm3 = [resultados[k]["ABBm3"][oper] for k in labels]
            axes[i].bar([p - 0.2 for p in x], abb, 0.4, label="ABB", color="#76D7C4")
            axes[i].bar([p + 0.2 for p in x], abbm3, 0.4, label="ABBm3", color="#F5B7B1")
            axes[i].set_title(f"Tiempo de {oper}")
            axes[i].set_xticks(list(x))
            axes[i].set_xticklabels(labels, rotation=15)
            axes[i].legend()
        plt.tight_layout()
        plt.show()

        fig2, axes2 = plt.subplots(1, 3, figsize=(18, 5))
        for i, met in enumerate(["altura", "nodos", "balance"]):
            abb = [resultados[k]["ABB"][met] for k in labels]
            abbm3 = [resultados[k]["ABBm3"][met] for k in labels]
            axes2[i].bar([p - 0.2 for p in x], abb, 0.4, label="ABB", color="#85C1E9")
            axes2[i].bar([p + 0.2 for p in x], abbm3, 0.4, label="ABBm3", color="#F7DC6F")
            axes2[i].set_title(met.capitalize())
            axes2[i].set_xticks(list(x))
            axes2[i].set_xticklabels(labels, rotation=15)
            axes2[i].legend()
        plt.tight_layout()
        plt.show()
    
    
    
    def PrepararHistorial(self, append=False):
        # Eliminar duplicados desde el inicio
        def filtrar_duplicados(valores):
            existentes = set(obtener_contenido_arbol(self.ArbolAbb))
            return [v for v in valores if v not in existentes]
        entrada = self.ValorEntrada.get().strip()
        if not entrada:
            messagebox.showerror("Error", "Ingrese uno o más valores", parent=self)
            return

        try:
            nuevos_valores = filtrar_duplicados([int(v.strip()) for v in entrada.split(",") if v.strip() != ""])
        except ValueError:
            messagebox.showerror("Error", "Solo se permiten números enteros.", parent=self)
            return

        if append:
            self.HistorialValores.extend(nuevos_valores)
        else:
            self.HistorialValores = nuevos_valores
            self.Reiniciar_confirmado()

        self.IndiceHistorial = len([v for v in self.HistorialValores if v in obtener_contenido_arbol(self.ArbolAbb)]) - 1

        messagebox.showinfo("Listo", "Valores cargados o añadidos. Usa 'Paso siguiente' para seguir construyendo el árbol.", parent=self)

    def PasoSiguiente(self):
        if self.IndiceHistorial + 1 < len(self.HistorialValores):
            self.IndiceHistorial += 1
            self.Reiniciar_confirmado()

            for i in range(self.IndiceHistorial + 1):
                    valor = self.HistorialValores[i]
                    for visual in [self.VisualAbb, self.VisualAbbM3]:
                        contenido = obtener_contenido_arbol(visual.Arbol)
                        if valor not in contenido:
                            visual.Arbol.insertar(valor)


            for visual in [self.VisualAbb, self.VisualAbbM3]:
                visual.DibujarArbol()
                visual.ActualizarEstadisticas(0)

            log_operacion("paso siguiente", self.HistorialValores[self.IndiceHistorial], self.ArbolAbb, self.ArbolAbbM3)

    def PasoAnterior(self):
        if self.IndiceHistorial >= 0:
            self.IndiceHistorial -= 1
            self.Reiniciar_confirmado()

            for i in range(self.IndiceHistorial + 1):
                valor = self.HistorialValores[i]
                for visual in [self.VisualAbb, self.VisualAbbM3]:
                    visual.Arbol.insertar(valor)

            for visual in [self.VisualAbb, self.VisualAbbM3]:
                visual.DibujarArbol()
                visual.ActualizarEstadisticas(0)

            log_operacion("paso anterior", "hasta paso " + str(self.IndiceHistorial + 1), self.ArbolAbb, self.ArbolAbbM3)

    def Reiniciar(self):
        if messagebox.askyesno("Confirmación", "¿Desea reiniciar ambos árboles?", parent=self):
            self.Reiniciar_confirmado()

    def Reiniciar_confirmado(self):
        self.ArbolAbb.__init__()
        self.ArbolAbbM3.__init__()
        self.VisualAbb.DibujarArbol()
        # No dibujamos nada aún, queda a cargo del usuario paso a paso
        return
        self.VisualAbb.ActualizarEstadisticas(0)
        self.VisualAbbM3.ActualizarEstadisticas(0)
        log_operacion("reiniciar", "todos los valores", self.ArbolAbb, self.ArbolAbbM3, "Árboles vaciados")

    def PruebasAutomaticas(self):
        threading.Thread(target=self.EjecutarPruebas, daemon=True).start()

    def EjecutarPruebas(self):
        self.HistorialValores = []
        resultado = ModuloArboles.ejecutar_pruebas_automaticas(self.ArbolAbb, self.ArbolAbbM3)
        if isinstance(resultado, list):
            self.Reiniciar_confirmado()  # Limpia árboles antes de cargar valores
            self.HistorialValores.extend([v for v in resultado if v not in self.HistorialValores])
            self.IndiceHistorial = -1
            messagebox.showinfo("Pruebas listas", "Se generaron {} valores. Usa los botones paso a paso para construir el árbol.".format(len(self.HistorialValores)), parent=self)
            self.HistorialValores.extend([v for v in resultado if v not in self.HistorialValores])
            self.IndiceHistorial = len([v for v in self.HistorialValores if v in obtener_contenido_arbol(self.ArbolAbb)]) - 1

        # No dibujar inmediatamente. El usuario usará Paso Siguiente manualmente.
        return
        self.VisualAbb.ActualizarEstadisticas(0)
        self.VisualAbbM3.ActualizarEstadisticas(0)
        imprimir_separador()
        print("PRUEBAS AUTOMÁTICAS COMPLETADAS")
        imprimir_estado_arboles(self.ArbolAbb, self.ArbolAbbM3)
        messagebox.showinfo("Finalizado", "Las pruebas automáticas se completaron correctamente.", parent=self)

    # --------------------------------------------------------------------
    # Método común para insertar/eliminar/buscar en ambos árboles --------
    # --------------------------------------------------------------------
    def AccionArboles(self, Accion):
        """Realiza la acción indicada (insertar, eliminar, buscar) en ambos árboles.

        - Valida la entrada (puede ser un valor individual o múltiples separados por comas).
        - Ejecuta la acción -> obtiene recorrido, nº comparaciones, etc.
        - Actualiza los dos visualizadores (dibujo, animación, estadísticas).
        """
        Entrada = self.ValorEntrada.get().strip()

        # Validación: campo vacío
        if Entrada == "":
            messagebox.showerror("Error", "Ingrese un valor numérico", parent=self)
            return

        # Verificar si hay múltiples valores (separados por comas)
        if "," in Entrada:
            # Modo múltiples valores
            valores_texto = [v.strip() for v in Entrada.split(",")]
            valores_validos = []
            
            # Validar cada valor
            for valor_texto in valores_texto:
                if valor_texto:  # Solo procesar si no está vacío después del strip
                    valor = self.ValidarYConvertirValor(valor_texto)
                    if valor is not None:
                        valores_validos.append(valor)
                    else:
                        messagebox.showerror("Error", f"Valor no válido: '{valor_texto}'", parent=self)
                        return

            if not valores_validos:
                messagebox.showerror("Error", "No se encontraron valores válidos", parent=self)
                return

            # Procesar múltiples valores
            if Accion == "insertar":
                self.InsertarMultiplesValores(valores_validos)
            elif Accion == "eliminar":
                self.EliminarMultiplesValores(valores_validos)
            elif Accion == "buscar":
                self.BuscarMultiplesValores(valores_validos)
        else:
            # Modo valor individual (funcionalidad original)
            # Intentamos convertir la cadena a int o float
            try:
                if "." in Entrada:
                    Valor = float(Entrada)
                else:
                    Valor = int(Entrada)

            except ValueError:  # La cadena no es número válido
                messagebox.showerror("Error", "Valor no válido", parent=self)
                return

            # Ejecutamos la acción en CADA árbol y actualizamos su GUI (código original)
            resultado_info = ""
            for i, Visual in enumerate([self.VisualAbb, self.VisualAbbM3]):
                if Accion == "insertar":
                    Recorrido, Comparaciones, Mensaje = Visual.Arbol.insertar(Valor)
                elif Accion == "eliminar":
                    _, Recorrido, Comparaciones, Mensaje = Visual.Arbol.eliminar(Valor)
                    if i == 0:  # Solo registrar una vez
                        resultado_info = "Eliminado" if _ else "No encontrado"
                elif Accion == "buscar":
                    _, Recorrido, Comparaciones, Mensaje = Visual.Arbol.buscar(Valor)
                    if i == 0:  # Solo registrar una vez
                        resultado_info = "Encontrado" if _ else "No encontrado"
                else:
                    continue  # Acción desconocida -> no debería ocurrir

                # Guardamos el recorrido para poder avanzar/retroceder
                Visual.ListaVisita  = Recorrido
                Visual.IndiceVisita = -1

                # Redibujo + animación + estadísticas -------------------------
                Visual.DibujarArbol()
                Visual.AnimarVisita(Recorrido)
                Visual.ActualizarEstadisticas(Comparaciones)

            # Log de la operación individual
            log_operacion(Accion, Valor, self.ArbolAbb, self.ArbolAbbM3, resultado_info)

    # --------------------------------------------------------------------
    # Métodos específicos para cada acción con múltiples valores
    # --------------------------------------------------------------------
    def InsertarMultiplesValores(self, valores):
        """Inserta múltiples valores en ambos árboles."""
        recorrido_total = []
        comparaciones_total = 0
        
        for Visual in [self.VisualAbb, self.VisualAbbM3]:
            recorrido_arbol = []
            comparaciones_arbol = 0
            
            for valor in valores:
                try:
                    resultado = Visual.Arbol.insertar(valor)
                    if len(resultado) >= 2:  # Verificar que tiene al menos recorrido y comparaciones
                        recorrido, comparaciones = resultado[0], resultado[1]
                        recorrido_arbol.extend(recorrido)
                        comparaciones_arbol += comparaciones
                except Exception as e:
                    print(f"Error al insertar {valor}: {e}")
                    continue
            
            # Actualizar visualización
            Visual.ListaVisita = recorrido_arbol
            Visual.IndiceVisita = -1
            Visual.DibujarArbol()
            Visual.ActualizarEstadisticas(comparaciones_arbol)

        # Log de la operación múltiple
        log_operacion("insertar", valores, self.ArbolAbb, self.ArbolAbbM3, f"{len(valores)} valores insertados")
        
        # Mostrar mensaje de confirmación
        messagebox.showinfo("Inserción", f"Se insertaron {len(valores)} valores: {', '.join(map(str, valores))}", parent=self)

    def EliminarMultiplesValores(self, valores):
        """Elimina múltiples valores de ambos árboles."""
        valores_eliminados = []
        
        for Visual in [self.VisualAbb, self.VisualAbbM3]:
            recorrido_total = []
            comparaciones_total = 0
            
            for valor in valores:
                try:
                    resultado = Visual.Arbol.eliminar(valor)
                    if len(resultado) >= 3:  # Verificar formato de respuesta
                        eliminado, recorrido, comparaciones = resultado[0], resultado[1], resultado[2]
                        if eliminado and valor not in valores_eliminados:
                            valores_eliminados.append(valor)
                        recorrido_total.extend(recorrido)
                        comparaciones_total += comparaciones
                except Exception as e:
                    print(f"Error al eliminar {valor}: {e}")
                    continue
            
            # Actualizar visualización
            Visual.ListaVisita = recorrido_total
            Visual.IndiceVisita = -1
            Visual.DibujarArbol()
            Visual.ActualizarEstadisticas(comparaciones_total)

        # Log de la operación múltiple
        resultado_info = f"Eliminados: {len(valores_eliminados)}/{len(valores)}"
        if valores_eliminados:
            resultado_info += f" ({', '.join(map(str, valores_eliminados))})"
        log_operacion("eliminar", valores, self.ArbolAbb, self.ArbolAbbM3, resultado_info)

        # Mostrar mensaje de resultado
        if valores_eliminados:
            messagebox.showinfo("Eliminación", f"Se eliminaron: {', '.join(map(str, valores_eliminados))}", parent=self)
        else:
            messagebox.showwarning("Eliminación", "No se encontraron los valores especificados", parent=self)

    def BuscarMultiplesValores(self, valores):
        """Busca múltiples valores en ambos árboles."""
        valores_encontrados = []
        
        for Visual in [self.VisualAbb, self.VisualAbbM3]:
            recorrido_total = []
            comparaciones_total = 0
            
            for valor in valores:
                try:
                    resultado = Visual.Arbol.buscar(valor)
                    if len(resultado) >= 3:  # Verificar formato de respuesta
                        encontrado, recorrido, comparaciones = resultado[0], resultado[1], resultado[2]
                        if encontrado and valor not in valores_encontrados:
                            valores_encontrados.append(valor)
                        recorrido_total.extend(recorrido)
                        comparaciones_total += comparaciones
                except Exception as e:
                    print(f"Error al buscar {valor}: {e}")
                    continue
            
            # Actualizar visualización
            Visual.ListaVisita = recorrido_total
            Visual.IndiceVisita = -1
            Visual.DibujarArbol()
            Visual.AnimarVisita(recorrido_total)
            Visual.ActualizarEstadisticas(comparaciones_total)

        # Log de la operación múltiple
        resultado_info = f"Encontrados: {len(valores_encontrados)}/{len(valores)}"
        if valores_encontrados:
            resultado_info += f" ({', '.join(map(str, valores_encontrados))})"
        log_operacion("buscar", valores, self.ArbolAbb, self.ArbolAbbM3, resultado_info)

        # Mostrar mensaje de resultado
        if valores_encontrados:
            no_encontrados = [v for v in valores if v not in valores_encontrados]
            mensaje = f"Encontrados: {', '.join(map(str, valores_encontrados))}"
            if no_encontrados:
                mensaje += f"\nNo encontrados: {', '.join(map(str, no_encontrados))}"
            messagebox.showinfo("Búsqueda", mensaje, parent=self)
        else:
            messagebox.showwarning("Búsqueda", "No se encontraron ninguno de los valores especificados", parent=self)



    # --------------------------------------------------------------------
    # Restablecer ambos árboles a estado vacío ----------------------------
    # --------------------------------------------------------------------
    def Reiniciar(self):
        if messagebox.askyesno("Confirmación", "¿Desea reiniciar ambos árboles?", parent=self):
            # Simplemente volvemos a llamar a su __init__ para vaciarlos
            self.ArbolAbb.__init__()
            self.ArbolAbbM3.__init__()

            # Redibujamos interfaces y ponemos estadísticas a cero
            self.VisualAbb.DibujarArbol()
            self.VisualAbbM3.DibujarArbol()
            self.VisualAbb.ActualizarEstadisticas(0)
            self.VisualAbbM3.ActualizarEstadisticas(0)

            # Log del reinicio
            log_operacion("reiniciar", "todos los valores", self.ArbolAbb, self.ArbolAbbM3, "Árboles vaciados")

    # --------------------------------------------------------------------
    # Lanzar pruebas automáticas (en un hilo) -----------------------------
    # --------------------------------------------------------------------
    def PruebasAutomaticas(self):
        # Log antes de las pruebas
        print("INICIANDO PRUEBAS AUTOMÁTICAS...")
        print()
        
        # Usamos threading para no bloquear la UI mientras se ejecutan
        threading.Thread(target=self.EjecutarPruebas, daemon=True).start()

    def EjecutarPruebas(self):
        # Ejecuta las pruebas definidas en el módulo ABB_ABBm3 sobre los árboles actuales
        ModuloArboles.ejecutar_pruebas_automaticas(self.ArbolAbb, self.ArbolAbbM3)

        # Cuando terminan, redibujamos estado final y avisamos al usuario
        self.VisualAbb.DibujarArbol()
        self.VisualAbbM3.DibujarArbol()
        self.VisualAbb.ActualizarEstadisticas(0)
        self.VisualAbbM3.ActualizarEstadisticas(0)
        
        # Log final de las pruebas
        imprimir_separador()
        print("PRUEBAS AUTOMÁTICAS COMPLETADAS")
        imprimir_estado_arboles(self.ArbolAbb, self.ArbolAbbM3)
        
        messagebox.showinfo("Finalizado", "Las pruebas automáticas se completaron correctamente.", parent=self)

# ===========================================================================
# Punto de entrada del programa --------------------------------------------
# ===========================================================================
if __name__ == "__main__":
    Aplicacion = Aplicacion()  # Instancia de la ventana principal
    Aplicacion.mainloop()      # Bucle de eventos de Tkinter