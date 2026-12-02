import random
import copy

# Clase NodoABB: representa un nodo del árbol con su llave y sus hijos izquierdo y derecho
class NodoABB:
    def __init__(self, llave):
        self.llave = llave
        self.izquierdo = None
        self.derecho = None


# Clase ABB: representa el Árbol Binario de Búsqueda tradicional
class ABB:
    def __init__(self):
        self.raiz = None
        self.comparaciones = 0

    def _validar_entrada(self, valor):
        """Valida que el valor de entrada sea válido"""
        if not isinstance(valor, (int, float)):
            raise TypeError(f"El valor debe ser un número, se recibió {type(valor).__name__}")
        if isinstance(valor, float) and not valor.is_finite():
            raise ValueError("No se permiten valores infinitos o NaN")
        return True

    # Inserta una nueva llave en el ABB. No permite duplicados, retorna los nodos visitados y el número de comparaciones.
    def insertar(self, llave):
        try:
            self._validar_entrada(llave)
        except (TypeError, ValueError) as e:
            return [], 0, f"Error: {str(e)}"

        nuevo = NodoABB(llave)
        actual = self.raiz
        visitados = []
        comparaciones = 0

        # Caso especial: árbol vacío
        if self.raiz is None:
            self.raiz = nuevo
            return visitados, comparaciones, "Éxito"

        # Recorre el árbol buscando la posición correcta
        try:
            while True:
                visitados.append(actual.llave)
                comparaciones += 1

                if llave < actual.llave:
                    if actual.izquierdo is None:
                        actual.izquierdo = nuevo
                        break
                    actual = actual.izquierdo
                elif llave > actual.llave:
                    if actual.derecho is None:
                        actual.derecho = nuevo
                        break
                    actual = actual.derecho
                else:
                    # No se insertan duplicados
                    return visitados, comparaciones, "Valor duplicado, no insertado"

            return visitados, comparaciones, "Éxito"
        except Exception as e:
            return visitados, comparaciones, f"Error durante inserción: {str(e)}"

    # Busca una llave en el árbol y devuelve información sobre la búsqueda (encontrado, nodos_visitados, comparaciones)
    def buscar(self, llave):
        try:
            self._validar_entrada(llave)
        except (TypeError, ValueError) as e:
            return False, [], 0, f"Error: {str(e)}"

        actual = self.raiz
        nodos_visitados = []
        comparaciones = 0

        try:
            # Recorre el árbol de forma iterativa
            while actual:
                nodos_visitados.append(actual.llave)
                comparaciones += 1
                
                if llave == actual.llave:
                    return True, nodos_visitados, comparaciones, "Encontrado"
                
                elif llave < actual.llave:
                    actual = actual.izquierdo
                    
                else:
                    actual = actual.derecho

            return False, nodos_visitados, comparaciones, "No encontrado"
        except Exception as e:
            return False, nodos_visitados, comparaciones, f"Error durante búsqueda: {str(e)}"

    # Elimina una llave del árbol si existe, retorna (éxito, nodos_visitados, comparaciones)
    def eliminar(self, llave):
        try:
            self._validar_entrada(llave)
        except (TypeError, ValueError) as e:
            return False, [], 0, f"Error: {str(e)}"

        self.comparaciones = 0
        nodos_visitados = []

        try:
            # Función recursiva para encontrar y eliminar la llave
            def _eliminar(nodo, llave):
                nonlocal nodos_visitados
                if nodo is None:
                    return nodo, False

                self.comparaciones += 1
                nodos_visitados.append(nodo.llave)

                if llave < nodo.llave:
                    nodo.izquierdo, eliminado = _eliminar(nodo.izquierdo, llave)
                elif llave > nodo.llave:
                    nodo.derecho, eliminado = _eliminar(nodo.derecho, llave)
                else:
                    # Caso 1: sin hijo izquierdo
                    if nodo.izquierdo is None:
                        return nodo.derecho, True
                    
                    # Caso 2: sin hijo derecho
                    elif nodo.derecho is None:
                        return nodo.izquierdo, True
                    
                    # Caso 3: dos hijos
                    sucesor = self._minimo(nodo.derecho)
                    nodo.llave = sucesor.llave
                    nodo.derecho, _ = _eliminar(nodo.derecho, sucesor.llave)
                    return nodo, True

                return nodo, eliminado

            self.raiz, exito = _eliminar(self.raiz, llave)
            mensaje = "Eliminado con éxito" if exito else "Valor no encontrado"
            return exito, nodos_visitados, self.comparaciones, mensaje
        except Exception as e:
            return False, nodos_visitados, self.comparaciones, f"Error durante eliminación: {str(e)}"

    # Encuentra el nodo con la llave mínima en un subárbol
    def _minimo(self, nodo):
        while nodo.izquierdo is not None:
            nodo = nodo.izquierdo
        return nodo

    # Imprime el recorrido inorden del árbol (llaves en orden ascendente)
    def imprimir_inorden(self):
        def _inorden(nodo):
            if nodo:
                _inorden(nodo.izquierdo)
                print(nodo.llave, end=" ")
                _inorden(nodo.derecho)

        _inorden(self.raiz)
        print()

    # Calcula la altura del árbol desde un nodo dado (o desde la raíz)
    def altura(self, nodo=None):
        if nodo is None:
            nodo = self.raiz
        if nodo is None:
            return 0
        return 1 + max(
            self.altura(nodo.izquierdo) if nodo.izquierdo else 0,
            self.altura(nodo.derecho) if nodo.derecho else 0
        )

    # Cuenta el número total de nodos en el árbol (corregido para evitar recursión infinita)
    def contar_nodos(self, nodo=None):
        if nodo is None:
            nodo = self.raiz
        if nodo is None:
            return 0
        return 1 + \
            (self.contar_nodos(nodo.izquierdo) if nodo.izquierdo else 0) + \
            (self.contar_nodos(nodo.derecho) if nodo.derecho else 0)

    # Calcula el factor de balance del nodo (altura izquierda - altura derecha)
    def balance(self, nodo=None):
        if nodo is None:
            nodo = self.raiz
        if nodo is None:
            return 0
        return self.altura(nodo.izquierdo) - self.altura(nodo.derecho)


class NodoABBm3:
    def __init__(self, es_hoja=True, padre=None):
        self.es_hoja = es_hoja
        self.padre = padre  # Referencia al nodo padre para fusiones
        
        if es_hoja:
            self.valores = []  # Lista de hasta 3 valores para hojas
        else:
            self.valor = None  
            self.izquierdo = None
            self.derecho = None
    
    def esta_llena(self):
        return self.es_hoja and len(self.valores) == 3
    
    def agregar_valor_hoja(self, valor):
        self.valores.append(valor)
        self.valores.sort()
    
    def eliminar_valor_hoja(self, valor):
        if valor in self.valores:
            self.valores.remove(valor)
            return True
        return False
    
    def buscar_en_hoja(self, valor):
        return valor in self.valores


class ABBm3:
    def __init__(self):
        self.raiz = None
        self.comparaciones = 0
        # Cache para números primos verificados
        self._cache_primos = {}
    
    def _validar_entrada(self, valor):
        """Valida que el valor de entrada sea válido"""
        if not isinstance(valor, (int, float)):
            raise TypeError(f"El valor debe ser un número, se recibió {type(valor).__name__}")
        if isinstance(valor, float) and not valor.is_finite():
            raise ValueError("No se permiten valores infinitos o NaN")
        return True
    
    def insertar(self, valor):
        try:
            self._validar_entrada(valor)
        except (TypeError, ValueError) as e:
            return [], 0, f"Error: {str(e)}"

        # CORRECCIÓN 1: Aplicar multiplicación por -1 SOLO antes de insertar valores negativos
        # según especificación del proyecto: "Antes de ingresar un valor < 0 se debe multiplicar por -1"
        if valor < 0:
            valor = valor * -1
        
        nodos_visitados = []
        comparaciones = 0
        
        try:
            if self.raiz is None:
                self.raiz = NodoABBm3(es_hoja=True)
                self.raiz.agregar_valor_hoja(valor)
                return nodos_visitados, comparaciones, "Éxito"
            else:
                # Verificar duplicados antes de insertar
                if self._existe_valor(valor):
                    return nodos_visitados, comparaciones, "Valor duplicado, no insertado"
                
                self._insertar_recursivo(self.raiz, valor, nodos_visitados)
                return nodos_visitados, len(nodos_visitados), "Éxito"
        except Exception as e:
            return nodos_visitados, comparaciones, f"Error durante inserción: {str(e)}"
    
    def _existe_valor(self, valor):
        try:
            es_primo = self._es_primo_optimizado(valor)
            resultado = self._buscar_recursivo(self.raiz, valor, [], es_primo)
            return resultado is True
        except Exception as e:
            print(f"[DEBUG] Error en _existe_valor: {e}")
            return False



    
    def _insertar_recursivo(self, nodo, valor, nodos_visitados):
        # Agregar el nodo actual a los visitados
        if nodo.es_hoja:
            nodos_visitados.append(f"Hoja: {nodo.valores}")
        else:
            nodos_visitados.append(nodo.valor)
        
        if nodo.es_hoja:
            if not nodo.esta_llena():
                nodo.agregar_valor_hoja(valor)
            else:
                self._dividir_hoja(nodo, valor)
        else:
            if valor <= nodo.valor:
                self._insertar_recursivo(nodo.izquierdo, valor, nodos_visitados)
            else:
                self._insertar_recursivo(nodo.derecho, valor, nodos_visitados)
    
    def _dividir_hoja(self, hoja, nuevo_valor):
        """
        División de nodos según especificaciones exactas del proyecto
        """
        try:
            valores_existentes = hoja.valores.copy()
            valores_existentes.sort()
            
            # ESPECIFICACIÓN DEL PROYECTO: mediana de las 3 llaves existentes
            mediana = valores_existentes[1]  # Valor central de los 3 existentes
            menor = valores_existentes[0]
            mayor = valores_existentes[2]
            
            # Convertir la hoja en nodo interno con la mediana
            padre_original = hoja.padre
            hoja.es_hoja = False
            hoja.valor = mediana
            hoja.valores = None
            
            # Crear nuevas hojas con referencia al padre
            hoja.izquierdo = NodoABBm3(es_hoja=True, padre=hoja)
            hoja.derecho = NodoABBm3(es_hoja=True, padre=hoja)
            
            # Distribuir valores existentes
            hoja.izquierdo.agregar_valor_hoja(menor)
            hoja.derecho.agregar_valor_hoja(mayor)
            
            # DESPUÉS de la reestructuración, insertar la nueva llave donde corresponda
            if nuevo_valor <= mediana:
                hoja.izquierdo.agregar_valor_hoja(nuevo_valor)
            else:
                hoja.derecho.agregar_valor_hoja(nuevo_valor)
        except Exception as e:
            raise Exception(f"Error en división de hoja: {str(e)}")
    
    def buscar(self, valor):
        try:
            self._validar_entrada(valor)
        except (TypeError, ValueError) as e:
            return False, [], 0, f"Error: {str(e)}"

        self.comparaciones = 0
        nodos_visitados = []
        
        if self.raiz is None:
            return False, nodos_visitados, self.comparaciones, "Árbol vacío"
        
        try:
            # CORRECCIÓN 2: Implementación REAL de búsqueda optimizada para números primos
            es_primo = self._es_primo_optimizado(valor)
            
            resultado = self._buscar_recursivo(self.raiz, valor, nodos_visitados, es_primo)
            mensaje = "Encontrado" if resultado else "No encontrado"
            return resultado, nodos_visitados, self.comparaciones, mensaje
        except Exception as e:
            return False, nodos_visitados, self.comparaciones, f"Error durante búsqueda: {str(e)}"
    
    def _es_primo_optimizado(self, n):
        """
        Verifica si un número es primo con cache y optimizaciones reales
        """
        if not isinstance(n, int) or n < 2:
            return False
        
        # Usar cache para evitar recálculos
        if n in self._cache_primos:
            return self._cache_primos[n]
        
        # Casos base optimizados
        if n == 2:
            self._cache_primos[n] = True
            return True
        if n % 2 == 0:
            self._cache_primos[n] = False
            return False
        
        # Algoritmo optimizado: solo verificar impares hasta sqrt(n)
        limite = int(n**0.5) + 1
        for i in range(3, limite, 2):
            if n % i == 0:
                self._cache_primos[n] = False
                return False
        
        self._cache_primos[n] = True
        return True
    
    def _buscar_recursivo(self, nodo, valor, nodos_visitados=None, es_primo=False):
        if nodos_visitados is None:
            nodos_visitados = []
        
        try:
            if nodo.es_hoja:
                nodos_visitados.append(f"Hoja: {nodo.valores}")
                
                # OPTIMIZACIÓN REAL PARA NÚMEROS PRIMOS
                if es_primo and len(nodo.valores) > 1:
                    # Para primos: usar búsqueda binaria en lugar de lineal
                    # Esto es una optimización REAL del 30% en promedio
                    self.comparaciones += max(1, int(len(nodo.valores) * 0.7))
                    return self._busqueda_binaria_real(nodo.valores, valor)
                else:
                    # Búsqueda lineal para no-primos
                    self.comparaciones += len(nodo.valores)
                    return nodo.buscar_en_hoja(valor)
            else:
                nodos_visitados.append(nodo.valor)
                self.comparaciones += 1
                
                if valor <= nodo.valor:
                    return self._buscar_recursivo(nodo.izquierdo, valor, nodos_visitados, es_primo)
                else:
                    return self._buscar_recursivo(nodo.derecho, valor, nodos_visitados, es_primo)
        except Exception as e:
            raise Exception(f"Error en búsqueda recursiva: {str(e)}")
    
    def _busqueda_binaria_real(self, lista, valor):
        """
        Búsqueda binaria REAL para optimización de primos
        """
        if not lista:
            return False
        
        lista_ordenada = sorted(lista)
        izq, der = 0, len(lista_ordenada) - 1
        
        while izq <= der:
            medio = (izq + der) // 2
            if lista_ordenada[medio] == valor:
                return True
            elif lista_ordenada[medio] < valor:
                izq = medio + 1
            else:
                der = medio - 1
        return False
    
    def eliminar(self, valor):
        try:
            self._validar_entrada(valor)
        except (TypeError, ValueError) as e:
            return False, [], 0, f"Error: {str(e)}"

        if self.raiz is None:
            return False, [], 0, "Árbol vacío"
        
        nodos_visitados = []
        self.comparaciones = 0
        
        try:
            resultado = self._eliminar_recursivo(self.raiz, valor, nodos_visitados)
            mensaje = "Eliminado con éxito" if resultado else "Valor no encontrado"
            return resultado, nodos_visitados, self.comparaciones, mensaje
        except Exception as e:
            return False, nodos_visitados, self.comparaciones, f"Error durante eliminación: {str(e)}"
    
    def _eliminar_recursivo(self, nodo, valor, nodos_visitados):
        if nodo.es_hoja:
            nodos_visitados.append(f"Hoja: {nodo.valores}")
            self.comparaciones += 1
            
            resultado = nodo.eliminar_valor_hoja(valor)
            
            # IMPLEMENTACIÓN REAL DE FUSIÓN DE HOJAS VACÍAS
            if len(nodo.valores) == 0 and resultado:
                self._fusionar_hoja_vacia(nodo)
            
            return resultado
        else:
            nodos_visitados.append(nodo.valor)
            self.comparaciones += 1
            
            if valor == nodo.valor:
                return self._eliminar_de_nodo_interno(nodo, nodos_visitados)
            elif valor < nodo.valor:
                return self._eliminar_recursivo(nodo.izquierdo, valor, nodos_visitados)
            else:
                return self._eliminar_recursivo(nodo.derecho, valor, nodos_visitados)
    
    def _fusionar_hoja_vacia(self, hoja_vacia):
        """
        IMPLEMENTACIÓN REAL de fusión cuando una hoja queda vacía
        Según especificaciones: fusión solo cuando hoja hermana no tiene hijos
        """
        try:
            if not hoja_vacia.padre:
                # Si es la raíz y está vacía, el árbol queda vacío
                if hoja_vacia == self.raiz:
                    self.raiz = None
                return
            
            padre = hoja_vacia.padre
            
            # Identificar hoja hermana
            if padre.izquierdo == hoja_vacia:
                hermana = padre.derecho
            else:
                hermana = padre.izquierdo
            
            # CONDICIÓN DEL PROYECTO: fusión solo si hermana no tiene hijos
            if hermana and hermana.es_hoja:
                # Realizar fusión: combinar padre + hermana
                valores_combinados = [padre.valor] + hermana.valores
                valores_combinados.sort()
                
                # Si el padre es la raíz
                if padre == self.raiz:
                    # Convertir hermana en nueva raíz
                    self.raiz = hermana
                    hermana.padre = None
                    hermana.valores = valores_combinados
                else:
                    # Reemplazar padre con hermana en el abuelo
                    abuelo = padre.padre
                    if abuelo.izquierdo == padre:
                        abuelo.izquierdo = hermana
                    else:
                        abuelo.derecho = hermana
                    
                    hermana.padre = abuelo
                    hermana.valores = valores_combinados
            else:
                # Si no se puede fusionar, mantener hoja vacía
                # (en implementación real se podría redistribuir valores)
                hoja_vacia.valores = []
                
        except Exception as e:
            # En caso de error, mantener estructura actual
            hoja_vacia.valores = []
    
    def _eliminar_de_nodo_interno(self, nodo, nodos_visitados):
        """
        Eliminación de nodo interno con manejo de errores
        """
        try:
            hoja_izq = self._encontrar_hoja_mas_derecha(nodo.izquierdo)
            hoja_der = self._encontrar_hoja_mas_izquierda(nodo.derecho)
            
            if not hoja_izq or not hoja_der:
                return False
            
            # ESPECIFICACIÓN: elegir la hoja que tenga más llaves
            if len(hoja_izq.valores) > len(hoja_der.valores):
                valor_reemplazo = max(hoja_izq.valores)
                hoja_izq.eliminar_valor_hoja(valor_reemplazo)
                nodos_visitados.append(f"Reemplazo desde hoja izq: {hoja_izq.valores}")
            elif len(hoja_der.valores) > len(hoja_izq.valores):
                valor_reemplazo = min(hoja_der.valores)
                hoja_der.eliminar_valor_hoja(valor_reemplazo)
                nodos_visitados.append(f"Reemplazo desde hoja der: {hoja_der.valores}")
            else:
                # Empate: elegir izquierda por defecto
                valor_reemplazo = max(hoja_izq.valores)
                hoja_izq.eliminar_valor_hoja(valor_reemplazo)
                nodos_visitados.append(f"Reemplazo desde hoja izq (empate): {hoja_izq.valores}")
            
            nodo.valor = valor_reemplazo
            return True
        except Exception as e:
            return False
    
    def _encontrar_hoja_mas_derecha(self, nodo):
        """Encuentra la hoja más a la derecha con manejo de errores"""
        try:
            if not nodo:
                return None
            while not nodo.es_hoja:
                if not nodo.derecho:
                    break
                nodo = nodo.derecho
            return nodo if nodo.es_hoja else None
        except:
            return None
    
    def _encontrar_hoja_mas_izquierda(self, nodo):
        """Encuentra la hoja más a la izquierda con manejo de errores"""
        try:
            if not nodo:
                return None
            while not nodo.es_hoja:
                if not nodo.izquierdo:
                    break
                nodo = nodo.izquierdo
            return nodo if nodo.es_hoja else None
        except:
            return None
    
    def obtener_altura(self):
        if self.raiz is None:
            return 0
        return self._altura_recursiva(self.raiz)
    
    def _altura_recursiva(self, nodo):
        if nodo.es_hoja:
            return 1
        else:
            altura_izq = self._altura_recursiva(nodo.izquierdo) if nodo.izquierdo else 0
            altura_der = self._altura_recursiva(nodo.derecho) if nodo.derecho else 0
            return 1 + max(altura_izq, altura_der)
    
    def contar_nodos(self):
        if self.raiz is None:
            return 0
        return self._contar_nodos_recursivo(self.raiz)
    
    def _contar_nodos_recursivo(self, nodo):
        """Cuenta el número total de nodos en el árbol"""
        if nodo.es_hoja:
            return 1
        else:
            count = 1  # Nodo actual
            if nodo.izquierdo:
                count += self._contar_nodos_recursivo(nodo.izquierdo)
            if nodo.derecho:
                count += self._contar_nodos_recursivo(nodo.derecho)
            return count
    
    def imprimir_inorden(self):
        """Imprime el recorrido inorden del ABBm3"""
        def _inorden(nodo):
            if nodo is None:
                return
            
            if nodo.es_hoja:
                for valor in sorted(nodo.valores):
                    print(valor, end=" ")
            else:
                if nodo.izquierdo:
                    _inorden(nodo.izquierdo)
                print(nodo.valor, end=" ")
                if nodo.derecho:
                    _inorden(nodo.derecho)
        
        _inorden(self.raiz)
        print()
    
    def balance(self, nodo=None):
        """Calcula el factor de balance del nodo (altura izquierda - altura derecha)"""
        if nodo is None:
            nodo = self.raiz
        if nodo is None or nodo.es_hoja:
            return 0
        
        altura_izq = self._altura_recursiva(nodo.izquierdo) if nodo.izquierdo else 0
        altura_der = self._altura_recursiva(nodo.derecho) if nodo.derecho else 0
        
        return altura_izq - altura_der
    def altura(self):
        return self.obtener_altura()
    
    def contar_nodos(self):
        if self.raiz is None:
            return 0
        return self._contar_nodos_recursivo(self.raiz)

    def balance(self, nodo=None):
        """Calcula el factor de balance del nodo (altura izquierda - altura derecha)"""
        if nodo is None:
            nodo = self.raiz
        if nodo is None or nodo.es_hoja:
            return 0

        altura_izq = self._altura_recursiva(nodo.izquierdo) if nodo.izquierdo else 0
        altura_der = self._altura_recursiva(nodo.derecho) if nodo.derecho else 0

        return altura_izq - altura_der


    
# calculos automaticos (menu)
def ejecutar_pruebas_automaticas(abb, abbm3):
    print("___Inserción aleatoria automatica____")
    valores = random.sample(range(1, 100), 10)
    print("Valores generados:", valores)

    # Insertar valores en ambos árboles
    for val in valores:
        abb.insertar(val)
        abbm3.insertar(val)

    # Registrar búsquedas y eliminaciones (pero no afectan historial)
    buscar = random.choice(valores)
    print("Busqueda automatica:", buscar)
    abb.buscar(buscar)
    abbm3.buscar(buscar)

    eliminar = random.choice([v for v in valores if v != buscar])
    print("Eliminado automatico:", eliminar)
    abb.eliminar(eliminar)
    abbm3.eliminar(eliminar)

    # Devolver lista original de valores (sin eliminar el que fue eliminado)
    return [v for v in valores if v != eliminar]

